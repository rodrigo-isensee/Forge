---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-g2-testes-catraca
commit: 36d92248d880faf63d85443a891d2d7aa6ec1be5
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-17
---
# Review de segurança: v049 (E1.2628, PR 1569, testes da catraca por fixture)

Escopo: diff `f38d1d3f..36d92248` (5 arquivos, só testes, fixtures e fragmento de changelog); nenhum controle de produção (`.github/workflows/catraca.yml`, `bin/forge-check`) muda.

## Gatilhos
Gatilhos: controle do Forge (testes de `tests/test_catraca.py`, que guardam a catraca)

## Achados

## Sondas

## Detalhe dos achados
Sem achado. Leitura:
- `tests/test_catraca.py:4767` (`filtro_das_rodadas`) tira o `--jq` do próprio `catraca.yml:91` e recusa variável do shell não trocada; `HEAD_REF`/`HEAD_REPO` entram por env do jq, como no workflow (nome de ramo não confiável não é interpolado). Cada conjunção do `select` tem rodada que difere só nela (`tests/fixtures/catraca-filtros/runs-do-head.json`).
- `tests/test_catraca.py:4791` lê o `--jq` de `catraca.yml:69`; os casos cobrem outro app, ordem fora da lista e verde velho com vermelho novo.
- `tests/test_catraca.py:4800` registra o comportamento atual do FORA_DA_ENTREGA (filtro por nome, R1076-FILTRO-POR-NOME, já conhecido e fora deste PR) e prova que o merge (`checks_ruins`) segue barrando o de mesmo nome em outro workflow: não abre caminho novo.
- `tests/test_catraca.py:2852` e `:4825`: teto malformado barra e o pr-texto só roda com base develop, sem `||`.
- Subprocesso com lista de argumentos, `timeout=30` e env mínimo; fixtures sem segredo nem forma de chave.

Sondas de mutação (não provam bloqueante, só que os testes mordem), numa cópia no scratchpad: tirar `.event == "pull_request"` do filtro das rodadas faz `test_rodada_mais_nova_conta_so_a_do_mesmo_pr_e_head` falhar; tirar o `select(.app.slug == "github-actions")` do check catraca faz `test_ultimo_check_catraca_do_head` falhar (2 subtestes). Os 5 testes novos passam localmente; a suíte inteira, verde no CI do head (run 50045610322).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática, o interpretador de testes local e jq; varredura de segredo não rodada (diff sem credencial, fixtures sintéticas).
