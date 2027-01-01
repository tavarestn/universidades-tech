from pathlib import Path

from universidades_tech import externos
from universidades_tech.load import load

ROOT = Path(__file__).resolve().parents[1]


def test_empates_facetas_explicitos_e_deterministicos():
    d = load(ROOT / "data")
    e = externos.carregar(ROOT / "data")
    perfil = externos.perfil_empresas(e["facetas"], d["empresas"]).set_index("empresa")
    assert perfil.loc["Creditas", "curso_empate"]
    assert "Business Administration, Management and Operations" in perfil.loc["Creditas", "cursos_mais_comuns"]
    assert "Business/Commerce, General" in perfil.loc["Creditas", "cursos_mais_comuns"]
    assert perfil.loc["Meta", "curso_empate"]
    assert "Marketing" in perfil.loc["Meta", "cursos_mais_comuns"]
    # ordem alfabetica estavel, sem vencedor arbitrario dependente da entrada
    for texto in perfil["cursos_mais_comuns"]:
        itens = texto.split(" | ")
        assert itens == sorted(itens)


def test_modo_captura_facetas_280_560():
    e = externos.carregar(ROOT / "data")
    obs = e["facetas"]["observacao"].fillna("")
    assert int((obs == "").sum()) == 280
    assert int(obs.str.contains("filtrado").sum()) == 560
    d = load(ROOT / "data")
    perfil = externos.perfil_empresas(e["facetas"], d["empresas"])
    assert perfil["facetas_quadro_exibido"].sum() == 280
    assert perfil["facetas_total_filtrado"].sum() == 560
    assert set(perfil["facetas_quadro_exibido"]) == {10}
    assert set(perfil["facetas_total_filtrado"]) == {20}


def test_engenharia_sem_item_nao_e_zero_engenheiros():
    d = load(ROOT / "data")
    e = externos.carregar(ROOT / "data")
    perfil = externos.perfil_empresas(e["facetas"], d["empresas"])
    assert "engenharia_item_exibido" in perfil.columns
    sem = perfil[~perfil["engenharia_item_exibido"]]
    assert len(sem) > 0
    assert (sem["n_estudou_engenharia"] == 0).all()
    html = (ROOT / "docs/index.html").read_text(encoding="utf-8")
    assert "sem item exibido" in html and "no item shown" in html


def test_pagina_acessibilidade_e_historico_rotulado():
    html = (ROOT / "docs/index.html").read_text(encoding="utf-8")
    for trecho in ("<noscript>", "aria-pressed", "<caption>", 'scope="col"', "historico_ranking_geral_top5.csv"):
        assert trecho in html, trecho
    build = (ROOT / "scripts/build.py").read_text(encoding="utf-8")
    assert '"schema_version": "2.0.0"' in build
    assert '"historico"' in build
    for legado in ("ranking_geral.csv", "por_formado.csv", "contra_ruf.csv", "concentracao.csv"):
        assert legado in build  # removidos pelo build, nunca publicados com nome ambiguo


def test_ci_permissao_minima():
    ci = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
    assert "permissions: {contents: read}" in ci
    # escrita so no job publish, restrito a push na main
    assert ci.count("contents: write") == 1
    assert "github.ref == 'refs/heads/main' && github.event_name == 'push'" in ci


def test_render_usa_chaves_publicadas_no_json():
    """Regressao: renomear chave no build sem renomear no render quebrava a pagina."""
    import json
    import re

    html = (ROOT / "docs/index.html").read_text(encoding="utf-8")
    dados = json.loads((ROOT / "docs/data/resultados.json").read_text(encoding="utf-8"))
    escopos = {
        "D": dados,
        "E": dados["externos"],
        "R": dados["externos"]["resumo_matriz"],
        "H": dados["historico"],
    }
    # Acessos diretos D/E/R/H.chave usados pelo render.
    for escopo, chave in re.findall(r"\b([DERH])\.([A-Za-z_][A-Za-z0-9_]*)", html):
        assert chave in escopos[escopo], f"{escopo}.{chave} nao existe no JSON publicado"
    # Acessos aninhados D.externos.chave e D.historico.chave.
    for pai, chave in re.findall(r"\bD\.(externos|historico)\.([A-Za-z_][A-Za-z0-9_]*)", html):
        assert chave in dados[pai], f"D.{pai}.{chave} nao existe no JSON publicado"
    assert "E.cobertura" not in html
    assert "E.razao_linkedin_referencia" in html
    # Erro de rede e erro de renderizacao nao podem cair no mesmo catch silencioso.
    assert "console.error('Erro ao carregar os dados'" in html
    assert "console.error('Erro ao renderizar os dados'" in html


