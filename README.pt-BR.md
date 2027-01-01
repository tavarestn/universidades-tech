[![CI](https://github.com/tavarestn/universidades-tech/actions/workflows/ci.yml/badge.svg)](https://github.com/tavarestn/universidades-tech/actions) ![Dados: CC BY 4.0](https://img.shields.io/badge/dados-CC%20BY%204.0-C5F03A) ![Código: MIT](https://img.shields.io/badge/c%C3%B3digo-MIT-0D2619)

# De onde vêm os profissionais das big techs, fintechs e bancos no Brasil

Estudo aberto com uma **matriz completa de 35 universidades por 28 empresas**: cada universidade foi contada em cada empresa, sem o corte do top 5. São 980 células e 166.627 menções agregadas do LinkedIn, filtro Brasil, sem nomes nem perfis.

> **Base principal:** matriz completa coletada em 2026-12-30. A primeira coleta, só com o top 5 de cada empresa, é mantida como auditoria histórica e não alimenta os resultados principais.

🌎 **English:** [README.md](README.md)

📊 **Página interativa PT/EN:** https://tavarestn.github.io/universidades-tech/

## Três perguntas, três elites

1. **Volume:** quem aparece mais nas 28 empresas? FGV 21.048, Estácio 17.852, Unip, Uninove, Anhanguera, Mackenzie e USP 10.440. **Os 3 bancos tradicionais respondem por 50,6% do total de menções; qualquer soma geral é dominada por banco.** Menção é autorrelato agregado, não pessoa única.
2. **Intensidade (estoque/fluxo):** sem bancos tradicionais e com a FGV separada, quem aparece mais por 100 formados anuais nas áreas-alvo do INEP? Insper 369, PUCRS 273, PUC-Rio 229, PUC-SP 214, ITA 177, FEI 158, Mauá 155, Unicamp 146, Mackenzie 135, FIAP 128 e USP 126, em 11º. Numerador é estoque de várias gerações; denominador é fluxo de um ano. Não é taxa de emprego de turma.
3. **Destino:** UFABC tem 67,1% das menções em bancos tradicionais, Mackenzie 60,2% e FEI 59,6%. No outro extremo, IME tem 12,0%, UFMG 14,9% e PUC-Rio 16,5%.

## O que a matriz completa corrige

- Públicas somam **32,1%** das menções em big techs, **27,8%** em fintechs, **24,0%** em techs brasileiras e **18,2%** em bancos tradicionais. O top 5 antigo mostrava 17,4%, 14,9%, 6,6% e 0%.
- Unicamp soma 3.709 menções e ITA soma 389. Eles não estavam ausentes; estavam fora do corte.
- 18 das 35 universidades são de São Paulo e concentram 71,8% das menções. Seleção da lista, localização das empresas e força institucional se misturam.
- A soma das 35 varia de 14,3 menções por 100 funcionários no LinkedIn na Hotmart a 80,9 na Salesforce. Participação dentro da matriz não é participação em todo o quadro.
- Banco Inter é a empresa mais concentrada entre as 35: cinco universidades somam 81,3% das menções da matriz.

## Sensibilidade e comparabilidade

Intensidade divide um estoque de profissionais de várias gerações pelo fluxo de formados de um ano. Não é percentual de uma turma empregada. Por isso publicamos duas réguas: áreas-alvo e todos os formados. Sem bancos, o topo muda de Insper, PUCRS, PUC-Rio, PUC-SP e ITA para Insper 275, ITA 177, FEI 158, PUCRS 141 e Mauá 137.

A FGV fica separada nas leituras ajustadas porque a página soma MBA, cursos curtos e várias escolas: 447 ex-alunos no LinkedIn por formado anual. ITA 105, PUCRS 99, FEI 89, Insper 73, PUC-Rio 71 e PUC-SP 66 recebem alerta, sem exclusão silenciosa. A mediana das 35 é cerca de 31.

## Fontes externas

| Fonte | Uso | Arquivo |
|---|---|---|
| INEP, Censo da Educação Superior 2025 | Formados totais e nas áreas-alvo | `data/inep_formados_2025.csv` |
| RUF 2026, indicador Mercado | Preferência declarada de empregadores contra a matriz | `data/ruf_2026.csv` |
| Números públicos das empresas | Razão LinkedIn Brasil por referência, com escopo e data | `data/funcionarios_oficiais.csv` |
| Facetas do LinkedIn | Índice dos 15 itens exibidos em “O que estudaram” e “O que fazem” | `data/facetas_empresas.csv` |

Com a matriz completa, o Spearman entre RUF Mercado e presença é -0,07 por mil ex-alunos, 0,13 por 100 formados nas áreas-alvo e 0,19 sem bancos, em 26 universidades. O valor antigo de 0,34 era do top 5 e não deve ser usado como resultado atual.

Nas facetas, percentuais usam a soma dos 15 itens exibidos, não todos os funcionários. Em cada quadro, os 5 primeiros totais vieram do quadro exibido e os 10 seguintes do total ao filtrar o item: 280 linhas em `quadro_exibido` e 560 em `total_filtrado`, marcados na coluna `modo_captura`. Médias de categoria são ponderadas pelos denominadores: função técnica é 29,6% nas big techs, 26,1% nas fintechs, 22,2% nas techs brasileiras e 13,5% nos bancos tradicionais, sempre como índice entre itens exibidos. Empates de curso e função mais comuns são publicados como empate, sem vencedor arbitrário.

## Escopo e ética

- **35 universidades:** públicas, privadas de elite e privadas de grande porte.
- **28 empresas:** big techs, techs brasileiras, fintechs e bancos tradicionais como controle.
- Só totais agregados das páginas públicas do LinkedIn, filtro Brasil. Nenhum nome ou perfil foi coletado.
- Menções não são pessoas únicas. Duas formações podem contar duas vezes.
- Instituições fora da lista podem ter pipelines fortes. Na primeira coleta, Unisinos tinha 1.114 pessoas na SAP, Una tinha 473 no Banco Inter e PUCPR tinha 101 na EBANX.

Metodologia completa: [METODOLOGIA.md](METODOLOGIA.md). Dicionário: [docs/data/dicionario_dados.md](docs/data/dicionario_dados.md).

## Downloads principais

- [Matriz completa](docs/data/matriz_universidade_empresa.csv)
- [Facetas com modo de captura](docs/data/facetas_empresas.csv)
- [Ranking da matriz](docs/data/ranking_matriz.csv)
- [Perfil de facetas por empresa](docs/data/perfil_empresas.csv)
- [Perfil ponderado por categoria](docs/data/perfil_categorias_ponderado.csv)
- [Reconciliação entre coletas](docs/data/reconciliacao_coletas.csv)
- [Dicionário de dados](docs/data/dicionario_dados.md)
- [JSON da página, schema 2.0.0](docs/data/resultados.json)

Artefatos históricos do top 5 levam o prefixo `historico_` e são só material de auditoria.

## Como rodar

```bash
pip install -e ".[dev]"
pytest -q
python scripts/build.py
```

A cada push na `main`, o GitHub Actions roda testes, recalcula resultados e atualiza `docs/data`.

## Estrutura

```text
data/
  matriz_universidade_empresa.csv  980 células, base principal
  facetas_empresas.csv             840 linhas, 15 itens por quadro
  universidades.csv                35 universidades
  empresas.csv                     28 empresas
  coleta.csv                       primeira coleta top 5, auditoria histórica
  inep_formados_2025.csv           denominadores oficiais
  ruf_2026.csv                     RUF Mercado
  funcionarios_oficiais.csv        referências públicas com escopo e data
src/universidades_tech/            carga, métricas e comparações externas
scripts/build.py                   JSON, CSVs e gráficos publicados
docs/                              página GitHub Pages e downloads
tests/                             fixtures e validações dos dados reais
```

## Licença e citação

Código MIT. Dados CC BY 4.0. Veja [CITATION.cff](CITATION.cff). Erros e sugestões: [issues](https://github.com/tavarestn/universidades-tech/issues).

Feito por [Antonio Tavares](https://www.linkedin.com/in/antonio-tavares-7951061b2), acadêmico de Banco de Dados na Universidade Presbiteriana Mackenzie.
