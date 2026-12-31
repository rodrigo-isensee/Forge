---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-entrega-endereco-da-copia
commit: 4d0c371d517646cf3965ca1afdaa9e129348ac5f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, endereço da cópia na entrega (E900.1393, PR 2039, volta 1)

Gatilhos: controle do Forge (conferência da entrega), execução de git com config de terceiros.

Resumo: os quatro achados estão fechados. Nas formas de config testadas, a conferência recusa sempre que a gravação leria outro repositório.

- ci: 4d0c371d517646cf3965ca1afdaa9e129348ac5f verde

afrouxamento real: não. A volta só acrescenta uma recusa. A leitura nova aceita cópia de qualquer dono, mas só para ler o endereço; as leituras anteriores seguem exigindo a permissão do usuário, e a cópia sem ela continua recusada. Nenhuma asserção saiu dos testes.

## Achados

## Sondas

## Detalhe dos achados
Delta lido: `599948edf7223efef14e55a6a21cd4a3354d47e8..4d0c371d517646cf3965ca1afdaa9e129348ac5f`. Do PR, no domínio, só `bin/forge_pareceres.py`; o que mudou em `bin/forge-check` veio da develop. Os dois merges são iguais à junção automática, sem edição à mão.

**A1 fechado** (`bin/forge_pareceres.py:521` a `529` e `569`). O endereço é lido também com a config que vem do ambiente, e tem de ser o do projeto. Comparei o veredito com o endereço que o git da gravação resolve, em 23 casos num repositório de teste: nenhum caso passou com a gravação apontada para outro lugar. S1 e S2 da rodada anterior recusam nas duas formas de injetar config, e também por inclusão, direta ou condicional. Testes: `test_ambiente_que_leva_o_origin_a_outro_repositorio_nao_grava` e `test_ambiente_que_leva_ao_mesmo_repositorio_segue_passando`.

**A2 fechado** (`tests/test_selo_e_entrega.py:715`): o brief é selado antes da troca do `origin`; os três desfechos do teste seguem iguais.

**A3 fechado** (`tests/test_selo_e_entrega.py:668`): o repositório nu recebe `remoto_sem_manutencao`.

**A4 fechado** (`tests/test_selo_e_entrega.py:24`): o módulo declara em `COBRE` os manifestos que lê. As partes da suíte e a mutação que caíam por A2, A3 e A4 estão verdes no head.

**Leitura com `safe.directory` amplo** (`bin/forge_pareceres.py:526`): vale só para esse processo e não passa a outra leitura. Numa cópia tratada como de outro dono, a conferência recusa sem a permissão do usuário e passa com ela. Com nove chaves de programa na config da cópia, a leitura não rodou nenhum.

**`config_do_ambiente`** (`bin/forge_pareceres.py:419`): é a mesma expressão que a leitura do proxy já usava, agora num lugar só; o comportamento dela não muda.

**Cópias legítimas:** seguem passando a cópia sem config no ambiente, a sessão que troca ssh por https do mesmo repositório e a `GIT_DIR` herdada. Limite funcional, sem risco de segurança: num projeto com endereço de subgrupo, essa troca pelo ambiente é recusada, porque a comparação fora de host, dono e repositório é por texto. É a mesma família do A4 do parecer de QA; a falha é fechada, e a mensagem diz o que tirar.

**Testes rodados aqui:** os cinco casos mudados ou ligados ao delta em `tests/test_selo_e_entrega.py`, verdes. A suíte e a mutação são as do CI.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do código e sondas em repositórios de teste, sem rede, com o git 2.53. Versões mais antigas do git não foram exercitadas.
