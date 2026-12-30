# Methodology (English summary)

Full details in Portuguese: [METODOLOGIA.md](METODOLOGIA.md).

1. **Companies tab:** for each of 28 companies, open the LinkedIn company page, *People* tab, filter "Where they live: Brazil", record the headcount and the totals shown under "Where they studied".
2. **Limit:** LinkedIn shows totals only for the top 5 institutions per company. Everything else is *no data*.
3. **Universities tab:** for each of 35 universities, open the *Alumni* tab, filter Brazil, record the alumni total.
4. **Names:** LinkedIn names are mapped to university codes via `data/aliases.csv`. Names that map to nothing become "OUTRA: name". Institutions that are not universities are removed (`data/nao_universidades.csv`).
5. **Metrics:** raw count per university; per-1,000-alumni rate; top-5 concentration per company; public vs. private share.
6. **Rule:** missing is never zero.
7. **Ethics:** totals only, manual collection, no names or profiles.

8. **Per-1,000 rate is a floor:** it sums only companies where the university made the top 5.
9. **Other institutions:** public/private for names outside the 35-university list comes from `data/outras_instituicoes.csv` (our classification).

## External sources (added 2026-12-30)

- **INEP, Higher Education Census 2025** microdata (`curso` and `ies` tables): undergraduate graduates (`QT_CONCLUINTE_TOTAL`, `TP_NIVEL_ACADEMICO = 1`); target fields are CINE broad fields 4, 5, 6 and 7. Networks with several institutions (Estácio, Anhanguera, FGV, Uninove) sum all of them; Fatec uses Fatec São Paulo only (code 34), the LinkedIn page collected; codes are in `codigos_inep`. Graduates are a yearly flow and alumni are a stock, so graduates are a relative size yardstick only.
- **RUF 2026** public data: overall rank, score and Market rank only. RUF ranks universities, so ITA, IME, Fatec, Insper, FGV, FIAP, FEI, Mauá and Anhanguera have no score.
- **Official headcount**: Bradesco and Santander Brasil at 2025-12-31 from Q4 2025 results; Nubank at 2025-12-31 from its 20-F, which is global.
- **QS** blocks automated access (HTTP 403); we did not work around it.
- **2nd collection** (`data/matriz_universidade_empresa.csv`, 980 rows): each university x each company from the university Alumni tab, Brazil filter, company added under "Where they work". A university enters the matrix ranking only when all 28 companies are filled.

