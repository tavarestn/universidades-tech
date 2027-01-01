# Dicionário de dados

Schema do JSON: `2.0.0`. Resultados atuais ficam na raiz e em `externos`. Tudo da primeira coleta top 5 fica em `historico` no JSON e em arquivos com prefixo `historico_`. Não use artefato histórico como resultado atual.

## Arquivos atuais

- `matriz_universidade_empresa.csv`: 980 células, 35 universidades por 28 empresas. Base principal.
- `ranking_matriz.csv`: volume, destino por categoria e intensidade nas duas réguas do INEP.
- `facetas_empresas.csv`: 840 linhas, com `modo_captura` igual a `quadro_exibido` em 280 linhas e `total_filtrado` em 560.
- `perfil_empresas.csv`: índice dos 15 itens por empresa, numeradores, denominadores, empates e flag de item de engenharia exibido.
- `perfil_categorias_ponderado.csv`: índices de categoria ponderados pelos denominadores.
- `concentracao_matriz.csv`, `cobertura_lista_35.csv`, `publicas_privadas_matriz.csv`, `geografia_matriz.csv`: agregados atuais da matriz.
- `paginas_linkedin_por_formado.csv`: comparabilidade das páginas do LinkedIn.
- `razao_linkedin_referencia.csv`: LinkedIn Brasil contra número público, com escopo e data.
- `reconciliacao_coletas.csv`: pares comparáveis entre top 5 e matriz completa.
- `contra_ruf_matriz.csv`: RUF Mercado contra leituras da matriz completa.
- `resultados.json`: agregados da página, datas por bloco e namespace `historico`.

## Arquivos históricos

- `historico_ranking_geral_top5.csv`, `historico_por_formado_top5.csv`, `historico_contra_ruf_top5.csv`, `historico_concentracao_top5.csv`, `historico_publicas_privadas_top5.csv`: primeira coleta top 5, só auditoria. Ausência era sem dado, nunca zero.

## Campos centrais

- `profissionais`: menções agregadas, filtro Brasil. Não é pessoa única.
- `pct_das_mencoes_matriz_empresa`: parte das menções às 35 na empresa, não de todo o quadro.
- `mencoes_por_100_funcionarios_linkedin`: menções às 35 por 100 funcionários no LinkedIn. Pode passar de 100.
- `formados_areas_alvo_2025` e `formados_2025`: denominadores INEP.
- `tech_fintech_por_100_formados` e `tech_fintech_por_100_formados_todos`: sensibilidade sem bancos. Não é percentual de turma empregada.
- `pagina_nao_comparavel`: FGV separada nas leituras ajustadas.
- `alerta_pagina`: pelo menos 65 ex-alunos por formado anual. Alerta, não exclusão.
- `denominador_15_itens_estudaram` e `denominador_15_itens_fazem`: soma dos 15 itens exibidos.
- `curso_empate`, `cursos_mais_comuns`, `funcao_empate`, `funcoes_mais_comuns`: empates explícitos e determinísticos.
- `engenharia_item_exibido`: falso significa nenhum item de engenharia entre os 15, não zero engenheiros.
- `razao_linkedin_referencia_pct`: só é cobertura quando escopo e data coincidem.
- Booleanos em CSV são `true` e `false`. Floats usam no máximo 6 algarismos significativos.

## Datas

Matriz 2026-12-30. Facetas 2026-12-30 e 2026-12-31. Empresas e universidades 2026-12-29. Primeira coleta 2026-12-29.
