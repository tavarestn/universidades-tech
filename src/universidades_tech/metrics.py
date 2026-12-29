"""Métricas do estudo.

Regra de ouro: universidade que não apareceu na lista de uma empresa é DESCONHECIDA
(NaN), não zero. O LinkedIn só mostra as escolas com mais gente.
"""
from __future__ import annotations

import pandas as pd


def base(dados: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Tabela longa: empresa, categoria, sigla, tipo, contagem, % da empresa, taxa por mil ex-alunos."""
    c = dados["coleta"].merge(
        dados["empresas"][["empresa", "categoria", "funcionarios_brasil_linkedin"]], on="empresa", how="left"
    )
    c = c.merge(
        dados["universidades"][["sigla", "nome", "tipo", "uf", "ex_alunos_linkedin"]], on="sigla", how="left"
    )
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
    return g.sort_values("profissionais", ascending=False).reset_index(drop=True)


def concentracao(b: pd.DataFrame, top: int = 5) -> pd.DataFrame:
    """Que fatia dos funcionários de cada empresa vem das `top` universidades mais citadas."""
    linhas = []
    for (emp, cat), grp in b.groupby(["empresa", "categoria"]):
        total = grp["funcionarios_brasil_linkedin"].iloc[0]
        maiores = grp.nlargest(top, "funcionarios_formados")
        linhas.append({
            "empresa": emp,
            "categoria": cat,
            "top_universidades": ", ".join(maiores["sigla"].str.replace("OUTRA: ", "", regex=False)),
            f"pct_top{top}": 100 * maiores["funcionarios_formados"].sum() / total if pd.notna(total) and total else pd.NA,
            "pct_publicas_listadas": 100 * grp.loc[grp["tipo"] == "publica", "funcionarios_formados"].sum()
            / grp["funcionarios_formados"].sum() if grp["funcionarios_formados"].sum() else pd.NA,
        })
    return pd.DataFrame(linhas).sort_values(f"pct_top{top}", ascending=False, na_position="last")


def publica_vs_privada(b: pd.DataFrame) -> pd.DataFrame:
    """Peso de públicas e privadas entre os profissionais listados, por categoria de empresa."""
    x = b[b["tipo"].isin(["publica", "privada"])]
    p = x.pivot_table(index="categoria", columns="tipo", values="funcionarios_formados", aggfunc="sum").fillna(0)
    p["pct_publica"] = 100 * p.get("publica", 0) / (p.get("publica", 0) + p.get("privada", 0))
    return p.reset_index()
