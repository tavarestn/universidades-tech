# Dicionário de dados

## Arquivos principais

- `matriz_universidade_empresa.csv`: 980 células, 35 universidades por 28 empresas. É a base principal.
- `ranking_matriz.csv`: uma linha por universidade, com volume, destino por categoria e intensidade nas duas réguas do INEP.
- `facetas_empresas.csv`: 840 linhas, 28 empresas por 2 quadros por 15 itens exibidos pelo LinkedIn.
- `perfil_empresas.csv` e `perfil_categorias_ponderado.csv`: índices entre os 15 itens exibidos, com numeradores e denominadores.
- `reconciliacao_coletas.csv`: pares comparáveis entre a primeira coleta top 5 e a matriz completa.
- `contra_ruf_matriz.csv`: RUF Mercado contra leituras da matriz completa.
- `resultados.json`: todos os agregados usados pela página.

## Campos centrais

- `profissionais`: menções agregadas de ex-alunos da universidade na empresa, filtro Brasil. Não é pessoa única: duas formações podem contar duas vezes.
- `pct_das_mencoes_matriz_empresa`: parte das menções às 35 universidades naquela empresa. Não é parte de todo o quadro.
- `mencoes_por_100_funcionarios_linkedin`: menções às 35 universidades por 100 funcionários da empresa no LinkedIn, filtro Brasil. Pode passar de 100 por dupla formação e divergências internas do LinkedIn.
- `formados_areas_alvo_2025`: formados de graduação no INEP em negócios, ciências, computação e engenharia.
- `formados_2025`: todos os formados de graduação no INEP.
- `tech_fintech_por_100_formados`: estoque de profissionais em big techs, techs brasileiras e fintechs dividido pelo fluxo anual de formados nas áreas-alvo, vezes 100. Não é percentual de uma turma empregada.
- `tech_fintech_por_100_formados_todos`: mesma conta com todos os formados. As duas réguas formam a análise de sensibilidade.
- `pagina_nao_comparavel`: FGV, separada nas leituras ajustadas porque a página soma MBA, cursos curtos e várias escolas.
- `alerta_pagina`: página com pelo menos 65 ex-alunos no LinkedIn por formado anual. É alerta de comparabilidade, não exclusão automática.
- `denominador_15_itens_estudaram` e `denominador_15_itens_fazem`: soma dos 15 itens exibidos em cada quadro. Percentuais de facetas usam esse denominador, não todos os funcionários.
- `razao_linkedin_referencia_pct`: funcionários no LinkedIn, filtro Brasil, divididos por um número público de referência. Só é cobertura quando escopo e data coincidem.

## Coletas

A primeira coleta guardou só o top 5 de cada empresa e é mantida como auditoria histórica. Ausência nela era sem dado, nunca zero. A matriz completa substitui essa leitura nos resultados principais. Datas por bloco estão em `datas_coleta` no JSON.
