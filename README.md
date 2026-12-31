[![CI](https://github.com/tavarestn/universidades-tech/actions/workflows/ci.yml/badge.svg)](https://github.com/tavarestn/universidades-tech/actions) ![Data: CC BY 4.0](https://img.shields.io/badge/data-CC%20BY%204.0-C5F03A) ![Code: MIT](https://img.shields.io/badge/code-MIT-0D2619)

# Where Brazil's big tech, fintech and bank talent studied

An open study of **which universities show up most among the workforce of 28 companies in Brazil** (big techs, Brazilian tech companies, fintechs and traditional banks), with raw rankings and rankings **adjusted for each university's size**. Aggregated public LinkedIn totals only. **No names, no profiles.**

🇧🇷 **Português:** [README.pt-BR.md](README.pt-BR.md)

📊 **Interactive page (EN/PT, explore by company or by university):** https://tavarestn.github.io/universidades-tech/

> **Read this first:** LinkedIn only shows totals for the **top 5 institutions** of each company. This study therefore shows each company's **top 5**, not the full ranking. A university outside a company's top 5 is **no data**, never zero. Collected on 2026-12-29.

## The question

Everyone "knows" USP and Unicamp dominate big tech. But USP also graduates far more people than most others. So the interesting question is twofold:

1. **In absolute numbers**, where do most people come from?
2. **Proportionally**, out of every 1,000 alumni of a university, how many are at these companies?

It also compares **public vs. private** universities and measures **how much each company relies on a few institutions**.

## A few findings (first collection)

- FGV is in the top 5 of **26 of 28 companies**. USP is in 12.
- 16 of the 35 listed universities, including **Unicamp and ITA**, did not make any company's top 5 (that is "no data", not "zero").
- Adjusting for size moves **Mackenzie** and **FIAP** up sharply; Estácio and Unip lead raw counts mostly because they are huge.
- 11 of 28 companies have **no public university** in their top 5.

All numbers are recomputed from `data/` on every push; see the page for the live version.

## Checked against official sources

| Source | What we use | File |
|---|---|---|
| INEP, Higher Education Census 2025 (microdata) | Undergraduate graduates per university in 2025, overall and in business, computing, engineering and natural sciences; share from distance learning | `data/inep_formados_2025.csv` (rebuilt by `scripts/inep_formados.py`) |
| RUF 2026, Folha de S.Paulo | Overall rank and the **Market** indicator, built from Datafolha surveys of employers | `data/ruf_2026.csv` |
| Company reports | Official headcount, to measure how much of each company LinkedIn covers | `data/funcionarios_oficiais.csv` |

What this shows (first collection):

- **FGV's LinkedIn page is inflated.** It lists 447 alumni for every undergraduate FGV graduated in 2025; most universities sit between 20 and 50. The page mixes MBAs, short courses and several schools, so FGV's lead in the LinkedIn rankings should not be read as an undergraduate effect.
- **With an official yardstick** (professionals per 100 graduates per year in the target fields), Mackenzie, Unip, Insper and USP lead.
- **Employers' stated preferences and observed presence only partly agree:** Spearman 0.34 between the RUF Market rank and this study's rank (15 universities).
- **LinkedIn coverage varies a lot by company:** about 98% of Nubank's official headcount, 108% of Bradesco's and 58% of Santander Brasil's. Compare shares within a company, not across companies.
- **2nd collection, full count (all 35 universities, 980 rows)**: every university counted at every company, without the top-5 cut. ITA, IME and Unicamp now have data (389, 100 and 3,709 professionals). USP's total triples (10,440 against 3,569 in the top-5 view). Per 100 graduates per year in the target fields (INEP), Insper leads (699), then PUCRS (580), PUC-SP (425), FEI (392), Mackenzie (338), Mauá (294), PUC-Rio and FIAP (275), ITA (259), Unicamp (237) and USP (224).
- **Without the traditional banks** (big tech, Brazilian tech and fintech only, per 100 graduates a year): Insper (369), PUCRS (273), PUC-Rio (229), PUC-SP (214) and ITA (177) lead. PUC-Rio jumps because only 17% of its people at these companies are in banks; at UFABC, Mackenzie and FEI it is 60% or more.
- **Big techs in Brazil are not mostly engineers.** Across the "What they do" box, engineering and IT roles average 31% at big techs, 29% at Brazilian techs, 27% at fintechs and 12% at traditional banks. VTEX (64%), SAP (47%) and Microsoft (44%) are the most technical; Amazon and Meta in Brazil sit at 10%. Nubank is the most technical fintech (37%).

QS employer reputation was also considered, but QS blocks automated access, so it is not included.

## Scope

- **35 universities**: federal, state, institutes (ITA, IME), Fatec, elite private (Insper, FGV) and large private ones (Unip, Uninove) for comparison.
- **28 companies** in four groups: big techs, Brazilian techs, fintechs, and traditional banks as a control group.

## Data and ethics

Aggregated totals from public LinkedIn pages (company *People* tab and university *Alumni* tab), always filtered to people living in Brazil. **No names or profiles collected**, collected manually with no bots. Details and limits in [METHODOLOGY.md](METHODOLOGY.md) (English) and [METODOLOGIA.md](METODOLOGIA.md) (Portuguese).

## Run it

```bash
pip install -e ".[dev]"
pytest -q                  # tests (synthetic fixtures + real-data checks)
python scripts/build.py    # writes docs/data/ (JSON, CSVs, charts)
```

On every push to `main`, GitHub Actions runs the tests, rebuilds results and updates the page.

## Layout

```
data/                    inputs (CSV)
  universidades.csv      35 universities, type, state, LinkedIn alumni total
  empresas.csv           28 companies, category, LinkedIn Brazil headcount
  coleta.csv             company x institution x professionals (top 5 per company)
  aliases.csv            LinkedIn names -> university code
  nao_universidades.csv  institutions LinkedIn lists that are not universities (e.g. ANBIMA)
src/universidades_tech/  loading, validation, metrics
scripts/build.py         builds results and charts
docs/                    interactive page (GitHub Pages)
tests/                   tests
```

## Limits

- Shows where alumni **work today**, not hiring or timing.
- Only people with a LinkedIn profile and education filled in.
- "No data" is never zero. A person with two degrees counts for both.
- University size is measured only via LinkedIn alumni totals (which may include current students).
- The per-1,000 rate sums only the companies where a university made the top 5, so it is a floor, not an exact rate.
- Public/private for institutions outside the 35-university list is our own classification (`data/outras_instituicoes.csv`).

## Cite and contribute

Data CC BY 4.0, code MIT. See [CITATION.cff](CITATION.cff). Found an error or want a university added? Open an [issue](https://github.com/tavarestn/universidades-tech/issues).

**Topics:** universities, big tech, fintech, banks, LinkedIn, open data, Brazil, labor market, education, FGV, USP.