def test_explorador_mostra_todas_opcoes_com_campo_preenchido():
    """Regressao: datalist nativo escondia as outras opcoes ate limpar o campo."""
    html = (ROOT / "docs/index.html").read_text(encoding="utf-8")
    assert "<datalist" not in html
    assert 'role="combobox"' in html and 'role="listbox"' in html
    assert "const openAll=()=>{items=options;" in html
    assert "btn.addEventListener('pointerdown'" in html
    assert "input.addEventListener('focus',openAll)" in html
    assert "input.addEventListener('click',openAll)" in html
    # digitar filtra; selecionar pelo clique e pelo teclado
    assert "options.filter(o=>fold(o.label).includes(q)" in html
    assert "list.addEventListener('pointerdown'" in html
    assert "e.key==='Enter'" in html
    assert "Mostrar opções" in html and "Show options" in html


def test_scatter_tamanho_presenca_dominio_e_rotulos():
    """Regressao: dominio largo comprimia pontos e rotular as 35 sobrepunha nomes."""
    import json
    import math

    html = (ROOT / "docs/index.html").read_text(encoding="utf-8")
    dados = json.loads((ROOT / "docs/data/resultados.json").read_text(encoding="utf-8"))
    rows = dados["externos"]["matriz"]
    assert len(rows) == 35
    # eixos nao trocados: x = ex-alunos da pagina, y = mencoes na matriz
    assert "X(Math.log10(r.ex_alunos_linkedin))" in html
    assert "Y(Math.log10(r.profissionais))" in html
    # dominio justo aos dados, sem espaco morto ate milhoes/100 mil
    assert "const x0=3.65,x1=6.25,y0=1.88,y1=4.48" in html
    for r in rows:
        assert 3.65 < math.log10(r["ex_alunos_linkedin"]) < 6.25
        assert 1.88 < math.log10(r["profissionais"]) < 4.48
    # so destaques rotulados, FGV com anel de alerta, medianas e nota PT/EN
    assert "const labels={FGV:" in html
    assert "pagina_nao_comparavel" in html and "scatNote" in html
    assert "Linhas tracejadas são as medianas" in html
    assert "Dashed lines are the medians" in html
    assert "svg text.dotlabel{display:none}" not in html


def test_amostra_vieses_e_leitura_didatica():
    html = (ROOT / "docs/index.html").read_text(encoding="utf-8")
    for trecho in (
        "Como ler sem cair na armadilha",
        "How to read this without the trap",
        "amostra intencional",
        "purposive sample",
        "8 big techs, 11 fintechs, 6 techs brasileiras e 3 bancos tradicionais",
        "21 públicas e 14 privadas",
        "Menção não é pessoa",
        "A mention is not a person",
        "Estoque dividido por fluxo",
        "Stock divided by flow",
        "38 diferenças em 118 pares",
        "50,6% das menções",
        'id="amostra"',
        'class="hero"',
        'class="skip"',
    ):
        assert trecho in html


def test_ancoras_nao_ficam_sob_menu_fixo():
    """Regressao: no celular o menu quebrava em 3 linhas e cobria o titulo da secao."""
    html = (ROOT / "docs/index.html").read_text(encoding="utf-8")
    # respiro maior que a altura do menu fixo, desktop e celular
    assert "html{scroll-padding-top:92px" in html
    assert "section,h2{scroll-margin-top:92px}" in html
    assert "@media(max-width:640px){html{scroll-padding-top:84px}" in html
    assert "section,h2{scroll-margin-top:84px}" in html
    # regra movel do menu depois da regra base, senao flex-wrap:wrap vence
    assert html.rindex(".toc{flex-wrap:nowrap;overflow-x:auto") > html.index(".toc{position:sticky")
    assert "overflow-x:clip" in html
    # toda ancora do menu existe na pagina
    for ancora in ("conclusoes","amostra","ranking-sec","exploradores","destino","geografia","downloads","metodo"):
        assert f"#{ancora}" in html and f'id="{ancora}"' in html, ancora


def test_grok_review_qualifiers_in_same_frame():
    html=(ROOT/"docs"/"index.html").read_text(encoding="utf-8")
    for phrase in ["50,6% desse total","estoque/fluxo","Não é taxa de emprego de turma","50.6% of that total","stock/flow","not a class employment rate"]:
        assert phrase in html
    for bait in ["USP fica em 11º","USP is 11th","três elites","three different elites"]:
        assert bait not in html
