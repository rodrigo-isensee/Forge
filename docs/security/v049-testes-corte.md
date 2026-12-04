---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-testes-corte
commit: d1b185949bd4c72024ab0063c1c4e5cea011447c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049 (E1.189, PR 1180)

Escopo: `bin/forge-testes` (corte do `--afetados`, rc 0/1/3, leitura da marca `NAO_LIBERAVEL`), o consumo do rc pelo portão `.githooks/pre-push` e os testes novos, no head d1b18594 (base develop 829e6f41). CI do head todo verde, instalação de ponta a ponta inclusa.

## Gatilhos
Gatilhos: controle do Forge (portão do pre-push, classificação do desfecho da catraca), R-CONFORMIDADE (rótulo do dono), R-CUSTO.

## Achados

## Sondas

## Detalhe dos achados
Sem achado. O que foi conferido, com evidência:

- **rc 3 não abre o envio.** `bin/forge-testes:1574` devolve 3 quando os testes passam e a catraca só pede o rótulo; o portão trata qualquer rc diferente de 0 como reprovação (`.githooks/pre-push:669` e o `exit 1` logo depois de `rc -ne 0`), e a prova da árvore só é anotada com rc 0. A separação muda a mensagem, não o portão: o rótulo continua sendo aplicado só pelo dono, no PR, e a catraca do CI decide.
- **Teste vermelho vence a catraca.** `desfecho` (`bin/forge-testes:774`) devolve 1 sempre que o rc dos testes não é 0, antes de olhar a catraca (teste `test_teste_vermelho_sai_1_mesmo_com_a_catraca_so_pedindo_o_rotulo`).
- **R-CUSTO e a marca não viram espera.** `so_falta_rotulo` (`bin/forge-testes:767`) recusa a espera se alguma violação começa por `R-CUSTO:` ou traz a marca, o mesmo critério da catraca (`tests/catraca.py:2600`). Sondado à mão: violação liberável sozinha → 3; `R-CUSTO` → 1; com a marca → 1; mistura liberável + `R-CUSTO` → 1; traceback sem linha `R-` → 1; marca ilegível (None) → 1; catraca rc 2 → 2.
- **Leitura da marca por ast, falha fechada.** `marca_nao_liberavel` (`bin/forge-testes:751`) não importa a catraca, captura `SyntaxError`, `RecursionError`, `MemoryError` e devolve None para valor vazio ou não texto; None leva a rc 1 (teste `test_catraca_sem_a_marca_legivel_segue_vermelha`). Quem edita a constante na própria branch só muda o rc local entre 1 e 3, e os dois barram o envio.
- **Catraca indisponível segue vermelha:** sem `catraca_rodavel`, o processo sintético tem rc 1 e saída vazia → rc 1.
- **O corte não esconde o teste do diff.** `corte_local` (`bin/forge-testes:736`) mantém sempre o núcleo (módulo de teste no diff e `test_<nome>`) e o teste de custo, mesmo acima do limite; só a regra do MAPA é limitada, e os módulos cortados são nomeados no stderr (`bin/forge-testes:1532`). A redução local é declarada e a suíte inteira é o portão do CI do PR. Antes deste PR o corte anunciado não acontecia (rodava a regra inteira); o local roda menos do que antes, mas é opt-in (`FORGE_PREPUSH_SUITE=afetados`) e não grava prova que dispense o CI.
- **Injeção na saída da catraca:** uma linha forjada `R-X: ` na saída só acrescenta violação; com uma violação real com a marca ou de custo, segue 1, e em nenhum caso o rc local vira 0.

Mutante da spec não rodado nesta passada (trabalho leve pela ordem do dono; a força dos testes fica com o QA).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, a classe `CorteEDesfecho` (7 testes, OK) e a sonda manual de `desfecho` acima; `gh pr checks 1180` verde no head. Nenhum segredo, dependência ou workflow tocado: varredura de segredos e de dependências não se aplicam.
