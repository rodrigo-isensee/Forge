---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-conformidade-i227
commit: 7e4c0b4d066a2885120e48b4a5975a839e2f4b36
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-01
---
# Review: v052 E900.1681, `anotar` e `entrega` de outro pedido (PR 2085)

## Rodada anterior: reprovado no head `d321aca023461c1d8d042ac9ab4fe5c15a9e993a`
Reprovado, com um bloqueante. O caso legítimo do I-227 fica livre, como o dono decidiu, mas uma família de linhas em que o destino não está provado também passou a ser aceita. O conserto é de uma condição.

O CI daquele head estava verde. Ficavam à espera só os checks do parecer e do rótulo.

Afrouxamento naquela rodada: sim. Parte é a decidida pelo dono (2026-12-30 15:24, item 8, I-227). Outra parte vai além dela: é o achado A1. Nenhum teste saiu nem deixou de rodar.

### Achados daquela rodada
- A1 (bloqueante) hooks/conformidade.py:1881 · a prova do destino aceita uma forma que o corpo do PR diz recusar: a develop recusa a linha e o head a aceita, e o pedido de linha protegida muda no disco. Reproduzido em pasta descartável; entrada, causa e conserto no relatório da etapa

### Sondas daquela rodada
- S1 · linha fora da forma provada, com o destino real no pedido de exemplo protegido (literal no relatório da etapa) · espera: código 2, como na develop · obtido: código 0, e o arquivo mudou ao executar a linha
- S2 · a mesma forma, com outro subcomando que grava no pedido (literal no relatório da etapa) · espera: código 2, como na develop · obtido: código 0, e o arquivo mudou ao executar a linha

### O que foi conferido naquela rodada
**Comparação da base com o head:** 26 linhas, com a mesma entrada, no hook da base `404b935623a3fad5ce39f5243adba62f98c0c325` e no do head. Seguem recusados nos dois, entre outros, o próprio pedido de exemplo, o caminho no lugar do id, o id em maiúscula, a linha em segundo plano e a com comentário. As linhas do I-227 passam de recusadas a livres. Seis linhas da família do A1 também passam.

**Conserto:** com uma condição a mais, numa cópia descartável do hook, a família do A1 volta a ser recusada e os 16 testes do PR continuam verdes. A volta precisa da condição, do teste do ramo de recusa e do mutante declarado. A docstring de `outro_pedido_citado` e a lista da prova no corpo do PR também precisam ser acertadas.

**Raízes:** as pastas em que o hook procura o pedido são as mesmas em que o `forge-check` o procura sem `--raiz` (a pasta, a cópia principal e a de controle).

**Outro pedido que também tem linha protegida:** concordo com deixá-lo livre. Já é assim na develop quando não existe um `pedido.md`, e o teste do PR prova os dois estados.

**Cobertura de mutantes com a base do PR:** `bin/forge-mutante --cobertura --base 404b935623a3fad5ce39f5243adba62f98c0c325` mostra as 12 guardas mudadas com mutante declarado, e `--conferir` com a mesma base não aponta trecho fora do lugar. A mutação das duas listas está verde no CI do head. Falta o mutante da condição que o A1 pede.

**Testes do diff:** `tests.test_conformidade_i227`, 16 testes, OK. A suíte inteira é a do CI.

**Título, corpo e tamanho:** o título declara `[afrouxa-regra: R-CONFORMIDADE]`, e o corpo cita a decisão de 30/12 15:24, item 8, e traz critério de reversão. O hook tem 53 linhas a mais e 6 a menos, num comportamento só.

## Revalidação no head `7e4c0b4d066a2885120e48b4a5975a839e2f4b36`
Delta lido: de `d321aca023461c1d8d042ac9ab4fe5c15a9e993a` a `7e4c0b4d066a2885120e48b4a5975a839e2f4b36`, pelo `git diff`. É um commit, em cinco arquivos: o hook, o teste, as duas listas de mutantes e o fragmento do changelog.

- **A1 fechado, para toda família de programa.** A prova do destino agora exige que a primeira palavra da linha seja o próprio `forge-check`, pelo nome ou pelo caminho, e a segunda, o subcomando. É uma lista do que é aceito, não do que é proibido: qualquer outro programa cai na recusa sem precisar ser previsto.
- **O que o A1 pedia junto:** entraram o teste do ramo de recusa, o mutante, a docstring e a lista do corpo do PR.
- **Defeito novo:** nenhum encontrado.

### Conferido nesta rodada
**Comparação da base com o head:** 29 linhas, com a mesma entrada, no hook da base `404b935623a3fad5ce39f5243adba62f98c0c325` e no deste head. As linhas da família do A1, com vários programas, estão recusadas nos dois. Só seis mudam de recusada para livre, e nas seis o programa é o `forge-check` e o pedido é outro. As demais têm o mesmo resultado nos dois.

**Testes do diff:** `tests.test_conformidade_i227`, 17 testes, OK. O teste novo, `test_so_o_forge_check_prova_o_destino`, troca só o programa da linha e confere as duas respostas, a aceita e a recusada.

**Mutantes:** o IP19 tira a condição nova e aponta o teste novo. O IP3 foi reapontado para `test_os_outros_subcomandos_que_gravam_no_pedido_recusam`, o que faz sentido: com a condição nova, o lançador antes do programa já é recusado por ela, e o que sobra ao IP3 é o subcomando. Os checks de mutação das duas listas passaram no CI deste head; não rodei a mutação na minha máquina. `bin/forge-mutante --cobertura`, com a base do PR, não aponta guarda sem mutante, e `--conferir` não aponta trecho fora do lugar.

**CI do head:** dez partes da suíte, teto de pulados, mutação, instalação e as demais conferências concluídos e verdes. Pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.

- ci: 7e4c0b4d066a2885120e48b4a5975a839e2f4b36 verde

## Parecer
afrouxamento real: sim, e só o decidido pelo dono (2026-12-30 15:24, item 8, I-227): o `anotar` e o `entrega --pedido` de outro pedido deixam de ser recusados pela linha protegida do pedido de exemplo. A parte que ia além, a do A1, saiu. Nenhum teste saiu nem deixou de rodar. O rótulo é do dono.

**Aprovado.** O único bloqueante está fechado, com teste e mutante.
