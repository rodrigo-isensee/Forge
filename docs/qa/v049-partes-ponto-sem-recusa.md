---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-partes-ponto-sem-recusa
commit: 713db2e73da3c4d2c0699c16ecb961a51bd4f653
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-12
---
# QA: v049 (PR 1423, PARTES-PONTO-SEM-RECUSA, E1.1684)

- ci: 713db2e73da3c4d2c0699c16ecb961a51bd4f653 verde

`gh pr checks 1423` no head: suíte 1/10 a 10/10, instalação, pareceres, passos, verificações longas, teto de pulados e árvore já provada, todos `pass`; só `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes (esperam o parecer e o rótulo). Depois de `713db2e7` não há commit no PR (head confere por `gh pr view`).

O diff (`13b03f58..713db2e7`) tem uma condição Python nova: `if posixpath.basename(nfc) == "."` em `chave_do_item` (`bin/forge_tamanho.py`), que recusa o item com ponto no fim (`.`, `bin/.`, `./.`, `bin/./.`, `arquivo/.`) como pasta, em falha fechada. Os demais arquivos são o changelog, a spec de mutantes e os testes.

## Achados

## Critério → teste → resultado
O pedido não traz `CA-n`; a obrigação é o cartão H10-ENTREGA-GRANDE-EM-PARTES / PARTES-PONTO-SEM-RECUSA: o item com ponto no fim não passa por arquivo depois do `normpath`.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| `.` e `./.` recusados (raiz inteira) | `PartesPontoSemRecusa.test_A1`, `test_A3` | raiz; ponto repetido | passou; na base cai (asserção) |
| `bin/.` e `bin/./.` recusados (pasta inteira) | `test_A2`, `test_A4` | pasta com ponto no fim | passou; na base cai (asserção) |
| `arquivo/.` recusado | `test_A5` | arquivo seguido de `/.` | passou; na base cai (asserção) |
| Arquivo de verdade escrito de outro jeito segue aceito e compara igual; `bin/x.` e `bin/.oculto` não são recusados | `test_arquivo_de_verdade_escrito_de_outro_jeito_segue_aceito_com_a_mesma_chave` | ponto que não é o componente inteiro; sem falso positivo | passou; passa na base (guarda de regressão, não é teste de correção) |

## Cenários e resultado real
Vermelho antes do verde (`bin/forge-testes --vermelho 13b03f58 --modulos test_forge_tamanho`): os 5 testes A1 a A5 saem `H=ok · B=falha · prova (asserção)`; o sexto passa na base, como esperado; `contagem: não prova (passa na base)=68; prova (asserção)=5` (os 68 são herdados do módulo). O módulo inteiro no head: `Ran 73 tests ... OK`.

Mutantes: `bin/forge-mutante tests/mutantes/v049-partes-ponto-sem-recusa.json` recusou a rodada pela carga (`o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado`). Feitos à mão, um por vez, na cópia, revertendo com `git checkout` entre eles, rodando `python3 -m unittest tests.test_forge_tamanho.PartesPontoSemRecusa`:

| Mutante na única guarda | Saída |
|---|---|
| `if False:` (o T1 da spec) | `Ran 6 tests`, `FAILED (failures=5)` |
| `basename == ".."` | `FAILED (failures=5)` |
| `nfc == "."` (só a raiz) | `FAILED (failures=4)` |
| `nfc.endswith("/.")` (perde só a raiz `.`) | `FAILED (failures=1)` |

Todos mortos; a spec declara 1 mutante para 1 linha de guarda mudada, sem guarda sem mutante. A árvore ficou limpa depois (`git status --short` vazio).
