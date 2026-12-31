"""Validações da matriz completa e das facetas com os dados reais."""
from pathlib import Path

import pandas as pd
import pytest

from universidades_tech import externos
from universidades_tech.load import load

DATA = Path(__file__).parents[1] / "data"


@pytest.fixture(scope="module")
def real():
    return load(DATA), externos.carregar(DATA)


def test_matriz_980_celulas_unicas(real):
    _, e = real
    m = e["matriz"]
    assert len(m) == 980
    assert m["universidade"].nunique() == 35
    assert m["empresa"].nunique() == 28
    assert not m.duplicated(["universidade", "empresa"]).any()
    assert m["ex_alunos_na_empresa"].notna().all()
    assert (m["ex_alunos_na_empresa"] >= 0).all()
    assert pd.to_datetime(m["data_coleta"]).notna().all()


def test_facetas_840_triplas_15_por_quadro(real):
    _, e = real
    f = e["facetas"]
    assert len(f) == 840
    assert not f.duplicated(["empresa", "faceta", "item"]).any()
    assert set(f.groupby(["empresa", "faceta"]).size()) == {15}
    assert f["total"].notna().all() and (f["total"] > 0).all()
    assert pd.to_datetime(f["data_coleta"]).notna().all()


def test_resumo_e_reconciliacao(real):
    d, e = real
    longa = externos.matriz_longa(e["matriz"], d["universidades"], d["empresas"])
    resumo = externos.resumo_matriz(longa)
    assert resumo["celulas"] == 980
    assert resumo["mencoes"] == pytest.approx(166627)
    publicas = {x["categoria"]: x["pct_publica"] for x in resumo["publicas_por_categoria"]}
    assert publicas["banco_tradicional"] == pytest.approx(18.2, abs=0.1)
    assert publicas["big_tech"] == pytest.approx(32.1, abs=0.1)
    from universidades_tech import metrics
    recon = externos.reconciliacao(metrics.base(d), longa)
    assert len(recon) == 118
    assert (recon["diferenca_matriz_menos_primeira"] != 0).sum() == 38


def test_sensibilidade_denominador_e_fgv(real):
    d, e = real
    m = externos.matriz_completa(e["matriz"], d["universidades"], d["empresas"], e["inep"]).set_index("sigla")
    assert m.loc["FGV", "pagina_nao_comparavel"]
    assert pd.isna(m.loc["FGV", "rank_intensidade_alvo"])
    assert m.loc["INSPER", "tech_fintech_por_100_formados"] == pytest.approx(369, abs=1)
    assert m.loc["INSPER", "tech_fintech_por_100_formados_todos"] == pytest.approx(275, abs=1)
    assert m.loc["USP", "rank_intensidade_alvo"] == 11


def test_classificacao_facetas_corrigida():
    assert externos.area_estudo("Artificial Intelligence") == "tecnologia"
    assert externos.area_estudo("Informatics") == "tecnologia"
    assert externos.area_estudo("Banking and Financial Support Services") == "negocios"
    assert externos.area_estudo("Investments and Securities") == "negocios"
    assert externos.area_estudo("Computer Engineering") == "engenharia"


def test_perfil_categoria_ponderado(real):
    d, e = real
    perfil = externos.perfil_empresas(e["facetas"], d["empresas"])
    assert {"n_funcao_tecnica", "denominador_15_itens_fazem"} <= set(perfil.columns)
    cat = externos.perfil_categorias_ponderado(perfil).set_index("categoria")
    assert cat.loc["tech_br", "pct_funcao_tecnica"] == pytest.approx(22.2, abs=0.2)
    assert cat.loc["big_tech", "pct_funcao_tecnica"] == pytest.approx(29.6, abs=0.2)
