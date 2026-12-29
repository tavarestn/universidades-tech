# Como contribuir

1. **Coletar dados de uma empresa ou universidade.** Siga o passo a passo de [METODOLOGIA.md](METODOLOGIA.md), sempre com o filtro "Brasil", e abra um pull request alterando os CSVs em `data/`. Coloque a data de coleta em todas as linhas.
2. **Sugerir uma universidade ou empresa.** Abra uma issue dizendo qual e por quê.
3. **Corrigir um nome.** Se uma instituição aparece como `OUTRA` mas é uma universidade do estudo, adicione o nome em `data/aliases.csv`.
4. **Melhorar a análise.** Rode `pytest -q` antes de abrir o pull request.

Regra que não muda: **nenhum nome ou dado individual** entra no repositório. Só totais.
