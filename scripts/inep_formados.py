"""Soma os formados (concluintes de graduação) de 2025 por universidade do estudo, com os microdados do INEP.

Uso: python scripts/inep_formados.py caminho/para/ces2025_microdados_tabela_curso.csv caminho/para/ces2025_microdados_tabela_ies.csv
Saída: data/inep_formados_2025.csv

Fonte: INEP, Censo da Educação Superior 2025, microdados (tabelas curso e ies).
https://download.inep.gov.br/microdados/microdados_censo_educacao_superior_2025.zip
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

# Como cada sigla do estudo aparece no INEP. "ies" casa o nome da instituição,
# "mant" casa a mantenedora (para redes com várias instituições), "co" fixa códigos.
REGRAS = {
    "USP": {"co": [55]},
    "UNICAMP": {"ies": r"^Universidade Estadual De Campinas$"},
    "UNESP": {"ies": r"^Universidade Estadual Paulista"},
    "UFSCAR": {"ies": r"^Universidade Federal De São Carlos$"},
    "UNIFESP": {"ies": r"^Universidade Federal De São Paulo$"},
    "UFABC": {"ies": r"^Fundação Universidade Federal Do Abc$|^Universidade Federal Do Abc$"},
    "ITA": {"co": [602]},
    "FATEC": {"co": [34]},  # a página do LinkedIn coletada é a da Fatec São Paulo
    "UFRJ": {"ies": r"^Universidade Federal Do Rio De Janeiro$"},
    "UFF": {"ies": r"^Universidade Federal Fluminense$"},
    "UERJ": {"ies": r"^Universidade Do Estado Do Rio De Janeiro$"},
    "IME": {"co": [633]},
    "UFMG": {"ies": r"^Universidade Federal De Minas Gerais$"},
    "UFRGS": {"ies": r"^Universidade Federal Do Rio Grande Do Sul$"},
    "UFSC": {"ies": r"^Universidade Federal De Santa Catarina$"},
    "UFPR": {"ies": r"^Universidade Federal Do Paraná$"},
    "UTFPR": {"ies": r"^Universidade Tecnológica Federal Do Paraná$"},
    "UNB": {"ies": r"^Universidade De Brasília$"},
    "UFPE": {"ies": r"^Universidade Federal De Pernambuco$"},
    "UFC": {"ies": r"^Universidade Federal Do Ceará$"},
    "UFBA": {"ies": r"^Universidade Federal Da Bahia$"},
    "INSPER": {"co": [1161]},
    "FGV": {"mant": r"^Fundacao Getulio Vargas$"},
    "MACKENZIE": {"co": [22]},
    "PUCSP": {"ies": r"^Pontifícia Universidade Católica De São Paulo$"},
    "FIAP": {"co": [852]},
    "FEI": {"co": [1878]},
    "MAUA": {"co": [1445]},
    "PUCRIO": {"ies": r"^Pontifícia Universidade Católica Do Rio De Janeiro$"},
    "PUCRS": {"ies": r"^Pontifícia Universidade Católica Do Rio Grande Do Sul$"},
    "PUCMINAS": {"ies": r"^Pontifícia Universidade Católica De Minas Gerais$"},
    "UNIP": {"co": [322]},
    "UNINOVE": {"mant": r"Nove De Julho"},
    "ESTACIO": {"ies": r"Estácio"},
    "ANHANGUERA": {"ies": r"Anhanguera"},
}

# Áreas gerais da classificação CINE ligadas ao que essas empresas contratam.
AREAS_ALVO = {4: "negocios", 5: "ciencias_mat_estat", 6: "computacao_tic", 7: "engenharia"}


def codigos(ies: pd.DataFrame) -> dict[str, list[int]]:
    out = {}
    for sigla, r in REGRAS.items():
        m = pd.Series(False, index=ies.index)
        if "co" in r:
            m |= ies["CO_IES"].isin(r["co"])
        if "ies" in r:
            m |= ies["NO_IES"].str.contains(r["ies"], case=False, regex=True)
        if "mant" in r:
            m |= ies["NO_MANTENEDORA"].fillna("").str.contains(r["mant"], case=False, regex=True)
        out[sigla] = sorted(ies.loc[m, "CO_IES"].astype(int).tolist())
    return out


def resumir(curso: pd.DataFrame, cods: dict[str, list[int]]) -> pd.DataFrame:
    g = curso[curso["TP_NIVEL_ACADEMICO"] == 1]  # graduação
    linhas = []
    for sigla, cs in cods.items():
        x = g[g["CO_IES"].isin(cs)]
        alvo = x[x["CO_CINE_AREA_GERAL"].isin(AREAS_ALVO)]
        tot = x["QT_CONCLUINTE_TOTAL"].sum()
        linha = {
            "sigla": sigla,
            "instituicoes_inep": len(cs),
            "formados_2025": int(tot),
            "formados_areas_alvo_2025": int(alvo["QT_CONCLUINTE_TOTAL"].sum()),
            "pct_formados_ead": round(100 * x.loc[x["TP_MODALIDADE_ENSINO"] == 2, "QT_CONCLUINTE_TOTAL"].sum() / tot, 1) if tot else None,
        }
        for co, nome in AREAS_ALVO.items():
            linha[f"formados_{nome}_2025"] = int(x.loc[x["CO_CINE_AREA_GERAL"] == co, "QT_CONCLUINTE_TOTAL"].sum())
        linhas.append(linha)
    return pd.DataFrame(linhas)


def main():
    curso_csv, ies_csv = sys.argv[1], sys.argv[2]
    cols = ["CO_IES", "TP_NIVEL_ACADEMICO", "TP_MODALIDADE_ENSINO", "CO_CINE_AREA_GERAL", "QT_CONCLUINTE_TOTAL"]
    curso = pd.read_csv(curso_csv, sep=";", encoding="utf-8-sig", usecols=cols, low_memory=False)
    ies = pd.read_csv(ies_csv, sep=";", encoding="utf-8-sig", usecols=["CO_IES", "NO_IES", "NO_MANTENEDORA"], low_memory=False)
    cods = codigos(ies)
    vazias = [s for s, c in cods.items() if not c]
    if vazias:
        raise SystemExit(f"Sem código INEP para: {vazias}")
    df = resumir(curso, cods)
    df["codigos_inep"] = [" ".join(map(str, cods[s])) for s in df["sigla"]]
    out = Path(__file__).parents[1] / "data" / "inep_formados_2025.csv"
    df.to_csv(out, index=False)
    print(df.to_string(index=False))


if __name__ == "__main__":
    main()
