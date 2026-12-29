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

## Limites

- Mostra onde os ex-alunos trabalham hoje, não quem foi contratado nem quando.
- Só conta quem tem LinkedIn e preencheu a formação.
- O LinkedIn mostra só as escolas mais frequentes em cada empresa, então universidades menores tendem a ficar sem dado.
- Uma pessoa com duas formações conta para as duas.
- Os números do LinkedIn são aproximados e mudam com o tempo. Toda linha tem data de coleta.


## Nota sobre a primeira coleta (2026-12-29)

Na aba Pessoas das empresas, o LinkedIn exibe totais só para as 5 primeiras instituições de "Onde estudaram". Cada empresa tem, portanto, 5 linhas em `coleta.csv`. Duas particularidades das páginas: a UFSCar tem página duplicada (usada a oficial) e a FATEC não tem página única da rede (usada a FATEC-SP). Coleta feita manualmente por terceiros na conta deles, só com totais agregados.


## Limites adicionais

- A taxa por mil ex-alunos soma só as empresas em que a universidade entrou no top 5, então é um piso.
- Público ou privado das instituições fora das 35 universidades vem de `data/outras_instituicoes.csv` (classificação nossa).
