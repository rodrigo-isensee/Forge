---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-release-abre-pedido
commit: eded2e002d543db1c820171673ce5c0da837aa34
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-09
---
# Review de segurança: v049 (E1.1155, PR 1357, RELEASE-ABRE-PEDIDO-PELA-FERRAMENTA fatia 1), volta 1

Revalidação por delta (`forge-check parecer delta`): c0f40899..eded2e00. No domínio só `scripts/abrir-pedido-release.py`; fora: changelog.d, tests/mutantes/*-2.json e -3.json, tests/test_abrir_pedido_release.py. A rodada anterior (853dbddc) fica no git. Cópia própria por `forge-copia clone ... --revisao`; sondas em fixtures descartáveis no scratchpad, `python3 -I`.

- ci: eded2e002d543db1c820171673ce5c0da837aa34 verde (21 checks em pass, as 10 partes da suíte, instalação, teto de pulados, catraca e conferência; só `bateria (espera parecer)` pendente, que espera este parecer)

Gatilhos: escrita de arquivo a partir de entrada (nome derivado de --versao), conteúdo gerado a partir de entrada (--depende-de e o pedido anterior)

## Achados
- A4 (recomendado) scripts/abrir-pedido-release.py:94 · não explorável: a checagem de link vê só o último componente da pasta (link intermediário grava pelo link, S4) e há janela entre o is_symlink e o open; quem planta o link já escreve na pasta do operador. Só registro, sem mudança neste delta.

## Estado dos achados anteriores
- A1 fechado: PARTE `(0|[1-9][0-9]{0,5})` (linha 17) em VERSAO e RELEASE; `𝟎.49.5` e `０.49.5` saem rc 2 sem gravar (S1, S9) e o release-*.md homóglifo não entra no max (S2: Depende de: v049).
- A2 fechado: filtro `is_file() and not is_symlink()` (linha 74) e Recusa para OSError e UnicodeDecodeError (linhas 78 a 81); FIFO, pasta e link como maior release são ignorados (S6, S7, S14) e origem com bytes inválidos sai rc 2 com mensagem, sem traceback (S11).
- A3 fechado: 300 dígitos, 7 dígitos e `0.049.5` saem rc 2 (S5, S10); OSError do os.open vira Recusa rc 2 (linhas 107 e 108).

## Sondas
- S1 · `--versao 𝟎.49.5` com release-0.49.5.md na pasta · espera: rc=2, nada gravado · obtido: rc=2, nada gravado
- S2 · `--versao 0.49.6` com release-𝟗.99.99.md (veneno) e release-0.49.4.md (v049) · espera: Depende de: v049 · obtido: Depende de: v049
- S6 · `--versao 0.49.5` com FIFO release-9.9.9.md · espera: não trava · obtido: rc=0 sem esperar, origem release-0.49.4.md
- S11 · `--versao 0.49.5` com release-9.9.9.md de bytes `\xff\xfe` · espera: rc=2 sem traceback · obtido: rc=2, "origem release-9.9.9.md ilegível"

## Conferido no delta
O resto confere no delta: o O_EXCL com link pendente no alvo sai 1 ("já existe") sem criar nada fora da pasta (S12); nenhuma travessia (`0.49.5/..`, `../0.4.5`, `٠/٠.٤.٥`, separador árabe: rc 2, S3); o delta não toca regra, hook nem tests/config.json, logo não afrouxa regra. Teste do item: tests.test_abrir_pedido_release, 12 OK neste head (um módulo, `FORGE_SUITE_PROCS=1`). Escrita parcial por falha no `f.write` depois do open (disco cheio) ainda sai com traceback; sem caminho de ataque, fora do achado.

## Parecer
Aprovado: A1 (o bloqueante), A2 e A3 fechados no eded2e00, com as sondas da rodada anterior reexecutadas; o A4 segue registrado como não explorável.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão estática e sondas locais; varredura de segredos e de dependências não se aplica ao delta (biblioteca padrão, sem segredo nem dependência).
