# Metodologia e guia de coleta

## Pergunta

De quais universidades vêm os profissionais que trabalham hoje, no Brasil, em big techs, fintechs, techs brasileiras e bancos tradicionais? E quando ajustamos pelo tamanho de cada universidade, o ranking muda?

## Fonte

Páginas públicas do LinkedIn, aba **Pessoas** de cada empresa e aba **Ex-alunos** de cada universidade. Coletamos **só os totais** que o próprio LinkedIn mostra. Nenhum nome, perfil ou dado individual é registrado. A coleta é manual, sem robô, dentro dos termos de uso.

## Passo a passo

### 1. Empresas (`data/empresas.csv` e `data/coleta.csv`)

Para cada empresa da lista:

1. Abra a página da empresa no LinkedIn e entre na aba **Pessoas**.
2. Em **Onde moram**, clique em **Brasil**. Todos os números abaixo devem estar com esse filtro.
3. Anote em `empresas.csv`:
   - `linkedin_url`: o endereço da página da empresa
   - `funcionarios_brasil_linkedin`: o total que aparece no topo depois do filtro Brasil
   - `data_coleta`: a data, no formato AAAA-MM-DD
4. Em **Onde estudaram**, avance pela lista (setas ou "Mostrar mais") e anote **todas** as instituições que aparecerem, uma linha por instituição em `coleta.csv`:
   - `empresa`: exatamente como está em `empresas.csv`
   - `universidade`: o nome como aparece no LinkedIn
   - `funcionarios_formados`: o número ao lado
   - `data_coleta`: a data
   - `observacao`: deixe vazio
5. Opcional: se alguma universidade de `universidades.csv` não apareceu na lista, digite o nome dela na caixa de busca da aba Pessoas (com o filtro Brasil ainda ligado), anote o total e escreva `busca` na coluna `observacao`.

### 2. Universidades (`data/universidades.csv`)

Para cada universidade da lista:

1. Abra a página da universidade no LinkedIn e entre na aba **Ex-alunos**.
2. Em **Onde moram**, clique em **Brasil**.
3. Anote `linkedin_url`, `ex_alunos_linkedin` (o total no topo) e `data_coleta`.

## Métricas

- **Total bruto**: soma dos profissionais de cada universidade nas empresas do estudo.
- **A cada mil ex-alunos**: total bruto dividido pelos ex-alunos daquela universidade que moram no Brasil e estão no LinkedIn, vezes mil. Mostra a chance relativa, não o tamanho.
- **% da empresa**: que parte dos funcionários da empresa no Brasil veio de cada universidade.
- **Concentração**: que parte da empresa vem das 5 universidades com mais gente.
- **Públicas x privadas**: peso das públicas entre os profissionais listados, por tipo de empresa.

## Regras de tratamento

- Universidade que não apareceu na lista da empresa é **sem dado**, nunca zero.
- Nomes diferentes da mesma universidade (por exemplo, "Escola Politécnica da USP" e "Universidade de São Paulo") são unidos pela tabela `data/aliases.csv`. Quando os dois aparecem, usamos o **maior** valor, não a soma, porque a mesma pessoa costuma listar as duas páginas.
- Instituições fora da lista do estudo ficam guardadas como `OUTRA` e não entram no ranking.

## Fontes externas (adicionado em 2026-12-30)

- **INEP, Censo da Educação Superior 2025.** Microdados em https://download.inep.gov.br/microdados/microdados_censo_educacao_superior_2025.zip, tabelas `curso` e `ies`. Somamos `QT_CONCLUINTE_TOTAL` dos cursos de graduação (`TP_NIVEL_ACADEMICO = 1`). Áreas-alvo são as áreas gerais CINE 4 (negócios, administração e direito), 5 (ciências naturais, matemática e estatística), 6 (computação e TIC) e 7 (engenharia). Redes com várias instituições (Estácio, Anhanguera, FGV, Uninove) somam todas as instituições da rede. Para a Fatec usamos só a Fatec São Paulo (código 34), porque é a página do LinkedIn coletada; os códigos usados ficam em `codigos_inep`. Para o Mackenzie usamos só a Universidade Presbiteriana Mackenzie (código 22), que é a página do LinkedIn coletada.
- **Formados é um fluxo, ex-alunos é um estoque.** Formados de um ano servem como régua de tamanho relativo, não como total de ex-alunos.
- **RUF 2026.** Dados públicos do ranking em https://ruf.folha.uol.com.br/2026/ranking-de-universidades/mercado/. Guardamos só a posição geral, a nota e a posição no indicador Mercado. O RUF só avalia universidades, então ITA, IME, Fatec, Insper, FGV, FIAP, FEI, Mauá e Anhanguera ficam sem nota. Para a Estácio, o RUF avalia só a Universidade Estácio de Sá.
- **Funcionários oficiais.** Bradesco e Santander Brasil em 31/12/2025, pelos balanços do 4T25; Nubank em 31/12/2025, pelo 20-F, que é global (Brasil, México e Colômbia). Há um ano de diferença para a coleta do LinkedIn.
- **QS.** O site do QS bloqueia acesso automatizado (HTTP 403). Não contornamos o bloqueio.

