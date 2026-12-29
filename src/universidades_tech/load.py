"""Leitura e validação dos CSVs de coleta."""
from __future__ import annotations

import unicodedata
from pathlib import Path

import pandas as pd

CATEGORIAS = {"big_tech", "tech_br", "fintech", "banco_tradicional"}


def _norm(texto: str) -> str:
    """Normaliza nomes para casar variações (acentos, caixa, espaços)."""
    sem_acento = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode()
    return " ".join(sem_acento.lower().replace("-", " ").split())


def load(data_dir: str | Path) -> dict[str, pd.DataFrame]:
    d = Path(data_dir)
    unis = pd.read_csv(d / "universidades.csv", dtype={"ex_alunos_linkedin": "Float64"})
    emps = pd.read_csv(d / "empresas.csv", dtype={"funcionarios_brasil_linkedin": "Float64"})
    coleta = pd.read_csv(d / "coleta.csv", dtype={"funcionarios_formados": "Float64"})
    aliases = pd.read_csv(d / "aliases.csv")
    validate(unis, emps, coleta)
    coleta = remove_nao_universidades(coleta, d / "nao_universidades.csv")
    coleta = resolve_universidades(coleta, aliases, unis)
    arq = d / "outras_instituicoes.csv"
    outras = pd.read_csv(arq) if arq.exists() else pd.DataFrame(columns=["nome_no_linkedin", "tipo", "observacao"])
    return {"universidades": unis, "empresas": emps, "coleta": coleta, "outras": outras}


def remove_nao_universidades(coleta: pd.DataFrame, arquivo: Path) -> pd.DataFrame:
    """Tira da coleta instituições que o LinkedIn lista em 'Onde estudaram' mas não são universidades."""
    if not arquivo.exists():
        return coleta
    fora = {_norm(n) for n in pd.read_csv(arquivo)["nome_no_linkedin"]}
    return coleta[~coleta["universidade"].map(_norm).isin(fora)].reset_index(drop=True)


def validate(unis: pd.DataFrame, emps: pd.DataFrame, coleta: pd.DataFrame) -> None:
    erros = []
    if unis["sigla"].duplicated().any():
        erros.append("sigla repetida em universidades.csv")
    if emps["empresa"].duplicated().any():
        erros.append("empresa repetida em empresas.csv")
    bad = set(emps["categoria"]) - CATEGORIAS
    if bad:
        erros.append(f"categoria desconhecida: {sorted(bad)}")
    desconhecidas = set(coleta["empresa"]) - set(emps["empresa"])
    if desconhecidas:
        erros.append(f"empresa na coleta que não está em empresas.csv: {sorted(desconhecidas)}")
    if (coleta["funcionarios_formados"].dropna() < 0).any():
        erros.append("contagem negativa na coleta")
    if erros:
        raise ValueError("; ".join(erros))


def resolve_universidades(coleta: pd.DataFrame, aliases: pd.DataFrame, unis: pd.DataFrame) -> pd.DataFrame:
    """Troca o nome escrito no LinkedIn pela sigla. Nome sem alias vira 'OUTRA: <nome>'."""
    mapa = {_norm(n): s for n, s in zip(aliases["nome_no_linkedin"], aliases["sigla"])}
    mapa.update({_norm(s): s for s in unis["sigla"]})
    mapa.update({_norm(n): s for n, s in zip(unis["nome"], unis["sigla"])})
    out = coleta.copy()
    out["sigla"] = [mapa.get(_norm(n), f"OUTRA: {n}") for n in out["universidade"]]
    # Mais de um nome do LinkedIn pode cair na mesma sigla (ex.: Poli e USP).
    # Usamos o maior valor, e não a soma, porque a mesma pessoa costuma listar as duas páginas.
    out = (
        out.groupby(["empresa", "sigla"], as_index=False)["funcionarios_formados"]
        .max()
    )
    return out
