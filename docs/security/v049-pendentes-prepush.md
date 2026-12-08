---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-pendentes-prepush
commit: 2f53d794be93a58a064f57d3cd5a9f901c3b4f26
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-08
---
# Review de segurança: v049 (PR 1337, fatia 4 dos mutantes pendentes do pre-push)

Etapa E1.1048, rodada 1, head `2f53d794` (item E1.1041, cartão MUTANTE-SPEC-ANTIGA-ANCORA-FORA-DA-FONTE). Classe T.

- ci: 2f53d794be93a58a064f57d3cd5a9f901c3b4f26 verde via 3e3d8f007631649ad438ab15f8d59cc6e21ac5a1

De `2f53d794` a `3e3d8f00` só mudam `docs/qa/` e `docs/reviews/`; `gh pr checks 1337` saiu rc=0 (runs CI 48155356853, Catraca e Obsoletas em `success`).

## Gatilhos
Gatilhos: controle do Forge (specs de mutante das guardas do pre-push do Forge e do modelo de projeto; hooks sem mudança).

## O que foi revisado
Diff `b0916f1d..2f53d794`: as três specs de `tests/mutantes/` (lote-m8-hook, z075-prepush-relogio, prepush-projeto-trava-2), `tests/fixtures/mutantes-pendentes.txt` (5 linhas a menos) e `changelog.d/v049-pendentes-prepush.md`. Os hooks do dono são só âncora: `git diff --quiet b0916f1d 2f53d794 -- .githooks templates/projeto/.githooks` sem diferença.

## Conferência das guardas
- Âncora única: cada `de` novo ocorre uma vez na fonte e o `para` nenhuma (script local de contagem): `.githooks/pre-push:272` (a base é a ref remota, não a branch local de mesmo nome), `.githooks/pre-push:632` duas vezes (`.duracoes` que é link não é seguido; `.duracoes` de outro dono não é tocado), `templates/projeto/.githooks/pre-push:280` duas vezes (espera zero, texto ou aritmética recusada só por case).
- Cada `para` enfraquece só a guarda declarada, com o contexto que fixa o bloco (`base_dev=`, `local arq=`, `case "$espera" in`), sem acertar o limite gêmeo da linha 282 nem outra trava.
- Mutantes no head (`bin/forge-mutante --processos 1 --ids`, um por spec): a guarda da base em `.githooks/pre-push:272` morreu; a do link em `.githooks/pre-push:632` morreu; as duas da espera em `templates/projeto/.githooks/pre-push:280` morreram; a do dono em `.githooks/pre-push:632` saiu sem veredito (o teste declarado pula: `os.chown` para outro uid falha neste ambiente e o teste pede root, que o runner do CI não tem).
- `tests.test_forge_mutante.ConferirTodas` e o teste do dono do `.duracoes`, um processo: Ran 11, OK (skipped=1). A lista de pendentes não esconde mais spec que já confere.

## Detalhe dos achados
Sem achado no delta. Fora do delta, para cartão (dono `qa-engineer`): a guarda do dono do `.duracoes` (`.githooks/pre-push:632`, teste `test_duracoes_de_outro_dono_nao_e_tocado` em `tests/test_pre_push_trava.py:797`) não tem teste que rode em lugar nenhum hoje (pula sem root no CI e falha o chown aqui), então o mutante dela não ganha veredito. Caminho de ataque fraco: a troca é por `mv` no diretório da trava, que já exige escrita nele; severidade baixa. Correção mínima: provar a guarda sem trocar o dono (por exemplo, um `-O` substituível no teste ou um arquivo de outro dono já existente no sistema, só lido), esforço P. Anterior ao diff; não bloqueia este PR.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: `git diff`, `bin/forge-mutante`, testes da biblioteca padrão; a suíte inteira só no CI. Varredura de segredos não se aplica ao delta (specs de mutante, fixture e changelog, sem credencial).
