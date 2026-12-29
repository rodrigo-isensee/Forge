---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-semaforo-testes
commit: a5e9ba77bcf91ac51f2a6747b7a505423258b972
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, testes do semáforo (E900.880, PR 1977)

- ci: a5e9ba77bcf91ac51f2a6747b7a505423258b972 verde

afrouxamento real: não · só mudam dois testes e o fragmento do changelog; nenhum controle em `bin/`, `hooks/` ou configuração muda, e nenhuma asserção sai ou fica mais fraca.

## Gatilhos
Gatilhos: nenhum

## Achados

## Sondas

## Detalhe dos achados
Sem achado. O que foi conferido no diff contra a `develop`:

- **Vez única** (`tests/test_esperar_a_vez_unica.py:93`): a busca por texto em três arquivos virou a leitura da árvore sintática de todo arquivo da stack em `bin/` e `hooks/`. O valor esperado trocado (`:98`) é mais estrito: segue uma só definição, no módulo, e agora também sem apelido nem atribuição. O piso de arquivos lidos (`:97`) e os três nomes obrigatórios (`:96`) impedem que a varredura vazia passe. Arquivo que não se analisa e contém o nome derruba o teste, não o deixa passar.
- **Prova da varredura** (`:100` e `:114`): onze formas plantadas em `bin/` e em `hooks/`, e três usos legítimos que não são acusados.
- **Rodada** (`tests/test_semaforo_rodada.py:92`): a ferramenta e o projeto ficam em pastas separadas. O valor esperado trocado no teste do mutante (`:107`) passou de "há evento" para "há evento só na pasta do projeto, com o argumento e a pasta de trabalho certos". Os testes de "sem evento" (`:112`, `:134`, `:140`) agora olham as duas pastas.
- **Escrita e processos:** o que o diff acrescenta grava só sob a pasta temporária de cada teste, com a pasta da máquina e a do usuário apontadas para ela. O semáforo lento é encerrado pelo teto (`:120`). Numa rodada com pasta temporária exclusiva, ao fim não restou nela arquivo nem processo, e a cópia revisada não ganhou arquivo.

Limite declarado pelo autor no PR, sem perda em relação ao teste anterior: a varredura não vê apelido criado de forma dinâmica nem dentro de programa em texto.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodados aqui só os dois módulos do diff: 20 testes, todos verdes. A suíte e a mutação são as do CI. Nenhuma varredura extra: o diff não traz dependência, segredo nem configuração.
