---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-rotulo-lista-da-main
commit: bad5e9df7048c42278b947ecaf5f7fb967b84d15
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-02
---
# Review de segurança: v048 (E14.1289, PR 1123, revalidação da volta 1)

- ci: bad5e9df7048c42278b947ecaf5f7fb967b84d15 verde

`gh pr checks 1123` no head bad5e9df (runs 46825234151 e 46825234309, headSha bad5e9df, completed success): suíte 3.12 partes 1 a 10, passos, verificações longas, python 3.14, instalação, teto de pulados, árvore já provada, pareceres, `catraca (conferência)`, `catraca (espera rótulo)` e `bateria (espera parecer)` em pass; nenhum status de espera pendente no sha revisado, por isso a linha sem `via`.

Delta lido: `forge-check parecer delta docs/security/v048-rotulo-lista-da-main.md` (fbb3cb8f..bad5e9df, sem o que veio da develop); no domínio, `bin/forge-fechar` (`item_da_lista`), `tests/catraca.py` (`FonteGithub.rotulados`, `eh_issue`, `COMENTARIO_DO_CORPO`, `da_versao`, `rotulado_no_merge`, `faltas_da_lista_da_main`), `tests/test_catraca.py` e `tests/test_fechar_corte.py`.

Gatilhos: controle do Forge (catraca do PR da main, ADR 0018 Emenda ROTULO-PELO-TIME R3), regra de conformidade R-CONTRIB, guarda de CI.

## Achados

## Sondas

## Detalhe dos achados
**Achados da rodada anterior (parecer 84536e4d), com o estado:**

| Achado | Caminho | Fechado | Teste |
|---|---|---|---|
| A1 (bloqueante) | linha da lista dentro de `<!-- -->` ou depois de `<!--` sem fecho contava | sim: `tests/catraca.py:1919` tira os comentários (fechados e o sem fecho até o fim) antes do `findall` em `:1961`; tirar a mais só vira falta | `test_linha_dentro_de_comentario_nao_conta`; S1 de novo: rc 1 (antes 0); sem fecho e `<!-->` curto: rc 1 |
| A2 (bloqueante) | PR rotulado com assunto sem `#n` nunca era consultado | sim: candidatos = `#n` dos assuntos ∪ `FonteGithub.rotulados` (`:1750-1753`: `state=closed`, rótulo, `since` do commit mais antigo de base..head, só itens com `pull_request`); `None` (API falha ou passa de `TETO_PAGINAS`) vira falta (`:1956-1957`); `da_versao` segue cruzando `merge_commit_sha` com o intervalo | `test_rotulado_sem_numero_no_assunto_entra_pela_api`, `test_fonte_github_rotulados_e_issue`; S2 de novo: rc 1 (antes 0) |
| A3 (recomendado) | rótulo lido no estado atual | sim: `rotulado_no_merge` (`:1928`) vale o último `labeled`/`unlabeled` até `merged_at` ou o rótulo atual (só aperta); sem eventos, falta "incompleta" | `test_vale_o_rotulo_presente_no_merge`; sonda local: tirado depois do merge, com `#n`: rc 1 |
| A4 (recomendado) | `<!--` no motivo do título escondia as linhas seguintes | sim: `bin/forge-fechar:1812` manda o motivo com `<`, `>` ou crase para a linha de preenchimento à mão; do lado da catraca, A1 já barra | `test_fechar_corte` (953 a 955, sem `<!--` no corpo), `test_titulo_com_comentario_aberto_esconde_e_barra`; S3 de novo: `item_da_lista 77` sai na linha à mão e a catraca dá rc 1 (antes 0) |

**Sem regressão:** o PR sem rótulo fica fora (rc 0); a lista sem o rotulado continua barrando (rc 1); `#010` não cobre `#10` (rc 1); intervalo vazio não tem nada a conferir, como na base. `eh_issue` só tira da lista o número que a API de issues devolve sem `pull_request` (uma issue nunca é PR), e a falha dela (`None`) cai na falta "incompleta". O `since` não perde o PR da versão: o merge commit está em base..head, então o mínimo dos `%ct` não passa do instante do merge, e o PR é atualizado no merge ou depois; só um intervalo todo com data de commit forjada no futuro escaparia, o que exige envio direto à develop (bloqueado, `R-FLUXO`). Mais candidatos (rotulados fechados desde então, de qualquer base) só podem estourar `LIMITE_DA_LEVA` ou o teto de páginas, ambos falha fechada: custo operacional, não de segurança. `&lt;!--` no título passa, mas renderiza como texto, sem abrir comentário. Classes `ListaDaMain` e `Corte` rodadas localmente: 46 testes, OK.

**Lacuna registrada pelo autor (rótulo tirado depois do merge num PR cujo assunto não tem `#n`): cartão, não achado.** Sonda local: #14 com assunto "Merge branch y into develop", `labeled` 10:00, merge 10:30, `unlabeled` 11:00, corpo só com #10: rc 0. O caminho pede dois atos deliberados do time (editar o assunto do merge e tirar o rótulo depois dele, este passando por `exigir_dono` em `hooks/conformidade.py`) e já era livre na base, que não consultava PR nenhum sem `#n`; pela ordem do dono, cartão. Correção (dono: autor da catraca; esforço P a M): somar aos candidatos os números com evento `unlabeled` de `afrouxa-regra` desde o mesmo `since` (`/repos/{repo}/issues/events`, paginado com `TETO_PAGINAS`, falha fechada), mantendo `da_versao` e `rotulado_no_merge` como filtro; ou, para cada merge commit de base..head sem `#n`, `/repos/{repo}/commits/{sha}/pulls`.

**Variante de ocultação por outro HTML: cartão.** Sonda local: a linha do #12 entre `<style>` e `</style>` dá rc 0; se a renderização do GitHub some com o conteúdo de `<style>`/`<script>` (não verificável aqui, sem renderizar), a linha conta e não aparece. Já era livre na base (o corpo cru era lido inteiro); pela ordem do dono, cartão: dimensão nova "mecanismo de ocultação" na matriz da lista da main. Correção mínima: tirar também os blocos `<script>`, `<style>`, `<textarea>` e `<template>` (com o conteúdo) junto dos comentários em `tests/catraca.py:1919`. Dono: autor da catraca; esforço P.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Sondas rodadas localmente sobre `ListaDaMain` do próprio PR e sobre `item_da_lista` extraída de `bin/forge-fechar` (scripts no scratchpad, fora do repositório). Varredores de segredo, SAST e de workflow ausentes do PATH desta estação: lacuna registrada, sem efeito no delta (sem segredo nem workflow tocados).
