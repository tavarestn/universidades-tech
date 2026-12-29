"""Testes com dados FICTÍCIOS (tests/fixtures). Nenhum número aqui é real."""
from pathlib import Path

import pandas as pd
import pytest

from universidades_tech import metrics
from universidades_tech.load import _norm, load, validate

FX = Path(__file__).parent / "fixtures"


@pytest.fixture
def dados():
    return load(FX)


def test_norm_ignora_acento_e_caixa():
    assert _norm("Universidade de São  Paulo") == _norm("universidade de sao paulo")


def test_alias_usa_maior_valor_e_nao_soma(dados):
    c = dados["coleta"]
    aaa_techx = c[(c.empresa == "TechX") & (c.sigla == "AAA")]["funcionarios_formados"].iloc[0]
    assert aaa_techx == 350


def test_nome_sem_alias_vira_outra(dados):
    assert "OUTRA: Escola Sem Alias" in set(dados["coleta"]["sigla"])


def test_ranking_bruto_e_ajustado_divergem(dados):
    r = metrics.ranking(metrics.base(dados)).set_index("sigla")
    assert r.loc["AAA", "profissionais"] == 750
    assert r.loc["AAA", "rank_bruto"] == 1
    # BBB é pequena: 100 de 10 mil = 10 por mil, mais que AAA (7,5 por mil)
    assert r.loc["BBB", "por_mil_ex_alunos"] == pytest.approx(10)
    assert r.loc["BBB", "rank_ajustado"] == 1


def test_outra_fica_fora_do_ranking(dados):
    r = metrics.ranking(metrics.base(dados))
    assert not r["sigla"].str.startswith("OUTRA").any()


def test_ausente_nao_vira_zero(dados):
    r = metrics.ranking(metrics.base(dados), "big_tech")
    assert "CCC" not in set(r["sigla"])


def test_concentracao(dados):
    c = metrics.concentracao(metrics.base(dados), top=2).set_index("empresa")
    assert c.loc["TechX", "pct_top2"] == pytest.approx(45)
    assert c.loc["FinY", "pct_publicas_listadas"] == pytest.approx(100 * 600 / 650)


def test_publica_vs_privada(dados):
    p = metrics.publica_vs_privada(metrics.base(dados)).set_index("categoria")
    assert p.loc["fintech", "pct_publica"] == pytest.approx(100)
    assert p.loc["big_tech", "pct_publica"] == pytest.approx(350 / 450 * 100)


def test_validacao_pega_empresa_desconhecida(dados):
    coleta = pd.DataFrame({"empresa": ["Fantasma"], "universidade": ["x"], "funcionarios_formados": [1.0]})
    with pytest.raises(ValueError, match="Fantasma"):
        validate(dados["universidades"], dados["empresas"], coleta)


def test_dados_reais_sao_validos():
    load(Path(__file__).parents[1] / "data")


def test_dados_reais_sem_universidade_do_estudo_escondida_em_outra():
    """Se uma universidade da lista aparece como 'OUTRA: ...', falta um alias em data/aliases.csv."""
    real = load(Path(__file__).parent.parent / "data")
    siglas = {_norm(s) for s in real["universidades"]["sigla"]}
    nomes = {_norm(n) for n in real["universidades"]["nome"]}
    for s in real["coleta"]["sigla"]:
        if s.startswith("OUTRA: "):
            assert _norm(s[7:]) not in siglas | nomes, f"falta alias para {s}"


def test_curiosidades_consistentes(dados):
    c = metrics.curiosidades(metrics.base(dados), dados)
    assert c["n_empresas"] == dados["empresas"]["empresa"].nunique()
    assert c["n_universidades_no_top5"] + len(c["sem_top5"]) == c["n_universidades_estudo"]


def test_dados_reais_toda_instituicao_de_fora_tem_tipo():
    """Public x private precisa cobrir o top 5 inteiro; cada 'OUTRA' deve estar em outras_instituicoes.csv."""
    real = load(Path(__file__).parent.parent / "data")
    b = metrics.base(real)
    sem_tipo = b[b["tipo"] == "outra"]["sigla"].unique()
    assert len(sem_tipo) == 0, f"classifique em data/outras_instituicoes.csv: {list(sem_tipo)}"
