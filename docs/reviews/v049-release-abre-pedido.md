---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-release-abre-pedido
commit: eded2e002d543db1c820171673ce5c0da837aa34
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-09
---
# Review: v049 (E1.1153, PR 1357, RELEASE-ABRE-PEDIDO-PELA-FERRAMENTA fatia 1, volta 1)

Base 9d7aca27, head eded2e00; cópia própria por `forge-copia clone ... --revisao`. Revalidação (H3): li só o delta de `forge-check parecer delta` (c0f40899..eded2e00: scripts/abrir-pedido-release.py, tests/test_abrir_pedido_release.py, tests/mutantes/v049-release-abre-pedido-2.json e -3.json, changelog.d/v049-release-abre-pedido.md).

- ci: eded2e002d543db1c820171673ce5c0da837aa34 verde

Leitura do CI: (`gh run list --commit eded2e00`: CI, Catraca e Obsoletas completed success; o descendente c3f24107, só com docs/security/, também verde: as 10 partes da suíte, instalação, bateria (passos, verificações longas, python 3.14) e catraca (conferência) em pass)

## Achados
- A1 (recomendado) scripts/abrir-pedido-release.py:73 · `pasta.iterdir()` fora do try: pasta sem permissão de leitura (usuário comum) sai com traceback e rc 1, o código de "já existe"; capture OSError e levante Recusa (rc 2), como na leitura da origem.
- A2 (recomendado) scripts/abrir-pedido-release.py:109 · erro na escrita depois do os.open (ENOSPC, EIO) sai com traceback e rc 1 e deixa release-X.Y.Z.md vazio; a rodada seguinte diz "já existe". Capture OSError, apague o alvo e levante Recusa.
- A3 (recomendado) scripts/abrir-pedido-release.py:72 · na virada de minor o `Depende de:` herdado é o pedido da versão anterior; dizer no uso que --depende-de é obrigatório na virada (cartão, como o brief já decidiu).

## Sondas

## Parecer
Aprovado no eded2e00. O bloqueante A1 da rodada anterior fechou; o A2 recomendado (origem ilegível) fechou; o A3 recomendado anterior segue como cartão (agora A3).

Conferido por sondas próprias em fixture descartável no scratchpad (`python3 -I`, ambiente limpo):
- A1 anterior (S1): `--versao` com `٠.٤٩.٥`, `０.49.5`, `𝟎.49.5`, `0.049.5`, `0.49.1234567` e `0.49.5\n` saem 2 com "fora da forma X.Y.Z"; a pasta fica só com release-0.49.4.md.
- Origem (S2): com release-𝟗.99.99.md e release-0.050.0.md na pasta, o maior válido segue o 0.49.4 e o pedido gravado diz `Depende de: v049`.
- Origem que não é arquivo comum (S3): release-9.9.9.md como link para fora, link pendente, pasta e FIFO ficam de fora (rc 0, `Depende de: v049`, sem travar no FIFO).
- A2 anterior: origem com UTF-8 inválido sai 2 com "ilegível", sem traceback e sem gravar; pasta só leitura (/sys) sai 2 com "não gravou: Read-only file system".
- Traceback com rc 1 que sobra: só os dois de A1 e A2 deste parecer (iterdir e escrita, provados com mock no processo); nenhum com gatilho de segurança, a pasta é do operador, por isso recomendados.
- Mutantes: rodei `bin/forge-mutante --processos 1` nas três specs (tests/mutantes/v049-release-abre-pedido.json, -2.json e -3.json, rev eded2e002d54): os 20 morreram (três por erro do teste declarado sob o mutante, que passa sem ele: origem só arquivo comum, linha 74, e erro de leitura e de gravação, linhas 80 e 107); `--cobertura --base c0f40899` sem guarda descoberta; `--conferir --base c0f40899`: trechos no lugar.
- Testes do item, um por vez com FORGE_SUITE_PROCS=1: test_abrir_pedido_release (12 OK), test_reval_delta (OK).
- Afrouxa regra: não; o delta só aperta as guardas (forma da versão, tipo da origem, E/S como recusa), sem mexer em invariante, regra ou guarda existente.
- Tamanho: o delta soma cerca de 10 linhas de código ao script; segue dentro do teto H1.
- Changelog: o fragmento descreve as recusas novas e a origem só arquivo comum, de acordo com o código.
