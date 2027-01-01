# Methodology

Full details in Portuguese: [METODOLOGIA.md](METODOLOGIA.md).

## Main base: complete matrix

`data/matriz_universidade_empresa.csv` contains every selected university at every selected company: 35 x 28 = 980 cells, collected on 2026-12-30. Totals come from each university Alumni tab on LinkedIn, Brazil filter, with the company added under “Where they work”. When that route was unavailable, name search was used and can include former employees. There are 20 explicit zeros. The sum is 166,627 mentions, not unique people.

`data/facetas_empresas.csv` contains the “What they studied” and “What they do” boxes: 28 companies x 2 boxes x 15 displayed items = 840 rows, collected on 2026-12-30 and 2026-12-31. Capture is mixed by design and disclosed: in each box, the first 5 totals came from the displayed box and the next 10 from filtering the item, 280 and 560 rows, published as `modo_captura`. Facet percentages are indexes among the 15 displayed items. Their denominator is not the whole workforce, one person can appear in more than one item, and category averages are denominator-weighted. No engineering item among the 15 is shown as no item displayed, not zero engineers. Ties for most common field or function are published as ties.

The first top-5 collection is a historical audit only. Among 118 comparable pairs, 38 values changed. The largest differences are at banks and fit different dates and internal LinkedIn disagreements. Full reconciliation is published in `docs/data/reconciliacao_coletas.csv`.

## Main readings

- **Volume:** mentions across the 28 companies.
- **Intensity:** without traditional banks, a stock of professionals divided by one year of INEP graduates. Target fields and all graduates are both published as sensitivity analysis.
- **Destination:** share of each university mentions at Itaú, Bradesco and Santander Brasil.
- **FGV:** separate in adjusted readings by explicit rule, with a toggle to include it. Other pages with at least 65 LinkedIn alumni per yearly graduate carry a warning.
- **RUF:** current correlations use the complete matrix and 26 universities. The old top-5 Spearman is historical.
- **Public references:** a ratio between LinkedIn Brazil and a public number is coverage only when scope and date match.

## Collection and ethics

- Company People tabs and university Alumni tabs, Brazil filter, aggregate totals only.
- Manual collection, no names, profiles or individual data.
- LinkedIn names map to university codes through `data/aliases.csv`. Institutions that are not universities are removed from the historical top-5 base through `data/nao_universidades.csv`.
- Missing in the historical top 5 meant no data, never zero. Zeros in the complete matrix are explicit collected values.

## External sources

- **INEP Higher Education Census 2025:** undergraduate graduates overall and in target fields, CINE broad fields 4, 5, 6 and 7. Networks sum their institutions. Fatec uses Fatec São Paulo only, code 34. Mackenzie uses Universidade Presbiteriana Mackenzie only, code 22. Graduates are a yearly flow and professionals are a stock.
- **RUF 2026:** overall rank, Market score and Market rank. RUF ranks universities, so ITA, IME, Fatec, Insper, FGV, FIAP, FEI, Mauá and Anhanguera have no score.
- **Public company references:** Bradesco conglomerate, Santander Brasil and Nubank global workforce, each with scope, date and source in `data/funcionarios_oficiais.csv`.
- **QS:** automated access is blocked with HTTP 403. We did not work around it.

## Limits

- Shows where alumni work today, not hiring or timing.
- Only people with LinkedIn, Brazil location under the platform filter, and education filled in.
- Mentions are not unique people. Two degrees can count twice.
- The list of 35 has a São Paulo bias. Institutions outside it can have strong regional pipelines.
- Fatec is one campus, Estácio and Anhanguera are networks, FGV sums schools and courses, and Mackenzie is one institution.
- LinkedIn numbers change and can disagree across tabs. Dates are stored per row and summarized in the JSON. Company and university denominators are from 2026-12-29.
