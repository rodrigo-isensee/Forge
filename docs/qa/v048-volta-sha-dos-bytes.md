---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-volta-sha-dos-bytes
commit: 177ccf1fe4fb3a7aaf75d4dad654da4b7249f75a
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-02
---
# QA: v048 volta conta o próprio pelo sha dos bytes conferidos (E14.1292, PR 1131)

- ci: 177ccf1fe4fb3a7aaf75d4dad654da4b7249f75a verde

Escopo: diff contra a develop (bin/forge-check, 2 specs de mutantes, teste, fragmento). Obrigação: o brief à mão conferido não sai da contagem das voltas pelo sha da releitura do arquivo (corrida entre leituras; segurança no #1127).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E14.1292: à mão conferido, selado no disco, conta como volta 3 | ProprioPelosBytesConferidos.test_a_mao_conferido_com_o_selado_no_disco_conta | troca entre as duas leituras | passou (H ok, B falha: prova) |
| controle: bytes conferidos = selados, o próprio sai | ProprioPelosBytesConferidos.test_selado_conferido_segue_fora_da_contagem | sem falso positivo | passou (controle, passa na base) |
| sha ausente (None) falha fechada | mutante M2 (conferido = None) | sem sha, conta | mutante morreu |

## Cenários e resultado real
- Vermelho (forge-testes --vermelho 268766eab20bcc40f606f98967895ffbf6daabd9 --modulos tests.test_volta_conta_pelo_historico): vermelho: base=268766eab20b head=177ccf1fe4fb; contagem: não prova (passa na base)=17; prova (asserção)=1 (o teste da corrida cai na base e passa no head).
- Mutantes (bin/forge-mutante tests/mutantes/v048-volta-sha-dos-bytes.json): M1 morreu (bin/forge-check:5166), M2 morreu (5402). v048-volta-selada.json: M1, M2, M4, M5, M6, M7 morreram. A cobertura (--base 268766eab20b) pôs a linha 5166 sob M1; a edição da spec selada é só o ajuste da chamada (M6).
- Bytes: o chamador (cmd_brief_conferir) decodifica estrito dos bytes lidos; texto.encode("utf-8") devolve os mesmos bytes (sem conversão de fim de linha), então o sha bate no caso legítimo.
- CI: todos os checks do head verdes (suíte 1 a 10/10, instalação, teto de pulados, catraca); bateria (espera parecer) e catraca (espera rótulo) também passaram.
