"""Testes das comparações externas, com dados FICTÍCIOS (tests/fixtures)."""
from pathlib import Path

import pandas as pd
import pytest

from universidades_tech import externos, metrics
from universidades_tech.load import load

FX = Path(__file__).parent / "fixtures"


@pytest.fixture
def tudo():
    d = load(FX)
    return d, externos.carregar(FX)


def test_inflacao_linkedin(tudo):
    d, e = tudo
    x = externos.inflacao_linkedin(d["universidades"], e["inep"]).set_index("sigla")
    assert x.loc["AAA", "ex_alunos_por_formado_ano"] == pytest.approx(25)  # 100 mil / 4 mil
    assert x.loc["BBB", "ex_alunos_por_formado_ano"] == pytest.approx(20)


def test_por_formado(tudo):
    d, e = tudo
    r = metrics.ranking(metrics.base(d))
    x = externos.por_formado(r, e["inep"]).set_index("sigla")
    assert x.loc["AAA", "por_100_formados_alvo"] == pytest.approx(100 * 750 / 2000)
    assert x.loc["BBB", "por_100_formados_alvo"] == pytest.approx(40)


def test_contra_ruf_tem_spearman(tudo):
    d, e = tudo
    r = metrics.ranking(metrics.base(d))
    out = externos.contra_ruf(r, e["ruf"])
    assert out["n"] == 3
    assert -1 <= out["spearman"] <= 1


def test_cobertura(tudo):
    d, e = tudo
    c = externos.cobertura(d["empresas"], e["oficiais"]).set_index("empresa")
    assert c.loc["TechX", "cobertura_pct"] == pytest.approx(50)


def test_matriz_so_usa_universidade_completa(tudo):
    d, e = tudo
    m = externos.matriz_completa(e["matriz"], d["universidades"], d["empresas"], e["inep"]).set_index("sigla")
    assert set(m.index) == {"AAA", "BBB"}  # CCC tem uma empresa vazia
    assert m.loc["AAA", "profissionais"] == 750
    assert m.loc["BBB", "em_fintech"] == 20


def test_arquivos_ausentes_viram_tabelas_vazias(tmp_path):
    e = externos.carregar(tmp_path)
    assert all(df.empty for df in e.values())
    assert externos.contra_ruf(pd.DataFrame(), e["ruf"])["spearman"] is None


def test_dados_reais_externos_validos():
    data = Path(__file__).parents[1] / "data"
    e = externos.carregar(data)
    unis = pd.read_csv(data / "universidades.csv")
    assert set(e["inep"]["sigla"]) == set(unis["sigla"])  # toda universidade tem formados no INEP
    assert (e["inep"]["formados_2025"] > 0).all()
    assert set(e["ruf"]["sigla"]) <= set(unis["sigla"])


def test_area_estudo():
    assert externos.area_estudo("Computer Science") == "tecnologia"
    assert externos.area_estudo("Business Administration and Management, General") == "negocios"
    assert externos.area_estudo("Law") == "direito"
    assert externos.area_estudo("Psychology") == "outras"


def test_perfil_empresas(tudo):
    d, _ = tudo
    f = pd.DataFrame({"empresa": ["TechX"] * 4, "faceta": ["o_que_estudaram", "o_que_estudaram", "o_que_fazem", "o_que_fazem"],
                      "item": ["Computer Science", "Marketing", "Engenharia", "Vendas"], "total": [60.0, 40.0, 30.0, 70.0]})
    p = externos.perfil_empresas(f, d["empresas"]).set_index("empresa")
    assert p.loc["TechX", "pct_estudou_tecnologia"] == pytest.approx(60)
    assert p.loc["TechX", "pct_funcao_tecnica"] == pytest.approx(30)
    assert p.loc["TechX", "curso_mais_comum"] == "Computer Science"


def test_matriz_separa_bancos(tudo):
    d, e = tudo
    m = externos.matriz_completa(e["matriz"], d["universidades"], d["empresas"], e["inep"]).set_index("sigla")
    assert m.loc["AAA", "em_tech_e_fintech"] == 750
    assert m.loc["AAA", "pct_em_bancos"] == 0
