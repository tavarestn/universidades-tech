"""Comparações com fontes de fora do LinkedIn.

- INEP (Censo da Educação Superior 2025): formados por universidade, para trocar o
  "ex-alunos no LinkedIn" por um número oficial.
- RUF 2026 (Folha de S.Paulo): indicador Mercado, que mede a preferência declarada
  de empregadores em pesquisas Datafolha.
- Relatórios das empresas: funcionários oficiais, para ver quanto o LinkedIn cobre.
- Matriz universidade x empresa (2ª coleta): contagem completa, sem o corte do top 5.

Todas as funções aceitam arquivos ausentes ou vazios e devolvem tabelas vazias.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd


def _ler(caminho: Path, **kw) -> pd.DataFrame:
    if not caminho.exists():
        return pd.DataFrame()
    return pd.read_csv(caminho, **kw)


def carregar(data_dir: str | Path) -> dict[str, pd.DataFrame]:
    d = Path(data_dir)
    return {
        "inep": _ler(d / "inep_formados_2025.csv"),
        "ruf": _ler(d / "ruf_2026.csv"),
        "oficiais": _ler(d / "funcionarios_oficiais.csv"),
        "matriz": _ler(d / "matriz_universidade_empresa.csv", dtype={"ex_alunos_na_empresa": "Float64"}),
        "facetas": _ler(d / "facetas_empresas.csv", dtype={"total": "Float64"}),
    }


def inflacao_linkedin(unis: pd.DataFrame, inep: pd.DataFrame) -> pd.DataFrame:
    """Quantos ex-alunos a página do LinkedIn mostra para cada formado por ano no INEP.

    Um número muito acima das outras universidades indica que a página junta pós,
    MBA, cursos curtos ou outras unidades, e não só graduação.
    """
    if inep.empty:
        return pd.DataFrame()
    x = unis[["sigla", "nome", "tipo", "ex_alunos_linkedin"]].merge(inep, on="sigla", how="inner")
    x["ex_alunos_por_formado_ano"] = x["ex_alunos_linkedin"] / x["formados_2025"]
    return x.sort_values(["ex_alunos_por_formado_ano", "sigla"], ascending=[False, True]).reset_index(drop=True)


def por_formado(ranking: pd.DataFrame, inep: pd.DataFrame) -> pd.DataFrame:
    """Profissionais nas empresas do estudo a cada 100 formados por ano nas áreas-alvo
    (negócios, computação, engenharia e ciências exatas), pelo INEP."""
    if inep.empty or ranking.empty:
        return pd.DataFrame()
    x = ranking.merge(inep[["sigla", "formados_2025", "formados_areas_alvo_2025", "pct_formados_ead"]], on="sigla", how="inner")
    x["por_100_formados_alvo"] = 100 * x["profissionais"] / x["formados_areas_alvo_2025"]
    x["rank_por_formado"] = x["por_100_formados_alvo"].rank(ascending=False, method="min").astype("Int64")
    return x.sort_values(["por_100_formados_alvo", "sigla"], ascending=[False, True]).reset_index(drop=True)


def contra_ruf(ranking: pd.DataFrame, ruf: pd.DataFrame, campo: str = "por_mil_ex_alunos") -> dict:
    """Compara a posição no RUF Mercado (o que empregadores dizem preferir) com a
    presença medida nas empresas. Devolve a tabela e a correlação de Spearman."""
    if ruf.empty or ranking.empty:
        return {"tabela": pd.DataFrame(), "spearman": None, "n": 0}
    x = ranking[["sigla", "nome", "tipo", "profissionais", campo]].merge(
        ruf[["sigla", "ruf_posicao_geral", "ruf_mercado_nota", "ruf_mercado_posicao"]], on="sigla", how="inner"
    ).dropna(subset=[campo])
    if len(x) < 3:
        return {"tabela": x, "spearman": None, "n": len(x)}
    x["rank_estudo"] = x[campo].rank(ascending=False, method="min")
    x["rank_ruf_mercado"] = x["ruf_mercado_posicao"].rank(ascending=True, method="min")
    x["diferenca"] = x["rank_ruf_mercado"] - x["rank_estudo"]  # positivo = estudo vê mais do que o RUF
    # Spearman = Pearson sobre as posições (com média nos empates); assim não depende do scipy.
    rho = x[campo].rank(ascending=False).corr(x["ruf_mercado_posicao"].rank(ascending=True))
    return {"tabela": x.sort_values(["rank_estudo", "sigla"]).reset_index(drop=True), "spearman": round(float(rho), 2), "n": len(x)}


def cobertura(empresas: pd.DataFrame, oficiais: pd.DataFrame) -> pd.DataFrame:
    """Funcionários no LinkedIn (filtro Brasil) divididos pelo número oficial da empresa."""
    if oficiais.empty:
        return pd.DataFrame()
    x = empresas[["empresa", "categoria", "funcionarios_brasil_linkedin"]].merge(oficiais, on="empresa", how="inner")
    # Nome histórico mantido para compatibilidade. Não é cobertura quando os
    # escopos diferem (ex.: LinkedIn Brasil x quadro global ou conglomerado).
    x["cobertura_pct"] = 100 * x["funcionarios_brasil_linkedin"] / x["funcionarios_oficial"]
    x["razao_linkedin_referencia_pct"] = x["cobertura_pct"]
    return x.reset_index(drop=True)


def matriz_completa(matriz: pd.DataFrame, unis: pd.DataFrame, emps: pd.DataFrame, inep: pd.DataFrame) -> pd.DataFrame:
    """Ranking a partir da 2ª coleta (cada universidade x cada empresa), sem o corte do top 5.

    Só entram universidades com todas as empresas preenchidas, para a soma ser comparável.
    """
    if matriz.empty or matriz["ex_alunos_na_empresa"].notna().sum() == 0:
        return pd.DataFrame()
    m = matriz.dropna(subset=["ex_alunos_na_empresa"])
    n_emp = emps["empresa"].nunique()
    completas = m.groupby("universidade")["empresa"].nunique()
    completas = completas[completas == n_emp].index
    m = m[m["universidade"].isin(completas)]
    if m.empty:
        return pd.DataFrame()
    m = m.merge(emps[["empresa", "categoria"]], on="empresa", how="left")
    g = m.groupby("universidade", as_index=False).agg(profissionais=("ex_alunos_na_empresa", "sum"))
    for cat, sub in m.groupby("categoria"):
        g = g.merge(sub.groupby("universidade", as_index=False)["ex_alunos_na_empresa"].sum().rename(columns={"ex_alunos_na_empresa": f"em_{cat}"}), on="universidade", how="left")
    g = g.rename(columns={"universidade": "sigla"}).merge(unis[["sigla", "nome", "tipo", "uf", "ex_alunos_linkedin"]], on="sigla", how="left")
    for col in ("em_big_tech", "em_tech_br", "em_fintech", "em_banco_tradicional"):
        if col not in g:
            g[col] = 0
    g["em_tech_e_fintech"] = g["em_big_tech"].fillna(0) + g["em_tech_br"].fillna(0) + g["em_fintech"].fillna(0)
    g["pct_em_bancos"] = 100 * g["em_banco_tradicional"].fillna(0) / g["profissionais"]
    g["por_mil_ex_alunos"] = 1000 * g["profissionais"] / g["ex_alunos_linkedin"]
    if not inep.empty:
        g = g.merge(inep[["sigla", "formados_2025", "formados_areas_alvo_2025"]], on="sigla", how="left")
        g["pct_formados_areas_alvo"] = 100 * g["formados_areas_alvo_2025"] / g["formados_2025"]
        g["por_100_formados_alvo"] = 100 * g["profissionais"] / g["formados_areas_alvo_2025"]
        g["por_100_formados_todos"] = 100 * g["profissionais"] / g["formados_2025"]
        # Sem os bancos tradicionais: a pergunta do estudo é big tech e fintech.
        g["tech_fintech_por_100_formados"] = 100 * g["em_tech_e_fintech"] / g["formados_areas_alvo_2025"]
        g["tech_fintech_por_100_formados_todos"] = 100 * g["em_tech_e_fintech"] / g["formados_2025"]
        g["ex_alunos_por_formado_ano"] = g["ex_alunos_linkedin"] / g["formados_2025"]
        # FGV é separada nas leituras ajustadas; outras páginas muito acima da
        # mediana recebem alerta, sem exclusão silenciosa.
        g["pagina_nao_comparavel"] = g["sigla"].eq("FGV")
        g["alerta_pagina"] = g["ex_alunos_por_formado_ano"] >= 65
        sem_fgv = ~g["pagina_nao_comparavel"]
        for campo, rank in [
            ("profissionais", "rank_volume"),
            ("tech_fintech_por_100_formados", "rank_intensidade_alvo"),
            ("tech_fintech_por_100_formados_todos", "rank_intensidade_todos"),
        ]:
            g[rank] = pd.NA
            g.loc[sem_fgv, rank] = g.loc[sem_fgv, campo].rank(ascending=False, method="min")
        g["rank_min_sensibilidade"] = g[["rank_intensidade_alvo", "rank_intensidade_todos"]].min(axis=1)
        g["rank_max_sensibilidade"] = g[["rank_intensidade_alvo", "rank_intensidade_todos"]].max(axis=1)
    return g.sort_values(["profissionais", "sigla"], ascending=[False, True]).reset_index(drop=True)


def matriz_longa(matriz: pd.DataFrame, unis: pd.DataFrame, emps: pd.DataFrame) -> pd.DataFrame:
    """Matriz completa enriquecida para exploradores e downloads."""
    if matriz.empty:
        return pd.DataFrame()
    m = matriz.rename(columns={"universidade": "sigla", "ex_alunos_na_empresa": "profissionais"}).copy()
    m = m.merge(unis[["sigla", "nome", "tipo", "uf"]], on="sigla", how="left")
    m = m.merge(emps[["empresa", "categoria", "funcionarios_brasil_linkedin"]], on="empresa", how="left")
    totais = m.groupby("empresa")["profissionais"].transform("sum")
    m["pct_das_mencoes_matriz_empresa"] = 100 * m["profissionais"] / totais
    m["mencoes_por_100_funcionarios_linkedin"] = 100 * m["profissionais"] / m["funcionarios_brasil_linkedin"]
    return m.sort_values(["empresa", "profissionais", "sigla"], ascending=[True, False, True]).reset_index(drop=True)


def resumo_matriz(longa: pd.DataFrame) -> dict:
    """Cobertura, geografia, públicas/privadas e concentração da matriz."""
    if longa.empty:
        return {}
    total = float(longa["profissionais"].sum())

    def fatias(coluna: str) -> list[dict]:
        x = longa.groupby(coluna, as_index=False)["profissionais"].sum()
        x["pct_mencoes"] = 100 * x["profissionais"] / total
        return x.sort_values("profissionais", ascending=False).to_dict("records")

    publicas_categoria = []
    for cat, g in longa.groupby("categoria"):
        publicas_categoria.append({
            "categoria": cat,
            "profissionais": float(g["profissionais"].sum()),
            "pct_publica": float(100 * g.loc[g["tipo"] == "publica", "profissionais"].sum() / g["profissionais"].sum()),
            "pct_privada": float(100 * g.loc[g["tipo"] == "privada", "profissionais"].sum() / g["profissionais"].sum()),
        })
    concentracao = []
    cobertura = []
    for emp, g in longa.groupby("empresa"):
        top5 = g.nlargest(5, "profissionais")
        headcount = float(g["funcionarios_brasil_linkedin"].iloc[0])
        concentracao.append({
            "empresa": emp, "categoria": g["categoria"].iloc[0],
            "top_universidades": ", ".join(top5["sigla"]),
            "pct_top5_mencoes_matriz": float(100 * top5["profissionais"].sum() / g["profissionais"].sum()),
            "pct_publica": float(100 * g.loc[g["tipo"] == "publica", "profissionais"].sum() / g["profissionais"].sum()),
        })
        cobertura.append({
            "empresa": emp, "categoria": g["categoria"].iloc[0],
            "mencoes_35_universidades": float(g["profissionais"].sum()),
            "funcionarios_brasil_linkedin": headcount,
            "mencoes_por_100_funcionarios_linkedin": float(100 * g["profissionais"].sum() / headcount),
        })
    return {
        "celulas": int(len(longa)), "universidades": int(longa["sigla"].nunique()),
        "empresas": int(longa["empresa"].nunique()), "mencoes": total,
        "zeros_explicitos": int((longa["profissionais"] == 0).sum()),
        "por_tipo": fatias("tipo"), "por_uf": fatias("uf"), "por_categoria": fatias("categoria"),
        "publicas_por_categoria": publicas_categoria,
        "concentracao": sorted(concentracao, key=lambda x: (-x["pct_top5_mencoes_matriz"], x["empresa"])),
        "cobertura_matriz": sorted(cobertura, key=lambda x: (x["mencoes_por_100_funcionarios_linkedin"], x["empresa"])),
    }


def reconciliacao(base: pd.DataFrame, longa: pd.DataFrame) -> pd.DataFrame:
    """Compara os pares da 1ª coleta (top 5) com os mesmos pares na matriz."""
    if base.empty or longa.empty:
        return pd.DataFrame()
    antiga = base[~base["sigla"].str.startswith("OUTRA")][["empresa", "sigla", "funcionarios_formados"]]
    nova = longa[["empresa", "sigla", "profissionais"]]
    x = antiga.merge(nova, on=["empresa", "sigla"], how="inner")
    x = x.rename(columns={"funcionarios_formados": "primeira_coleta", "profissionais": "matriz_completa"})
    x["diferenca_matriz_menos_primeira"] = x["matriz_completa"] - x["primeira_coleta"]
    x["diferenca_abs"] = x["diferenca_matriz_menos_primeira"].abs()
    return x.sort_values(["diferenca_abs", "empresa", "sigla"], ascending=[False, True, True]).drop(columns="diferenca_abs").reset_index(drop=True)


def contra_ruf_matriz(matriz: pd.DataFrame, ruf: pd.DataFrame) -> dict:
    """RUF contra três leituras da matriz completa, sem reutilizar o top 5."""
    if matriz.empty or ruf.empty:
        return {"tabela": pd.DataFrame(), "spearman": {}, "n": 0}
    campos = {
        "por_mil_ex_alunos": "por_mil_ex_alunos",
        "por_100_formados_alvo": "por_100_formados_alvo",
        "sem_bancos_por_100_formados_alvo": "tech_fintech_por_100_formados",
    }
    x = matriz.merge(ruf[["sigla", "ruf_mercado_posicao"]], on="sigla", how="inner")
    spearman = {}
    for nome, campo in campos.items():
        rho = x[campo].rank(ascending=False).corr(x["ruf_mercado_posicao"].rank(ascending=True))
        spearman[nome] = round(float(rho), 2)
    x["rank_estudo"] = x["tech_fintech_por_100_formados"].rank(ascending=False, method="min")
    x["rank_ruf_mercado"] = x["ruf_mercado_posicao"].rank(ascending=True, method="min")
    x["diferenca"] = x["rank_ruf_mercado"] - x["rank_estudo"]
    cols = ["sigla", "nome", "tipo", "profissionais", "em_tech_e_fintech", "por_mil_ex_alunos",
            "por_100_formados_alvo", "tech_fintech_por_100_formados", "rank_estudo",
            "rank_ruf_mercado", "diferenca"]
    return {"tabela": x[cols].sort_values(["rank_estudo", "sigla"]).reset_index(drop=True),
            "spearman": spearman, "n": int(len(x))}


# Agrupa os itens do LinkedIn ("O que estudaram") em grandes áreas.
AREAS_ESTUDO = {
    "tecnologia": ["artificial intelligence", "inteligência artificial", "computer science", "information technology", "computational", "software", "data science", "information systems", "informatics", "informática", "sistemas de informação", "ciência da computação"],
    "engenharia": ["engineering", "engenharia"],
    "negocios": ["banking", "financial support services", "investments", "securities", "business", "administration", "management", "accounting", "finance", "marketing", "economics", "commerce", "logistics", "leadership", "human resources", "administração", "economia", "contabilidade"],
    "direito": ["law", "direito"],
}
FUNCOES_TECNICAS = {"Engenharia", "Tecnologia da informação", "Engineering", "Information Technology"}


def area_estudo(item: str) -> str:
    i = str(item).lower()
    # "Computer Engineering" é engenharia; sem esta ordem a fatia de
    # engenharia ficava artificialmente perto de zero.
    for area in ("engenharia", "tecnologia", "direito", "negocios"):
        if any(k in i for k in AREAS_ESTUDO[area]):
            return area
    return "outras"


def perfil_empresas(facetas: pd.DataFrame, emps: pd.DataFrame) -> pd.DataFrame:
    """Perfil de cada empresa a partir dos quadros "O que estudaram" e "O que fazem".

    As fatias são calculadas sobre os 15 itens mais comuns que o LinkedIn mostra, não sobre
    todos os funcionários (uma pessoa pode aparecer em mais de um item).
    """
    if facetas.empty or facetas["total"].notna().sum() == 0:
        return pd.DataFrame()
    f = facetas.dropna(subset=["total"]).copy()
    est = f[f["faceta"] == "o_que_estudaram"].copy()
    est["area"] = est["item"].map(area_estudo)
    contagens = est.pivot_table(index="empresa", columns="area", values="total", aggfunc="sum", fill_value=0)
    for area in ("tecnologia", "engenharia", "negocios", "direito", "outras"):
        if area not in contagens:
            contagens[area] = 0
    denominador_estudo = contagens.sum(axis=1).rename("denominador_15_itens_estudaram")
    a = 100 * contagens.div(denominador_estudo, axis=0)
    a.columns = [f"pct_estudou_{c}" for c in a.columns]
    contagens.columns = [f"n_estudou_{c}" for c in contagens.columns]
    a = a.join(contagens).join(denominador_estudo)
    fz = f[f["faceta"] == "o_que_fazem"].copy()
    fz["tecnica"] = fz["item"].isin(FUNCOES_TECNICAS)
    funcao = pd.DataFrame({
        "n_funcao_tecnica": fz.loc[fz["tecnica"]].groupby("empresa")["total"].sum(),
        "denominador_15_itens_fazem": fz.groupby("empresa")["total"].sum(),
    }).fillna({"n_funcao_tecnica": 0})
    funcao["pct_funcao_tecnica"] = 100 * funcao["n_funcao_tecnica"] / funcao["denominador_15_itens_fazem"]
    t = funcao
    def topo(df, prefixo):
        linhas = []
        for empresa, grupo in df.groupby("empresa"):
            maximo = grupo["total"].max()
            itens = sorted(grupo.loc[grupo["total"] == maximo, "item"].astype(str))
            linhas.append({
                "empresa": empresa,
                f"{prefixo}_mais_comum": itens[0],
                f"{prefixo}s_mais_comuns": " | ".join(itens),
                f"{prefixo}_empate": len(itens) > 1,
                f"{prefixo}_mais_comum_total": float(maximo),
            })
        return pd.DataFrame(linhas).set_index("empresa")

    top_est = topo(est, "curso")
    top_fz = topo(fz, "funcao")
    out = emps[["empresa", "categoria"]].merge(a, left_on="empresa", right_index=True, how="inner")
    out = out.merge(t, left_on="empresa", right_index=True, how="left").merge(top_est, left_on="empresa", right_index=True, how="left").merge(top_fz, left_on="empresa", right_index=True, how="left")
    out["engenharia_item_exibido"] = out["n_estudou_engenharia"] > 0
    if "observacao" in f:
        captura = f.assign(modo=lambda x: x["observacao"].fillna("").str.contains("filtrado").map({True: "total_filtrado", False: "quadro_exibido"})).pivot_table(index="empresa", columns="modo", values="item", aggfunc="count", fill_value=0)
        for modo in ("quadro_exibido", "total_filtrado"):
            out[f"facetas_{modo}"] = out["empresa"].map(captura.get(modo, pd.Series(dtype=float))).fillna(0).astype(int)
    # Contexto para não ler o índice dos 15 itens como fatia do quadro.
    out = out.merge(emps[["empresa", "funcionarios_brasil_linkedin"]], on="empresa", how="left")
    out["denominador_estudaram_por_100_funcionarios"] = 100 * out["denominador_15_itens_estudaram"] / out["funcionarios_brasil_linkedin"]
    out["denominador_fazem_por_100_funcionarios"] = 100 * out["denominador_15_itens_fazem"] / out["funcionarios_brasil_linkedin"]
    return out.sort_values(["pct_funcao_tecnica", "empresa"], ascending=[False, True]).reset_index(drop=True)


def perfil_categorias_ponderado(perfil: pd.DataFrame) -> pd.DataFrame:
    """Índices de categoria ponderados pelos denominadores, não média simples."""
    if perfil.empty:
        return pd.DataFrame()
    linhas = []
    for cat, g in perfil.groupby("categoria"):
        linha = {"categoria": cat, "empresas": int(len(g))}
        for area in ("tecnologia", "engenharia", "negocios", "direito", "outras"):
            linha[f"pct_estudou_{area}"] = 100 * g[f"n_estudou_{area}"].sum() / g["denominador_15_itens_estudaram"].sum()
        linha["pct_funcao_tecnica"] = 100 * g["n_funcao_tecnica"].sum() / g["denominador_15_itens_fazem"].sum()
        linha["denominador_15_itens_estudaram"] = float(g["denominador_15_itens_estudaram"].sum())
        linha["denominador_15_itens_fazem"] = float(g["denominador_15_itens_fazem"].sum())
        linha["engenharia_item_exibido"] = bool((g["n_estudou_engenharia"] > 0).any())
        linha["empresas_sem_item_engenharia"] = int((g["n_estudou_engenharia"] == 0).sum())
        linhas.append(linha)
    return pd.DataFrame(linhas)