## Matriz completa, base principal

`data/matriz_universidade_empresa.csv` tem uma linha para cada universidade e cada empresa: 35 x 28 = 980 células, coletadas em 2026-12-30. Na aba Ex-alunos de cada universidade, com o filtro Brasil, a empresa é adicionada em "Onde trabalham" e o total é anotado (`metodo = faceta`). Quando isso não é possível, usamos a busca por nome (`metodo = busca`), que também pode contar ex-funcionários. Há 20 zeros explícitos. A soma é 166.627 menções, não pessoas únicas.

`data/facetas_empresas.csv` guarda os quadros "O que estudaram" e "O que fazem" de cada empresa: 28 empresas x 2 quadros x 15 itens = 840 linhas, coletadas em 2026-12-30 e 2026-12-31. Percentuais de facetas são índices entre os 15 itens exibidos. O denominador não é o quadro inteiro, uma pessoa pode aparecer em mais de um item e médias de categoria são ponderadas pelos denominadores.

A primeira coleta top 5 é auditoria histórica. Nos 118 pares comparáveis entre as coletas, 38 valores mudaram. As maiores diferenças estão nos bancos e são compatíveis com datas diferentes e divergências internas do LinkedIn. A reconciliação completa é publicada em `docs/data/reconciliacao_coletas.csv`.

## Leitura principal

- **Volume:** menções nas 28 empresas.
- **Intensidade:** sem bancos tradicionais, estoque de profissionais dividido pelo fluxo anual de formados do INEP. Publicamos áreas-alvo e todos os formados como análise de sensibilidade.
- **Destino:** parte das menções de cada universidade em Itaú, Bradesco e Santander Brasil.
- **FGV:** separada nas leituras ajustadas por regra explícita, com botão para incluir. Outras páginas com pelo menos 65 ex-alunos por formado anual recebem alerta.
- **RUF:** correlações atuais usam a matriz completa e 26 universidades. O Spearman antigo do top 5 é histórico.
- **Referências oficiais:** razão entre LinkedIn Brasil e número público só é cobertura quando escopo e data coincidem.

## Limites

- Mostra onde os ex-alunos trabalham hoje, não quem foi contratado nem quando.
- Só conta quem tem LinkedIn e preencheu a formação.
- A matriz cobre só as 35 universidades selecionadas. Instituições fora da lista podem ter pipelines fortes e a lista tem viés paulista.
- Fatec representa a Fatec São Paulo, Estácio e Anhanguera somam redes, FGV soma escolas e cursos, e Mackenzie usa uma instituição.
- Uma pessoa com duas formações conta para as duas.
- Os números do LinkedIn são aproximados e mudam com o tempo. Toda linha tem data de coleta.


## Nota sobre a primeira coleta (2026-12-29)

Na aba Pessoas das empresas, o LinkedIn exibe totais só para as 5 primeiras instituições de "Onde estudaram". Cada empresa tem, portanto, 5 linhas em `coleta.csv`. Duas particularidades das páginas: a UFSCar tem página duplicada (usada a oficial) e a FATEC não tem página única da rede (usada a FATEC-SP). Coleta feita manualmente por terceiros na conta deles, só com totais agregados.


## Limites adicionais

- A taxa por mil ex-alunos soma só as empresas em que a universidade entrou no top 5, então é um piso.
- Público ou privado das instituições fora das 35 universidades vem de `data/outras_instituicoes.csv` (classificação nossa).
