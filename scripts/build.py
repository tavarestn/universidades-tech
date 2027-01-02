"""Gera as tabelas, os gráficos e o JSON da página a partir de data/.

Uso: python scripts/build.py [--data data] [--out docs/data]
"""
from __future__ import annotations

import argparse
import csv
import json
from datetime import date
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from universidades_tech import externos, metrics  # noqa: E402
from universidades_tech.load import load  # noqa: E402

PRETO, GRAFITE, FUNDO, EIXO = "#111111", "#59595E", "#FAFAF7", "#3A3A3D"
CATS = {"big_tech": "Big techs", "tech_br": "Techs brasileiras", "fintech": "Fintechs", "banco_tradicional": "Bancos tradicionais"}


def _records(df):
    return json.loads(df.to_json(orient="records", force_ascii=False))


def _csv(df, caminho):
    """CSV determinístico e amigável fora do Python: booleanos minúsculos e floats curtos."""
    x = df.copy()
    for coluna in x.select_dtypes(include="bool").columns:
        x[coluna] = x[coluna].map({True: "true", False: "false"})
    x.to_csv(caminho, index=False, float_format="%.6g", lineterminator="\n")


def grafico_ranking(r, campo, titulo, arquivo):
    r = r.dropna(subset=[campo]).nlargest(15, campo).iloc[::-1]
    fig, ax = plt.subplots(figsize=(8, 6), dpi=150)
    fig.patch.set_facecolor(FUNDO)
    ax.set_facecolor(FUNDO)
    cores = [PRETO if t == "publica" else GRAFITE for t in r["tipo"]]
    ax.barh(r["sigla"], r[campo], color=cores)
    ax.set_title(titulo, loc="left", fontsize=12, color=PRETO, fontweight="bold")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(EIXO)
    ax.tick_params(axis="x", colors=EIXO, labelcolor=EIXO)
    ax.tick_params(axis="y", colors=EIXO, labelcolor=PRETO)
    ax.text(1, -0.08, "preto = pública · grafite = privada", transform=ax.transAxes, ha="right", fontsize=8, color=GRAFITE)
    fig.tight_layout()
    fig.savefig(arquivo, facecolor=FUNDO)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data")
    ap.add_argument("--out", default="docs/data")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    dados = load(a.data)
    b = metrics.base(dados)
    linhas_historicas = int(b["funcionarios_formados"].notna().sum())
    resultado = {"schema_version": "2.0.0", "gerado_em": date.today().isoformat(),
                 "coleta_principal": "matriz_completa_35x28", "coleta_historica": "top5_por_empresa",
                 "historico": {"linhas_coletadas_top5": linhas_historicas}}

    if linhas_historicas == 0:
        resultado["status"] = "aguardando_coleta"
        (out / "resultados.json").write_text(json.dumps(resultado, ensure_ascii=False, indent=2))
        print("Coleta vazia: nada para analisar ainda. Preencha data/coleta.csv.")
        return

    resultado["status"] = "ok"
    geral = metrics.ranking(b)
    resultado["categorias"] = CATS
    resultado["empresas"] = _records(dados["empresas"][["empresa", "categoria", "funcionarios_brasil_linkedin"]])
    resultado["universidades"] = _records(dados["universidades"][["sigla", "nome", "tipo", "uf", "ex_alunos_linkedin"]])
    resultado["historico"].update({
        "aviso": "Primeira coleta top 5. Auditoria histórica; não alimenta os resultados principais.",
        "ranking_geral_top5": _records(geral),
        "ranking_por_categoria_top5": {k: _records(metrics.ranking(b, k)) for k in CATS},
        "concentracao_top5": _records(metrics.concentracao(b)),
        "publica_vs_privada_top5": _records(metrics.publica_vs_privada(b)),
        "curiosidades_top5": metrics.curiosidades(b, dados),
        "base_top5": _records(b[["empresa", "categoria", "sigla", "tipo", "funcionarios_formados", "pct_da_empresa", "por_mil_ex_alunos"]]),
    })
    # Comparações com fontes externas (INEP, RUF, relatórios das empresas, 2ª coleta)
    ext = externos.carregar(a.data)
    inf = externos.inflacao_linkedin(dados["universidades"], ext["inep"])
    pf = externos.por_formado(geral, ext["inep"])
    ruf = externos.contra_ruf(geral, ext["ruf"])
    cob = externos.cobertura(dados["empresas"], ext["oficiais"])
    mat = externos.matriz_completa(ext["matriz"], dados["universidades"], dados["empresas"], ext["inep"])
    longa = externos.matriz_longa(ext["matriz"], dados["universidades"], dados["empresas"])
    resumo = externos.resumo_matriz(longa)
    recon = externos.reconciliacao(b, longa)
    ruf_matriz = externos.contra_ruf_matriz(mat, ext["ruf"])
    perf = externos.perfil_empresas(ext["facetas"], dados["empresas"])
    perf_cat = externos.perfil_categorias_ponderado(perf)
    datas = {}
    coleta_raw = Path(a.data) / "coleta.csv"
    if coleta_raw.exists():
        with coleta_raw.open(encoding="utf-8") as fh:
            valores = [r["data_coleta"] for r in csv.DictReader(fh) if r.get("data_coleta")]
        if valores:
            datas["primeira_coleta"] = {"inicio": min(valores), "fim": max(valores)}
    for nome, df, coluna in [
        ("matriz", ext["matriz"], "data_coleta"),
        ("facetas", ext["facetas"], "data_coleta"),
        ("universidades", dados["universidades"], "data_coleta"),
        ("empresas", dados["empresas"], "data_coleta"),
    ]:
        if coluna in df and df[coluna].notna().any():
            datas[nome] = {"inicio": str(df[coluna].min()), "fim": str(df[coluna].max())}
    resultado["datas_coleta"] = datas
    resultado["externos"] = {
        "paginas_linkedin_por_formado": _records(inf),
        "ruf_matriz": {"tabela": _records(ruf_matriz["tabela"]), "spearman": ruf_matriz["spearman"], "n": ruf_matriz["n"]},
        "razao_linkedin_referencia": _records(cob),
        "matriz": _records(mat),
        "matriz_longa": _records(longa),
        "resumo_matriz": resumo,
        "reconciliacao": {
            "pares_comparados": int(len(recon)),
            "pares_diferentes": int((recon["diferenca_matriz_menos_primeira"] != 0).sum()) if not recon.empty else 0,
            "maiores_diferencas": _records(recon.head(10)),
        },
        "matriz_status": "ok" if not mat.empty else "aguardando_coleta",
        "perfil_empresas": _records(perf),
        "perfil_categorias": _records(perf_cat),
        "captura_facetas": {
            "quadro_exibido": int((ext["facetas"]["observacao"].fillna("") == "").sum()),
            "total_filtrado": int(ext["facetas"]["observacao"].fillna("").str.contains("filtrado").sum()),
            "nota": "Em cada quadro, os 5 primeiros totais vieram do quadro exibido e os 10 seguintes do total ao filtrar o item.",
        },
    }
    resultado["historico"]["externos_top5"] = {
        "por_formado_top5": _records(pf),
        "ruf_top5": {"tabela": _records(ruf["tabela"]), "spearman": ruf["spearman"], "n": ruf["n"]},
    }
    (out / "resultados.json").write_text(json.dumps(resultado, ensure_ascii=False, indent=2) + "\n")
    facetas_publicadas = ext["facetas"].copy()
    facetas_publicadas["modo_captura"] = facetas_publicadas["observacao"].fillna("").str.contains("filtrado").map(
        {True: "total_filtrado", False: "quadro_exibido"})
    import pandas as pd
    tabelas = [
        ("paginas_linkedin_por_formado", inf),
        ("contra_ruf_matriz", ruf_matriz["tabela"]),
        ("razao_linkedin_referencia", cob),
        ("ranking_matriz", mat),
        ("matriz_universidade_empresa", longa),
        ("reconciliacao_coletas", recon),
        ("perfil_empresas", perf),
        ("perfil_categorias_ponderado", perf_cat),
        ("facetas_empresas", facetas_publicadas),
        ("concentracao_matriz", pd.DataFrame(resumo["concentracao"])),
        ("cobertura_lista_35", pd.DataFrame(resumo["cobertura_matriz"])),
        ("publicas_privadas_matriz", pd.DataFrame(resumo["publicas_por_categoria"])),
        ("geografia_matriz", pd.DataFrame(resumo["por_uf"])),
        ("historico_ranking_geral_top5", geral),
        ("historico_por_formado_top5", pf),
        ("historico_contra_ruf_top5", ruf["tabela"]),
        ("historico_concentracao_top5", metrics.concentracao(b)),
        ("historico_publicas_privadas_top5", metrics.publica_vs_privada(b)),
    ]
    for nome, df in tabelas:
        if not df.empty:
            _csv(df, out / f"{nome}.csv")
    # Remove nomes legados ambíguos de builds anteriores.
    for legado in ("inflacao_linkedin.csv", "por_formado.csv", "contra_ruf.csv", "cobertura_linkedin.csv",
                   "ranking_geral.csv", "concentracao.csv"):
        (out / legado).unlink(missing_ok=True)
    # Gráficos de compartilhamento usam a matriz completa. O ajustado exclui
    # bancos tradicionais e separa a FGV, como a história principal.
    grafico_ranking(mat, "profissionais", "Volume nas 28 empresas (3 bancos = 50,6% do total; menções agregadas)", out / "ranking_bruto.png")
    ajustado = mat[~mat["pagina_nao_comparavel"]] if "pagina_nao_comparavel" in mat else mat
    grafico_ranking(ajustado, "tech_fintech_por_100_formados", "Intensidade (estoque/fluxo): sem bancos, FGV separada, por 100 formados/ano áreas-alvo", out / "ranking_ajustado.png")
    print(f"OK: matriz {len(longa)} células, {len(mat)} universidades; histórico top 5 com {linhas_historicas} linhas.")


if __name__ == "__main__":
    main()
