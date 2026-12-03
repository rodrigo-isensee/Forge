---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-volta-sha-dos-bytes
commit: 177ccf1fe4fb3a7aaf75d4dad654da4b7249f75a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-02
---
# Review de segurança: v048 (contagem de voltas pelo sha dos bytes conferidos; E14.1312, 1ª rodada do PR 1131)

Escopo: só o diff contra a develop (268766ea..177ccf1f): `bin/forge-check` (`voltas_da_branch` e `conferir_volta`), `tests/test_volta_conta_pelo_historico.py`, `tests/mutantes/v048-volta-sha-dos-bytes.json`, o M6 de `tests/mutantes/v048-volta-selada.json` e o fragmento do changelog.

ci: `gh pr checks 1131` no head 177ccf1f, todos os jobs obrigatórios `pass` (bateria, catraca, instalação, suíte 1/10 a 10/10, teto de pulados, árvore já provada); os `skipping` são os de push na develop.

## Gatilhos
Gatilhos: controle de processo protegido (`bin/forge-check`, contagem de voltas do `R-QA`).

## Detalhe dos achados
- **Furo da corrida (apontado no #1127) fechado.** O próprio só sai da contagem com o sha256 dos bytes conferidos nos selos do nome (`bin/forge-check:5165-5167`), e esse sha é calculado em `conferir_volta` sobre o texto que a conferência leu (5402-5403), não sobre a releitura do disco. A troca entre as duas leituras (à mão conferido, selado no disco) deixa o próprio na contagem: a volta 3 do item aparece e a conferência reprova. Teste: `ProprioPelosBytesConferidos.test_a_mao_conferido_com_o_selado_no_disco_conta`; controle: `test_selado_conferido_segue_fora_da_contagem`. Mutantes M1 (5166) e M2 (5402) mortos.
- **Os bytes conferidos são os bytes lidos.** Os três chamadores de `avaliar_brief` decodificam estrito (`conteudo.decode("utf-8")`, `bin/forge-check:10197`, `10349`, `11157`), e a recodificação UTF-8 de um texto decodificado estrito devolve os mesmos bytes; o sha de 5402 é o do buffer conferido. Um chamador futuro que decodifique com substituição só faria o sha não bater: o próprio fica na contagem (falha fechada, sobe a contagem, não a baixa).
- **Sem caminho novo de baixa.** Para o próprio sair, o sha do texto conferido precisa estar nos selos do mesmo nome: o brief à mão não tem selo; conferir uma versão selada anterior do mesmo nome é conferir um brief selado (o nome conta como uma volta só, como na base). O `proprio` apontado para um selado com texto conferido diferente deixa o selado na contagem e, se ele aponta para o anterior, como sucessor: sobe, não baixa. A guarda do atalho simbólico (5165, segurança A1) segue antes.

## Riscos aceitos e ferramentas
Sem riscos aceitos. Lidos: o diff, os chamadores e a rodada anterior (`docs/security/v048-volta-conta-pelo-historico.md`). Rodados: `tests.test_volta_conta_pelo_historico` e `tests.test_brief_volta_selada` (29 verdes) e `bin/forge-mutante` em `v048-volta-sha-dos-bytes.json` (M1 e M2 mortos). Sem laço de troca real (a simulação determinística do teste cobre o caminho). Varredor de segredos e SAST ausentes do PATH (lacuna registrada); o diff não traz segredo nem dependência nova.
