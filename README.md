[![CI](https://github.com/tavarestn/universidades-tech/actions/workflows/ci.yml/badge.svg)](https://github.com/tavarestn/universidades-tech/actions) ![Data: CC BY 4.0](https://img.shields.io/badge/data-CC%20BY%204.0-C5F03A) ![Code: MIT](https://img.shields.io/badge/code-MIT-0D2619)

# Where Brazil's big tech, fintech and bank talent studied

An open study built on a **complete matrix of 35 universities by 28 companies**: every university was counted at every company, with no top-5 cut. That is 980 cells and 166,627 aggregate LinkedIn mentions, Brazil filter, with no names or profiles.

> **Main base:** complete matrix collected on 2026-12-30. The first collection, limited to each company's top 5, is kept as a historical audit and does not feed the main results.

🇧🇷 **Português:** [README.pt-BR.md](README.pt-BR.md)

📊 **Interactive page EN/PT:** https://tavarestn.github.io/universidades-tech/

## Three questions, three elites

1. **Volume:** who appears most across the 28 companies? FGV 21,048, Estácio 17,852, then Unip, Uninove, Anhanguera, Mackenzie and USP 10,440. **The 3 traditional banks account for 50.6% of total mentions; any overall sum is dominated by banks.** Mentions are aggregate self-reports, not unique people.
2. **Intensity (stock/flow):** without traditional banks and with FGV shown separately, who appears most per 100 yearly target-field graduates in INEP? Insper 369, PUCRS 273, PUC-Rio 229, PUC-SP 214, ITA 177, FEI 158, Mauá 155, Unicamp 146, Mackenzie 135, FIAP 128 and USP 126, in 11th. Numerator is a multi-generation stock; denominator is one year of flow. Not a class employment rate.
3. **Destination:** UFABC has 67.1% of its mentions at traditional banks, Mackenzie 60.2% and FEI 59.6%. At the other end, IME has 12.0%, UFMG 14.9% and PUC-Rio 16.5%.

## What the complete matrix corrects

- Public universities account for **32.1%** of big-tech mentions, **27.8%** of fintech mentions, **24.0%** of Brazilian-tech mentions and **18.2%** of traditional-bank mentions. The old top 5 showed 17.4%, 14.9%, 6.6% and 0%.
- Unicamp has 3,709 mentions and ITA has 389. They were not absent; they were outside the cut.
- 18 of the 35 universities are in São Paulo state and hold 71.8% of mentions. List selection, company location and institutional strength are intertwined.
- Mentions to the 35 range from 14.3 per 100 LinkedIn employees at Hotmart to 80.9 at Salesforce. A share inside the matrix is not a share of the whole workforce.
- Banco Inter is the most concentrated company among the 35: five universities hold 81.3% of its matrix mentions.

## Sensitivity and comparability

Intensity divides a stock of professionals from many generations by one year of graduates. It is not the share of a class employed. We therefore publish two denominators: target fields and all graduates. Without banks, the top changes from Insper, PUCRS, PUC-Rio, PUC-SP and ITA to Insper 275, ITA 177, FEI 158, PUCRS 141 and Mauá 137.

FGV is separate in adjusted readings because its page counts MBAs, short courses and several schools: 447 LinkedIn alumni per yearly graduate. ITA 105, PUCRS 99, FEI 89, Insper 73, PUC-Rio 71 and PUC-SP 66 carry a warning, with no silent exclusion. The median across the 35 is about 31.

## External sources

| Source | Use | File |
|---|---|---|
| INEP Higher Education Census 2025 | Total and target-field graduates | `data/inep_formados_2025.csv` |
| RUF 2026 Market indicator | Employer-stated preference against the matrix | `data/ruf_2026.csv` |
| Public company numbers | LinkedIn Brazil ratio to a reference, with scope and date | `data/funcionarios_oficiais.csv` |
| LinkedIn facets | Index of the 15 displayed “What they studied” and “What they do” items | `data/facetas_empresas.csv` |

With the complete matrix, Spearman correlation between RUF Market and presence is -0.07 per 1,000 alumni, 0.13 per 100 target-field graduates and 0.19 without banks, across 26 universities. The old 0.34 came from the top 5 and should not be used as the current result.

Facet percentages use the sum of the 15 displayed items, not all employees. Category averages are denominator-weighted: technical function is 29.6% at big techs, 26.1% at fintechs, 22.2% at Brazilian techs and 13.5% at traditional banks, always as an index among displayed items.

## Scope and ethics

- **35 universities:** public, elite private and large private institutions.
- **28 companies:** big techs, Brazilian techs, fintechs and traditional banks as a control group.
- Aggregate totals from public LinkedIn pages only, Brazil filter. No names or profiles were collected.
- Mentions are not unique people. Two degrees can count twice.
- Institutions outside the list can have strong pipelines. In the first collection, Unisinos had 1,114 people at SAP, Una had 473 at Banco Inter and PUCPR had 101 at EBANX.

Full methodology: [METHODOLOGY.md](METHODOLOGY.md) and [METODOLOGIA.md](METODOLOGIA.md). Data dictionary: [docs/data/dicionario_dados.md](docs/data/dicionario_dados.md).

## Main downloads

- [Complete matrix](docs/data/matriz_universidade_empresa.csv)
- [Facets with capture mode](docs/data/facetas_empresas.csv)
- [Matrix ranking](docs/data/ranking_matriz.csv)
- [Company facet profile](docs/data/perfil_empresas.csv)
- [Weighted category profile](docs/data/perfil_categorias_ponderado.csv)
- [Collection reconciliation](docs/data/reconciliacao_coletas.csv)
- [Data dictionary](docs/data/dicionario_dados.md)
- [Page JSON, schema 2.0.0](docs/data/resultados.json)

Historical top-5 artifacts carry a `historico_` prefix and are audit material only.

## Run it

```bash
pip install -e ".[dev]"
pytest -q
python scripts/build.py
```

On every push to `main`, GitHub Actions runs tests, rebuilds results and updates `docs/data`.

## Layout

```text
data/
  matriz_universidade_empresa.csv  980 cells, main base
  facetas_empresas.csv             840 rows, 15 items per box
  universidades.csv                35 universities
  empresas.csv                     28 companies
  coleta.csv                       first top-5 collection, historical audit
  inep_formados_2025.csv           official denominators
  ruf_2026.csv                     RUF Market
  funcionarios_oficiais.csv        public references with scope and date
src/universidades_tech/            loading, metrics and external comparisons
scripts/build.py                   published JSON, CSVs and charts
docs/                              GitHub Pages site and downloads
tests/                             fixtures and real-data validation
```

## License and citation

MIT code. CC BY 4.0 data. See [CITATION.cff](CITATION.cff). Errors and suggestions: [issues](https://github.com/tavarestn/universidades-tech/issues).

Made by [Antonio Tavares](https://www.linkedin.com/in/antonio-tavares-7951061b2), Database undergraduate at Universidade Presbiteriana Mackenzie.
