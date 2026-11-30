---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-vigia-dono-palavra
commit: d6905e91d357a88b3b401dafbcdccd48d8d95a1c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (PR #1042, VIGIA-DEPENDE-DONO-PALAVRA, 1ª rodada)

E14.660. Revisor, não autor. Delta lido: `89c8f592..d6905e91` (um commit): `hooks/vigia.py` (`depende_do_dono` e a nova `_MARCA_DE_DEPENDENCIA`), `tests/test_vigia.py` (`DependeDoDonoPalavra`), `tests/mutantes/v048-vigia-dono-palavra.json` (M1, M2), o `de` do M4 em `tests/mutantes/v0480-vigia-time-parado.json` e o fragmento do changelog.

- ci: d6905e91d357a88b3b401dafbcdccd48d8d95a1c verde

Gatilhos: hook protegido (hooks/vigia.py), controle que analisa entrada livre (a Obs. do cartão cala parte do aviso de time parado).

## Resumo
Fecha a parte do A2 do parecer do PR #1024 que ficou como cartão (substring em `depende_do_dono`). A Obs. passa pela mesma `_varredura` já aprovada na volta 2 do #1024 (hooks/vigia.py:710-719): palavra inteira e marca negada engolida; só o grupo 2 (marca não negada) prende o cartão (hooks/vigia.py:638).

Não abre outro jeito de dispensar um PR: `prs_dispensados` continua em `_MARCA_ATIVA` e `_MARCA_ENCERRADA`, intactas; `_MARCA_DE_DEPENDENCIA` só é lida em `depende_do_dono`, cujo único chamador é `cartoes_livres` (hooks/vigia.py:629, 792). E o conjunto de Obs. que calam um cartão só encolhe: todo casamento novo (marca inteira não negada) contém a substring que o casamento antigo exigia, então o novo `True` implica o antigo. Sonda diferencial com 200.000 entradas geradas (marcas, negações, hífen, maiúsculas, `#n`, NBSP, tab, acentos): 0 casos novo `True` sem o antigo. O erro restante é na direção segura (mais aviso, não menos).

Custo: a mesma expressão linear; Obs. adversa de 4 MB (`não ` + `a-`×2.000.000 + `espera`) mede 0,53 s, abaixo do timeout do Stop.

Testes: `tests.test_vigia` e `tests.test_vigia_parado` rodados à mão (45 testes, OK); mutantes M1 e M2 (v048-vigia-dono-palavra) e M4 (v0480-vigia-time-parado) morreram em `hooks/vigia.py:638` no Revisar-sha. Suíte inteira pelo CI do Revisar-sha (run 46332822656, todos os jobs verdes, instalação de ponta a ponta inclusa).

## Achados

## Sondas

## Detalhe dos achados
Sem achado. Nota sem caminho de ataque (não é achado): com o casamento por palavra, flexões como "esperando o dono" deixam de prender o cartão e o vigia passa a avisar sobre ele; é ruído no aviso, não dispensa, e a lista `MARCAS_DE_DEPENDENCIA` é decisão de produto.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática, sonda diferencial local na biblioteca padrão, `bin/forge-mutante`, `gh run view` para o CI. Sem varredura de segredos nem de dependências: o delta não toca configuração, dependência nem workflow.
