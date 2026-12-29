---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-teste-selo-isolado
commit: 88a1b94cedb24b7729acad56ac35d3b4028440d7
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v049, teste do selo com o Python isolado (E1.4263, PR 1900)

## Escopo lido
- `git diff cdbcebd4..88a1b94c`: `tests/test_selo_e_entrega.py` (+18 −2) e o fragmento `changelog.d/v049-teste-selo-isolado.md`. Nenhum arquivo de produção muda.

## Conferências
- **Módulos vizinhos com `-I`:** o `bin/forge-check` põe `bin/` ou `hooks/` no `sys.path` pelo caminho do próprio script, sem depender da pasta corrente nem do `PYTHONPATH`. Sonda com `python3 -I`: os 20 módulos pedidos por `modulo_do_bin`, o `forge_governanca`, o `agentes` e o `conformidade` carregam, todos da cópia revisada.
- **Teste novo:** `PythonDeQuemRoda` passa no head (1 teste). Com o `-I` tirado do `rodar` (`tests/test_selo_e_entrega.py:95`) numa cópia à parte, os dois casos falham com `json.py de quem roda`. A pasta corrente é restaurada antes de a temporária ser apagada.
- **Testes antigos:** nenhuma asserção, entrada ou caso muda; só a linha de comando dos dois apoios. O `-I` descarta as variáveis `PYTHON*`, a pasta corrente e o site do usuário; nenhum teste antigo do arquivo usa isso como entrada. As variáveis `FORGE_*`, `HOME` e `GIT_*` seguem chegando ao processo. Nenhum passou a provar menos.
- **`-I` do `lancar` sem teste próprio:** basta. Sonda à mão com o mesmo lançador e um `json.py` alheio na pasta corrente: sem `-I`, rc=1 com `json.py de quem roda`; com `-I`, rc=0. O efeito existe, e a falta dele só devolveria a instabilidade do teste, sem afrouxar controle. O corpo do PR declara a lacuna.
- **Corpo do PR:** bate com o diff, inclusive no que declara não verificado.

## CI
- `gh pr checks 1900` lido no 88a1b94c: as 10 partes da suíte, o teto de pulados, a instalação, as verificações longas, a mutação e a catraca verdes; pendente só `bateria (espera parecer)`.
- A catraca já estava verde nesse head na rodada das 17:09 UTC, antes de o rótulo entrar (17:50 UTC).
- Não verificado: a linha do teste novo no registro da suíte do CI (não aberto); ele foi rodado à mão.

afrouxamento real: não. Só mudam o apoio de teste e um teste a mais; nenhuma regra, guarda, hook ou asserção sai ou enfraquece.

## Parecer
Aprovado, sem achados.

- ci: 88a1b94cedb24b7729acad56ac35d3b4028440d7 verde
