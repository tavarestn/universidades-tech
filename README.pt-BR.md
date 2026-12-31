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

## Comparação com fontes oficiais

| Fonte | O que usamos | Arquivo |
|---|---|---|
| INEP, Censo da Educação Superior 2025 (microdados) | Formados de graduação em 2025 por universidade, no total e em negócios, computação, engenharia e ciências exatas; parte que veio do ensino a distância | `data/inep_formados_2025.csv` (refeito por `scripts/inep_formados.py`) |
| RUF 2026, Folha de S.Paulo | Posição geral e o indicador **Mercado**, que vem de pesquisas Datafolha com empregadores | `data/ruf_2026.csv` |
| Relatórios das empresas | Número oficial de funcionários, para medir quanto o LinkedIn cobre de cada empresa | `data/funcionarios_oficiais.csv` |

O que isso mostra (primeira coleta):

- **A página da FGV no LinkedIn é inflada.** Ela mostra 447 ex-alunos para cada formado de graduação da FGV em 2025; a maioria das universidades fica entre 20 e 50. A página mistura MBA, cursos curtos e várias escolas, então a liderança da FGV nos rankings do LinkedIn não deve ser lida como efeito da graduação.
- **Com uma régua oficial** (profissionais a cada 100 formados por ano nas áreas-alvo), lideram Mackenzie, Unip, Insper e USP.
- **O que o RH diz preferir e onde o pessoal estudou concordam só em parte:** Spearman de 0,34 entre a posição no RUF Mercado e a posição neste estudo (15 universidades).
- **A cobertura do LinkedIn muda muito por empresa:** cerca de 98% do número oficial do Nubank, 108% do Bradesco e 58% do Santander Brasil. Compare fatias dentro de uma empresa, não entre empresas.
- **2ª coleta, contagem completa (as 35 universidades, 980 linhas)**: cada universidade contada em cada empresa, sem o corte do top 5. ITA, IME e Unicamp agora têm dado (389, 100 e 3.709 profissionais). O total da USP triplica (10.440, contra 3.569 na visão do top 5). A cada 100 formados por ano nas áreas-alvo (INEP), lidera o Insper (699), depois PUCRS (580), PUC-SP (425), FEI (392), Mackenzie (338), Mauá (294), PUC-Rio e FIAP (275), ITA (259), Unicamp (237) e USP (224).
- **Sem os bancos tradicionais** (só big techs, techs brasileiras e fintechs, a cada 100 formados por ano): lideram Insper (369), PUCRS (273), PUC-Rio (229), PUC-SP (214) e ITA (177). A PUC-Rio sobe porque só 17% do seu pessoal nessas empresas está em bancos; em UFABC, Mackenzie e FEI são 60% ou mais.
- **Big tech no Brasil não é só engenheiro.** No quadro "O que fazem", as funções de engenharia e TI são em média 31% nas big techs, 29% nas techs brasileiras, 27% nas fintechs e 12% nos bancos tradicionais. VTEX (64%), SAP (47%) e Microsoft (44%) são as mais técnicas; Amazon e Meta no Brasil ficam em 10%. O Nubank é a fintech mais técnica (37%).

A reputação entre empregadores do QS também foi considerada, mas o QS bloqueia acesso automatizado, então ficou de fora.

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
