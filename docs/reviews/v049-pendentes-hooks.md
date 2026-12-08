---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-pendentes-hooks
commit: 5d1432fec47186acc8258054ffc8dfa3aa7985bf
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-08
---
# Review: mutantes pendentes dos hooks (PR #1341, E1.1066, lote 104 item 5)

- ci: 5d1432fec47186acc8258054ffc8dfa3aa7985bf verde

## Conferido
- Diff `a26f36fb..5d1432fe`: 7 arquivos, só o `de`/`para` de sete mutantes em `tests/mutantes/hk3-parecer-pasta-14.json` (três), `hk3-parecer-pasta-15.json`, `pesado-trava-fundo.json`, `s8-verde-protegido.json` e `v0451-n1n3.json` (um cada), 7 linhas a menos em `tests/fixtures/mutantes-pendentes.txt` e o fragmento `changelog.d/v049-pendentes-hooks.md`; `hooks/` sem diff.
- Cada `de` aparece uma vez na fonte e cai na guarda que o campo `guarda` descreve: os quatro de `hk3-parecer-pasta-14/15` em `hooks/parecer.py:107` (o conjunto `CONDICAO`, não o `CONTROLE` da linha 83); o de `pesado-trava-fundo` em `hooks/pesado.py:449` (leitura do `cmdline` por processo, não o `listdir` da 444); o de `s8-verde-protegido` em `hooks/conformidade.py:2508` (`checar_texto`, não a 5067); o de `v0451-n1n3` em `hooks/conformidade.py:3311` (`expansao_do_alias`, não a 4339). O `para` troca o mesmo token de antes.
- `bin/forge-mutante <spec> --ids <os do diff> --processos 1` no head, spec por spec: os 7 morreram (`hooks/parecer.py:107` quatro vezes, `hooks/pesado.py:449`, `hooks/conformidade.py:2508` e `:3311`).
- `bin/forge-mutante --conferir --todas`: rc 1 na base e no head; a diferença ordenada das saídas é só a saída das 7 linhas "o trecho aparece 2 vezes", nada novo (o restante é de outros cartões).
- `python3 -m unittest tests.test_forge_mutante.ConferirTodas.test_toda_spec_do_forge_confere_com_a_fonte_fora_as_pendentes`: OK.
- `gh pr checks 1341` no head 5d1432fe: suíte 1/10 a 10/10, passos, verificações longas, instalação, catraca (conferência) e teto de pulados `pass`; só `bateria (espera parecer)` pendente, à espera deste parecer.

## Parecer
Aprovado no head 5d1432fe: as 7 âncoras passam a uma ocorrência na guarda certa, os 7 mutantes morrem, a lista de pendentes só encolhe (AR-12) e os hooks do dono ficam sem diff.
