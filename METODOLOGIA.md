# Metodologia e guia de coleta

## Pergunta

De quais universidades vêm os profissionais que trabalham hoje, no Brasil, em big techs, fintechs, techs brasileiras e bancos tradicionais? E quando ajustamos pelo tamanho de cada universidade, o ranking muda?

## Base principal: matriz completa

`data/matriz_universidade_empresa.csv` tem uma linha para cada universidade e cada empresa: 35 x 28 = 980 células, coletadas em 2026-12-30. Na aba Ex-alunos de cada universidade, com o filtro Brasil, a empresa é adicionada em "Onde trabalham" e o total é anotado (`metodo = faceta`). Quando isso não é possível, usamos a busca por nome (`metodo = busca`), que também pode contar ex-funcionários. Há 20 zeros explícitos. A soma é 166.627 menções, não pessoas únicas: duas formações podem contar duas vezes.

Fonte: páginas públicas do LinkedIn, abas Pessoas e Ex-alunos, só totais agregados. Nenhum nome, perfil ou dado individual é registrado. A coleta é manual, sem robô.

## Facetas das empresas

`data/facetas_empresas.csv` guarda os quadros "O que estudaram" e "O que fazem": 28 empresas x 2 quadros x 15 itens = 840 linhas, coletadas em 2026-12-30 e 2026-12-31.

A captura é mista e isso faz parte do método: em cada quadro, os 5 primeiros totais vieram do quadro exibido e os 10 seguintes do total obtido ao filtrar o item. São 280 linhas `quadro_exibido` e 560 `total_filtrado`, registradas em `observacao` e publicadas como `modo_captura`. Como o LinkedIn pode divergir entre barra geral e total filtrado, percentuais de facetas são índices entre os 15 itens exibidos. O denominador não é o quadro inteiro, uma pessoa pode aparecer em mais de um item e médias de categoria são ponderadas pelos denominadores. Quando nenhum item de engenharia entra nos 15, publicamos "sem item exibido", não uma conclusão de zero engenheiros. Empates de curso ou função mais comum são publicados como empate, com todos os itens empatados.

## Leitura principal

- **Volume:** menções nas 28 empresas.
- **Intensidade:** sem bancos tradicionais, estoque de profissionais dividido pelo fluxo anual de formados do INEP. Publicamos áreas-alvo e todos os formados como análise de sensibilidade, com denominadores e faixa de posições. Não é percentual de uma turma empregada.
- **Destino:** parte das menções de cada universidade em Itaú, Bradesco e Santander Brasil, e nas demais categorias.
- **FGV:** separada nas leituras ajustadas por regra explícita, com botão para incluir só nessas leituras. Outras páginas com pelo menos 65 ex-alunos por formado anual recebem alerta, sem exclusão silenciosa.
- **RUF:** correlações atuais usam a matriz completa e 26 universidades. O Spearman antigo do top 5 é histórico.
- **Referências oficiais:** razão entre LinkedIn Brasil e número público só é cobertura quando escopo e data coincidem.

## Fontes externas

- **INEP, Censo da Educação Superior 2025.** Microdados em https://download.inep.gov.br/microdados/microdados_censo_educacao_superior_2025.zip, tabelas `curso` e `ies`. Somamos `QT_CONCLUINTE_TOTAL` dos cursos de graduação (`TP_NIVEL_ACADEMICO = 1`). Áreas-alvo são as áreas gerais CINE 4 (negócios, administração e direito), 5 (ciências naturais, matemática e estatística), 6 (computação e TIC) e 7 (engenharia). Redes com várias instituições (Estácio, Anhanguera, FGV, Uninove) somam todas as instituições da rede. Para a Fatec usamos só a Fatec São Paulo (código 34), porque é a página do LinkedIn coletada; os códigos usados ficam em `codigos_inep`. Para o Mackenzie usamos só a Universidade Presbiteriana Mackenzie (código 22), que é a página do LinkedIn coletada.
- **Formados é um fluxo, ex-alunos é um estoque.** Formados de um ano servem como régua de tamanho relativo, não como total de ex-alunos.
- **RUF 2026.** Dados públicos em https://ruf.folha.uol.com.br/2026/ranking-de-universidades/mercado/. Guardamos posição geral, nota e posição no indicador Mercado. O RUF só avalia universidades, então ITA, IME, Fatec, Insper, FGV, FIAP, FEI, Mauá e Anhanguera ficam sem nota. Para a Estácio, o RUF avalia só a Universidade Estácio de Sá.
- **Funcionários oficiais.** Bradesco e Santander Brasil em 31/12/2025, pelos balanços do 4T25; Nubank em 31/12/2025, pelo 20-F global (Brasil, México e Colômbia). Há um ano de diferença para a coleta do LinkedIn. Escopo, data e fonte ficam em `data/funcionarios_oficiais.csv`.
- **QS.** O site do QS bloqueia acesso automatizado (HTTP 403). Não contornamos o bloqueio.

## Datas por bloco

Matriz em 2026-12-30. Facetas em 2026-12-30 e 2026-12-31. Empresas e universidades em 2026-12-29, incluindo os denominadores de funcionários no LinkedIn usados na cobertura da lista. Primeira coleta top 5 em 2026-12-29. Datas por linha ficam nos CSVs e resumidas em `datas_coleta` no JSON.

## Limites

- Mostra onde os ex-alunos trabalham hoje, não quem foi contratado nem quando.
- Só conta quem tem LinkedIn, mora no Brasil no filtro da plataforma e preencheu a formação.
- A matriz cobre só as 35 universidades selecionadas, 18 delas de São Paulo. Instituições fora da lista podem ter pipelines fortes.
- Fatec representa a Fatec São Paulo, Estácio e Anhanguera somam redes, FGV soma escolas e cursos, e Mackenzie usa uma instituição.
- Os números do LinkedIn são aproximados, mudam com o tempo e podem divergir entre abas e modos de captura.
- Só totais agregados. Nenhum nome ou perfil individual foi coletado.

## Auditoria histórica: primeira coleta top 5

Na aba Pessoas das empresas, o LinkedIn exibe totais só para as 5 primeiras instituições de "Onde estudaram". A primeira coleta, de 2026-12-29, guardou esse top 5 em `data/coleta.csv`. Ela não alimenta os resultados principais. Ausência nela era sem dado, nunca zero. Nomes diferentes da mesma universidade são unidos por `data/aliases.csv`; quando dois aparecem, usamos o maior valor, não a soma. Instituições fora da lista ficam como `OUTRA`, com tipo em `data/outras_instituicoes.csv`, e não entram no ranking histórico. Não universidades são removidas por `data/nao_universidades.csv`.

Nos 118 pares comparáveis entre as coletas, 38 valores mudaram. As maiores diferenças estão nos bancos e são compatíveis com datas diferentes e divergências internas do LinkedIn. A reconciliação completa é publicada em `docs/data/reconciliacao_coletas.csv`. Artefatos dessa coleta são publicados só com prefixo `historico_` e, no JSON, dentro de `historico`.

Particularidades registradas: UFSCar tem página duplicada e foi usada a oficial. Fatec não tem página única da rede e foi usada a Fatec São Paulo. A coleta foi manual, só com totais agregados.
