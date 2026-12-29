[![CI](https://github.com/tavarestn/universidades-tech/actions/workflows/ci.yml/badge.svg)](https://github.com/tavarestn/universidades-tech/actions) ![Dados: CC BY 4.0](https://img.shields.io/badge/dados-CC%20BY%204.0-C5F03A) ![Código: MIT](https://img.shields.io/badge/c%C3%B3digo-MIT-0D2619)

# De onde vêm os profissionais das big techs e fintechs no Brasil

Estudo aberto sobre **quais universidades mais aparecem entre os profissionais de big techs, fintechs, techs brasileiras e bancos tradicionais no Brasil**, com o ranking bruto e o ranking ajustado pelo tamanho de cada universidade.

> **Status:** primeira coleta feita em 2026-12-29 (28 empresas, 35 universidades). **Limitação importante:** o LinkedIn só mostra o número das 5 primeiras instituições de cada empresa. Por isso o estudo retrata o **top 5 de cada empresa**, não o ranking completo. Universidade fora do top 5 é **sem dado**, não zero.

🌎 **English:** [README.md](README.md)

📊 **Página interativa (PT/EN, com explorador por empresa e por universidade):** https://tavarestn.github.io/universidades-tech/

## A pergunta

Todo mundo "sabe" que USP, Unicamp e ITA dominam as big techs. Mas a USP também forma muito mais gente que quase todas as outras. Então a pergunta que interessa é dupla:

1. **Em números absolutos**, de onde vem mais gente?
2. **Proporcionalmente**, a cada mil ex-alunos de cada universidade, quantos estão nessas empresas?

O estudo também compara **públicas e privadas** e mede **quanto cada empresa depende de poucas universidades**.

## Escopo

- **35 universidades**: federais, estaduais, institutos como ITA e IME, Fatec, privadas de elite como Insper e FGV, e privadas de grande porte como Unip e Uninove, para comparação.
- **28 empresas** em quatro grupos: big techs (Google, Microsoft, Amazon, Meta e outras), techs brasileiras (Mercado Livre, iFood, VTEX e outras), fintechs (Nubank, PicPay, Inter, C6, Stone, XP e outras) e bancos tradicionais (Itaú, Bradesco, Santander) como grupo de controle.

As listas estão em [`data/universidades.csv`](data/universidades.csv) e [`data/empresas.csv`](data/empresas.csv). Sugestões de inclusão são bem-vindas.

## Fonte e ética

Totais agregados das páginas públicas do LinkedIn (aba Pessoas das empresas e aba Ex-alunos das universidades), sempre filtrados por quem mora no Brasil. **Nenhum nome ou perfil é coletado**, só os números que o LinkedIn já mostra. A coleta é manual, sem robôs. O passo a passo completo e todos os limites estão em [METODOLOGIA.md](METODOLOGIA.md).

## Como rodar

```bash
pip install -e ".[dev]"
pytest -q                  # testes com dados fictícios
python scripts/build.py    # gera docs/data/ (JSON, CSVs e gráficos)
```

A cada push na `main`, o GitHub Actions roda os testes, recalcula os resultados e atualiza a página.

## Estrutura

```
data/                 listas e coleta (CSV)
  universidades.csv   35 universidades, tipo, UF e total de ex-alunos
  empresas.csv        28 empresas, categoria e total de funcionários no Brasil
  coleta.csv          empresa × universidade × número de profissionais
  aliases.csv         nomes do LinkedIn → sigla da universidade
  nao_universidades.csv  instituições listadas pelo LinkedIn que não são universidades (ex.: ANBIMA)
src/universidades_tech/
  load.py             leitura, validação e unificação de nomes
  metrics.py          rankings, concentração, públicas x privadas
scripts/build.py      gera resultados e gráficos
docs/                 página interativa (GitHub Pages)
tests/                testes com dados fictícios
```

## Limites importantes

- Mostra onde os ex-alunos **trabalham hoje**, não quem foi contratado nem quando.
- Só conta quem tem LinkedIn e preencheu a formação.
- Universidade que não aparece na lista de uma empresa é tratada como **sem dado**, nunca como zero.
- A taxa "a cada mil ex-alunos" soma só as empresas em que a universidade entrou no top 5, então é um piso, não uma taxa exata. O tamanho da universidade vem do LinkedIn e pode incluir alunos atuais.
- Público ou privado das instituições fora da lista de 35 é classificação nossa (`data/outras_instituicoes.csv`).

## Como contribuir

Veja [CONTRIBUTING.md](CONTRIBUTING.md). Dá para ajudar coletando números de uma empresa, sugerindo universidades ou melhorando a análise.

## Licença

Código sob MIT. Dados sob CC BY 4.0: pode usar citando a fonte.

---

Feito por [Antonio Tavares](https://www.linkedin.com/in/antonio-tavares-7951061b2), acadêmico de Banco de Dados na Universidade Presbiteriana Mackenzie.


## O que a página mostra

- **Curiosidades** calculadas dos dados (nada digitado à mão)
- **Ranking** bruto e ajustado (a cada mil ex-alunos), por tipo de empresa
- **Explorador por empresa** e **por universidade**
- **Gráfico de tamanho x presença** (escala log)
- **Dependência de cada empresa** de poucas instituições, públicas x privadas e instituições fora da lista

## Como citar e reutilizar

Dados em CC BY 4.0, código em MIT. Veja [CITATION.cff](CITATION.cff). Encontrou erro ou quer incluir uma universidade? Abra uma [issue](https://github.com/tavarestn/universidades-tech/issues).

**Tags:** universidades, big techs, fintechs, bancos, LinkedIn, dados abertos, Brasil, mercado de trabalho, FGV, USP, educação.
