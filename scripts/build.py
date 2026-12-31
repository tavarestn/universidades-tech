"""Gera as tabelas, os gráficos e o JSON da página a partir de data/.

Uso: python scripts/build.py [--data data] [--out docs/data]
"""
from __future__ import annotations

import argparse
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
    resultado = {"gerado_em": date.today().isoformat(), "linhas_coletadas": int(b["funcionarios_formados"].notna().sum())}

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
    perf = externos.perfil_empresas(ext["facetas"], dados["empresas"])
    perf_cat = perf.groupby("categoria")[[c for c in perf.columns if c.startswith("pct_")]].mean().reset_index() if not perf.empty else perf
    resultado["externos"] = {
        "inflacao_linkedin": _records(inf),
        "por_formado": _records(pf),
        "ruf": {"tabela": _records(ruf["tabela"]), "spearman": ruf["spearman"], "n": ruf["n"]},
        "cobertura": _records(cob),
        "matriz": _records(mat),
        "matriz_status": "ok" if not mat.empty else "aguardando_coleta",
        "perfil_empresas": _records(perf),
        "perfil_categorias": _records(perf_cat),
    }
    (out / "resultados.json").write_text(json.dumps(resultado, ensure_ascii=False, indent=2))
    for nome, df in [("inflacao_linkedin", inf), ("por_formado", pf), ("contra_ruf", ruf["tabela"]), ("cobertura_linkedin", cob), ("ranking_matriz", mat), ("perfil_empresas", perf)]:
        if not df.empty:
            df.to_csv(out / f"{nome}.csv", index=False)

    geral.to_csv(out / "ranking_geral.csv", index=False)
    metrics.concentracao(b).to_csv(out / "concentracao.csv", index=False)
    grafico_ranking(geral, "profissionais", "Profissionais em big techs, fintechs e bancos (total)", out / "ranking_bruto.png")
    grafico_ranking(geral, "por_mil_ex_alunos", "A cada mil ex-alunos no LinkedIn, quantos estão nessas empresas", out / "ranking_ajustado.png")
    print(f"OK: {resultado['linhas_coletadas']} linhas, {len(geral)} universidades no ranking.")


if __name__ == "__main__":
    main()
