"""Métricas do estudo.

Regra de ouro: universidade que não apareceu na lista de uma empresa é DESCONHECIDA
(NaN), não zero. O LinkedIn só mostra as escolas com mais gente.
"""
from __future__ import annotations

import json

import pandas as pd


def base(dados: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Tabela longa: empresa, categoria, sigla, tipo, contagem, % da empresa, taxa por mil ex-alunos."""
    c = dados["coleta"].merge(
        dados["empresas"][["empresa", "categoria", "funcionarios_brasil_linkedin"]], on="empresa", how="left"
    )
    c = c.merge(
        dados["universidades"][["sigla", "nome", "tipo", "uf", "ex_alunos_linkedin"]], on="sigla", how="left"
    )
    # Instituições fora da lista do estudo: tipo vem de data/outras_instituicoes.csv (se existir).
    outras = dados.get("outras")
    if outras is not None and len(outras):
        mapa = {f"OUTRA: {n}": t for n, t in zip(outras["nome_no_linkedin"], outras["tipo"])}
        c["tipo"] = c["tipo"].fillna(c["sigla"].map(mapa))
    c["tipo"] = c["tipo"].fillna("outra")
    c["pct_da_empresa"] = 100 * c["funcionarios_formados"] / c["funcionarios_brasil_linkedin"]
    c["por_mil_ex_alunos"] = 1000 * c["funcionarios_formados"] / c["ex_alunos_linkedin"]
    return c


def ranking(b: pd.DataFrame, categoria: str | None = None) -> pd.DataFrame:
    """Ranking das universidades do estudo (soma bruta e taxa ajustada pelo tamanho)."""
    x = b[~b["sigla"].str.startswith("OUTRA")]
    if categoria:
        x = x[x["categoria"] == categoria]
    g = x.groupby(["sigla", "nome", "tipo"], as_index=False).agg(
        profissionais=("funcionarios_formados", "sum"),
        empresas_com_dado=("funcionarios_formados", "count"),
        ex_alunos_linkedin=("ex_alunos_linkedin", "first"),
    )
    g["por_mil_ex_alunos"] = 1000 * g["profissionais"] / g["ex_alunos_linkedin"]
    g["rank_bruto"] = g["profissionais"].rank(ascending=False, method="min").astype("Int64")
    g["rank_ajustado"] = g["por_mil_ex_alunos"].rank(ascending=False, method="min").astype("Int64")
    return g.sort_values(["profissionais", "sigla"], ascending=[False, True]).reset_index(drop=True)


def concentracao(b: pd.DataFrame, top: int = 5) -> pd.DataFrame:
    """Que fatia dos funcionários de cada empresa vem das `top` universidades mais citadas."""
    linhas = []
    for (emp, cat), grp in b.groupby(["empresa", "categoria"]):
        total = grp["funcionarios_brasil_linkedin"].iloc[0]
        maiores = grp.sort_values(["funcionarios_formados", "sigla"], ascending=[False, True]).head(top)
        linhas.append({
            "empresa": emp,
            "categoria": cat,
            "top_universidades": ", ".join(maiores["sigla"].str.replace("OUTRA: ", "", regex=False)),
            f"pct_top{top}": 100 * maiores["funcionarios_formados"].sum() / total if pd.notna(total) and total else pd.NA,
            "pct_publicas_listadas": 100 * grp.loc[grp["tipo"] == "publica", "funcionarios_formados"].sum()
            / grp["funcionarios_formados"].sum() if grp["funcionarios_formados"].sum() else pd.NA,
        })
    return pd.DataFrame(linhas).sort_values([f"pct_top{top}", "empresa"], ascending=[False, True], na_position="last").reset_index(drop=True)


def publica_vs_privada(b: pd.DataFrame) -> pd.DataFrame:
    """Peso de públicas e privadas entre os profissionais listados, por categoria de empresa."""
    x = b[b["tipo"].isin(["publica", "privada"])]
    p = x.pivot_table(index="categoria", columns="tipo", values="funcionarios_formados", aggfunc="sum").fillna(0)
    p["pct_publica"] = 100 * p.get("publica", 0) / (p.get("publica", 0) + p.get("privada", 0))
    return p.reset_index()


def curiosidades(b: pd.DataFrame, dados: dict[str, pd.DataFrame]) -> dict:
    """Números-chave para as curiosidades da página. Tudo calculado, nada digitado à mão."""
    n_emp = int(b["empresa"].nunique())
    est = b[~b["sigla"].str.startswith("OUTRA")]
    por_uni = est.groupby("sigla")["empresa"].nunique().sort_values(ascending=False)
    sem_top5 = sorted(set(dados["universidades"]["sigla"]) - set(por_uni.index))
    # maior dependência de uma única instituição em uma empresa
    i = b["pct_da_empresa"].idxmax()
    local = b.loc[i]
    # célula empresa x universidade (do estudo) com maior taxa por mil ex-alunos
    j = est["por_mil_ex_alunos"].idxmax()
    celula = est.loc[j]
    outras = (
        b[b["sigla"].str.startswith("OUTRA")]
        .assign(nome=lambda x: x["sigla"].str.replace("OUTRA: ", "", regex=False))
        .groupby("nome", as_index=False)
        .agg(profissionais=("funcionarios_formados", "sum"), empresas=("empresa", "nunique"))
        .sort_values(["profissionais", "nome"], ascending=[False, True])
    )
    sem_publica = [
        e for e, g in b.groupby("empresa") if not (g["tipo"] == "publica").any()
    ]
    unis = dados["universidades"].set_index("sigla")["ex_alunos_linkedin"].dropna()
    return {
        "n_empresas": n_emp,
        "n_universidades_estudo": int(len(dados["universidades"])),
        "n_universidades_no_top5": int(len(por_uni)),
        "empresas_por_universidade": {k: int(v) for k, v in por_uni.items()},
        "sem_top5": sem_top5,
        "dependencia_maxima": {
            "empresa": local["empresa"], "instituicao": str(local["sigla"]).replace("OUTRA: ", ""),
            "pct": float(local["pct_da_empresa"]),
        },
        "celula_maior_taxa": {
            "empresa": celula["empresa"], "sigla": celula["sigla"], "por_mil": float(celula["por_mil_ex_alunos"]),
        },
        "outras_top": json.loads(outras.head(10).to_json(orient="records", force_ascii=False)),
        "empresas_sem_publica_no_top5": sem_publica,
        "maior_universidade": {"sigla": unis.idxmax(), "ex_alunos": float(unis.max())},
        "menor_universidade": {"sigla": unis.idxmin(), "ex_alunos": float(unis.min())},
    }
