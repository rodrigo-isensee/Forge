---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-changelog-versao-valida
commit: b5f7c29c362befc7281681df2c340e5555c0d7bb
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-28
---
# Review de segurança: v048 (#975, CHANGELOG-RELEASE-VERSAO-VALIDA), volta 1

E14.43, revalidação por delta no head b5f7c29c (a 1ª rodada, no 410c1875, fica no git). Delta lido por `forge-check parecer delta`: no domínio, `bin/forge-changelog` (linhas 181, 200, 202 e 272); fora dele, lidos também `tests/test_changelog.py` (3 testes novos e o comentário do caso aceito), `tests/mutantes/v048-changelog-versao-valida.json` (três mutantes novos, um por porta) e `tests/mutantes/v047-changelog-anexar.json` (a guarda do formato do `--anexar` realinhada ao texto novo da linha 272).

## Gatilhos
Gatilhos: código de controle da release (bin/forge-changelog grava o manifesto e o CHANGELOG.md que o CI confere).

## Achados

## Sondas

## Detalhe dos achados
**A1 da 1ª rodada: corrigido.** As quatro portas usam `[0-9]` no lugar de `\d`: `bin/forge-changelog:181` (versão atual do manifesto), `:200` (formato da versão da release), `:202` (zero à esquerda) e `:272` (formato do `--anexar`). No arquivo, o único `\d` que sobra é o da data, `bin/forge-changelog:208`, fora deste delta e já registrado no cartão CHANGELOG-DATA-ASCII. Com `re.fullmatch`, a quebra de linha no fim também continua recusada.

Sondas da 1ª rodada refeitas no head, numa cópia descartável (manifesto 0.3.0, um fragmento, `git status` conferido depois de cada uma). S1 `release 0.4.٠٩ 2026-02-02` dá rc 1, "Versão no formato X.Y.Z.", árvore limpa e manifesto 0.3.0. S2 `release １.０.０ 2026-02-02` dá o mesmo resultado. Sonda extra, `release --anexar ٠.٢.٠`: também dá o mesmo resultado, sem gravar nada.

Testes: `Release.test_versao_com_digito_nao_ascii_e_recusada_sem_mexer` (S1 e S2 em subTest), `Release.test_versao_atual_com_digito_nao_ascii_recusa_a_release_sem_mexer` (manifesto `٠.٣.٠`) e `ReleaseAnexar.test_versao_com_digito_nao_ascii_e_recusada_no_formato`. `tests.test_changelog` no head: 100 testes, OK. O `forge-mutante` no head mata as sete trocas de `tests/mutantes/v048-changelog-versao-valida.json`, inclusive as três que voltam o `\d` em `:181`, `:200` e `:272`. Ele mata também a guarda do formato do `--anexar` em `tests/mutantes/v047-changelog-anexar.json` (`:272`), o que prova que o realinhamento não deixou o mutante antigo sem efeito.

A2 do QA (comentário no teste do caso aceito): é só documentação do teste, sem efeito em segurança.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. CI do head b5f7c29c (run 46179211088): verde, menos a bateria (pareceres) e o agregado bateria, que esperam os pareceres. Ferramentas ausentes no PATH, registradas como lacuna e não instaladas: varredor de segredo e SAST. O delta não toca workflow, dependência nem segredo.

- ci: b5f7c29c362befc7281681df2c340e5555c0d7bb verde
