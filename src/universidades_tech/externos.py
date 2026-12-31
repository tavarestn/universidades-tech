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
    return x.sort_values("ex_alunos_por_formado_ano", ascending=False).reset_index(drop=True)


def por_formado(ranking: pd.DataFrame, inep: pd.DataFrame) -> pd.DataFrame:
    """Profissionais nas empresas do estudo a cada 100 formados por ano nas áreas-alvo
    (negócios, computação, engenharia e ciências exatas), pelo INEP."""
    if inep.empty or ranking.empty:
        return pd.DataFrame()
    x = ranking.merge(inep[["sigla", "formados_2025", "formados_areas_alvo_2025", "pct_formados_ead"]], on="sigla", how="inner")
    x["por_100_formados_alvo"] = 100 * x["profissionais"] / x["formados_areas_alvo_2025"]
    x["rank_por_formado"] = x["por_100_formados_alvo"].rank(ascending=False, method="min").astype("Int64")
    return x.sort_values("por_100_formados_alvo", ascending=False).reset_index(drop=True)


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
    return {"tabela": x.sort_values("rank_estudo").reset_index(drop=True), "spearman": round(float(rho), 2), "n": len(x)}


def cobertura(empresas: pd.DataFrame, oficiais: pd.DataFrame) -> pd.DataFrame:
    """Funcionários no LinkedIn (filtro Brasil) divididos pelo número oficial da empresa."""
    if oficiais.empty:
        return pd.DataFrame()
    x = empresas[["empresa", "categoria", "funcionarios_brasil_linkedin"]].merge(oficiais, on="empresa", how="inner")
    x["cobertura_pct"] = 100 * x["funcionarios_brasil_linkedin"] / x["funcionarios_oficial"]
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
    g = g.rename(columns={"universidade": "sigla"}).merge(unis[["sigla", "nome", "tipo", "ex_alunos_linkedin"]], on="sigla", how="left")
    for col in ("em_big_tech", "em_tech_br", "em_fintech", "em_banco_tradicional"):
        if col not in g:
            g[col] = 0
    g["em_tech_e_fintech"] = g["em_big_tech"].fillna(0) + g["em_tech_br"].fillna(0) + g["em_fintech"].fillna(0)
    g["pct_em_bancos"] = 100 * g["em_banco_tradicional"].fillna(0) / g["profissionais"]
    g["por_mil_ex_alunos"] = 1000 * g["profissionais"] / g["ex_alunos_linkedin"]
    if not inep.empty:
        g = g.merge(inep[["sigla", "formados_areas_alvo_2025"]], on="sigla", how="left")
        g["por_100_formados_alvo"] = 100 * g["profissionais"] / g["formados_areas_alvo_2025"]
        # Sem os bancos tradicionais: a pergunta do estudo é big tech e fintech.
        g["tech_fintech_por_100_formados"] = 100 * g["em_tech_e_fintech"] / g["formados_areas_alvo_2025"]
    return g.sort_values("profissionais", ascending=False).reset_index(drop=True)


# Agrupa os itens do LinkedIn ("O que estudaram") em grandes áreas.
AREAS_ESTUDO = {
    "tecnologia": ["computer", "information technology", "computational", "software", "data science", "information systems", "informática", "sistemas de informação", "ciência da computação"],
    "engenharia": ["engineering", "engenharia"],
    "negocios": ["business", "administration", "management", "accounting", "finance", "marketing", "economics", "commerce", "logistics", "leadership", "human resources", "administração", "economia", "contabilidade"],
    "direito": ["law", "direito"],
}
FUNCOES_TECNICAS = {"Engenharia", "Tecnologia da informação", "Engineering", "Information Technology"}


def area_estudo(item: str) -> str:
    i = str(item).lower()
    if any(k in i for k in AREAS_ESTUDO["tecnologia"]):
        return "tecnologia"
    for area in ("engenharia", "direito", "negocios"):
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
    a = est.pivot_table(index="empresa", columns="area", values="total", aggfunc="sum", fill_value=0)
    a = 100 * a.div(a.sum(axis=1), axis=0)
    a.columns = [f"pct_estudou_{c}" for c in a.columns]
    fz = f[f["faceta"] == "o_que_fazem"].copy()
    fz["tecnica"] = fz["item"].isin(FUNCOES_TECNICAS)
    t = fz.groupby("empresa").apply(lambda g: 100 * g.loc[g["tecnica"], "total"].sum() / g["total"].sum(), include_groups=False).rename("pct_funcao_tecnica")
    top_est = est.sort_values("total", ascending=False).groupby("empresa")["item"].first().rename("curso_mais_comum")
    top_fz = fz.sort_values("total", ascending=False).groupby("empresa")["item"].first().rename("funcao_mais_comum")
    out = emps[["empresa", "categoria"]].merge(a, left_on="empresa", right_index=True, how="inner")
    out = out.merge(t, left_on="empresa", right_index=True, how="left").merge(top_est, left_on="empresa", right_index=True, how="left").merge(top_fz, left_on="empresa", right_index=True, how="left")
    return out.sort_values("pct_funcao_tecnica", ascending=False).reset_index(drop=True)
