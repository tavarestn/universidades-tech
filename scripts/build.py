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

VERDE, LIMA, CINZA = "#0D2619", "#C5F03A", "#8A9A90"
CATS = {"big_tech": "Big techs", "tech_br": "Techs brasileiras", "fintech": "Fintechs", "banco_tradicional": "Bancos tradicionais"}


def _records(df):
    return json.loads(df.to_json(orient="records", force_ascii=False))


def grafico_ranking(r, campo, titulo, arquivo):
    r = r.dropna(subset=[campo]).nlargest(15, campo).iloc[::-1]
    fig, ax = plt.subplots(figsize=(8, 6), dpi=150)
    cores = [LIMA if t == "publica" else CINZA for t in r["tipo"]]
    ax.barh(r["sigla"], r[campo], color=cores)
    ax.set_title(titulo, loc="left", fontsize=12, color=VERDE, fontweight="bold")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.text(1, -0.08, "verde-limão = pública · cinza = privada", transform=ax.transAxes, ha="right", fontsize=8, color=CINZA)
    fig.tight_layout()
    fig.savefig(arquivo)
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
    resultado = {"gerado_em": date.today().isoformat(), "linhas_coletadas": int(b["funcionarios_formados"].notna().sum()),
                 "coleta_principal": "matriz_completa_35x28", "coleta_historica": "top5_por_empresa"}

    if resultado["linhas_coletadas"] == 0:
        resultado["status"] = "aguardando_coleta"
        (out / "resultados.json").write_text(json.dumps(resultado, ensure_ascii=False, indent=2))
        print("Coleta vazia: nada para analisar ainda. Preencha data/coleta.csv.")
        return

    resultado["status"] = "ok"
    geral = metrics.ranking(b)
    resultado["ranking_geral"] = _records(geral)
    resultado["ranking_por_categoria"] = {k: _records(metrics.ranking(b, k)) for k in CATS}
    resultado["concentracao"] = _records(metrics.concentracao(b))
    resultado["publica_vs_privada"] = _records(metrics.publica_vs_privada(b))
    resultado["categorias"] = CATS
    resultado["empresas"] = _records(dados["empresas"][["empresa", "categoria", "funcionarios_brasil_linkedin"]])
    resultado["curiosidades"] = metrics.curiosidades(b, dados)
    resultado["universidades"] = _records(dados["universidades"][["sigla", "nome", "tipo", "uf", "ex_alunos_linkedin"]])
    resultado["base"] = _records(b[["empresa", "categoria", "sigla", "tipo", "funcionarios_formados", "pct_da_empresa", "por_mil_ex_alunos"]])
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
        "inflacao_linkedin": _records(inf),
        "por_formado": _records(pf),
        # Histórico: RUF calculado só com o top 5. A leitura atual é ruf_matriz.
        "ruf": {"tabela": _records(ruf["tabela"]), "spearman": ruf["spearman"], "n": ruf["n"]},
        "ruf_matriz": {"tabela": _records(ruf_matriz["tabela"]), "spearman": ruf_matriz["spearman"], "n": ruf_matriz["n"]},
        "cobertura": _records(cob),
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
    }
    (out / "resultados.json").write_text(json.dumps(resultado, ensure_ascii=False, indent=2))
    for nome, df in [("inflacao_linkedin", inf), ("por_formado", pf), ("contra_ruf", ruf["tabela"]),
                     ("contra_ruf_matriz", ruf_matriz["tabela"]), ("cobertura_linkedin", cob),
                     ("ranking_matriz", mat), ("matriz_universidade_empresa", longa),
                     ("reconciliacao_coletas", recon), ("perfil_empresas", perf),
                     ("perfil_categorias_ponderado", perf_cat), ("facetas_empresas", ext["facetas"])]:
        if not df.empty:
            df.to_csv(out / f"{nome}.csv", index=False)

    geral.to_csv(out / "ranking_geral.csv", index=False)
    metrics.concentracao(b).to_csv(out / "concentracao.csv", index=False)
    # Gráficos de compartilhamento usam a matriz completa. O ajustado exclui
    # bancos tradicionais e separa a FGV, como a história principal.
    grafico_ranking(mat, "profissionais", "Matriz completa: profissionais nas 28 empresas (volume)", out / "ranking_bruto.png")
    ajustado = mat[~mat["pagina_nao_comparavel"]] if "pagina_nao_comparavel" in mat else mat
    grafico_ranking(ajustado, "tech_fintech_por_100_formados", "Sem bancos: profissionais por 100 formados/ano nas áreas-alvo (FGV separada)", out / "ranking_ajustado.png")
    print(f"OK: matriz {len(longa)} células, {len(mat)} universidades; histórico top 5 com {resultado['linhas_coletadas']} linhas.")


if __name__ == "__main__":
    main()
