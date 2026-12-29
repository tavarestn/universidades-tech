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
