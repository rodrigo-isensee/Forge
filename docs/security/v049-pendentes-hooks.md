---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-pendentes-hooks
commit: 5d1432fec47186acc8258054ffc8dfa3aa7985bf
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-08
---
# Review de segurança: v049 E1.1075 (PR 1341, lote 104 item 5, mutantes pendentes dos hooks, E1.1066)

- ci: 5d1432fec47186acc8258054ffc8dfa3aa7985bf verde

Diff lido: `git diff a26f36fb...5d1432fe` (5 specs de mutante, `tests/fixtures/mutantes-pendentes.txt`, fragmento do changelog); `hooks/` sem diff (`git diff --quiet` rc 0).

## Gatilhos
Gatilhos: mutantes que provam guardas de controle (`hooks/parecer.py`, `hooks/pesado.py`, `hooks/conformidade.py`).

## Conferido
- Âncoras, uma ocorrência cada e na guarda que o campo `guarda` descreve (leitura da fonte no head): os quatro de `tests/mutantes/hk3-parecer-pasta-14.json` e `-15.json` em `hooks/parecer.py:107` (`CONDICAO`, cada `para` tira só `if`, `elif`, `while` ou `until`); o de `pesado-trava-fundo.json` em `hooks/pesado.py:449` (`except OSError: continue` da leitura do `cmdline` por processo); o de `s8-verde-protegido.json` em `hooks/conformidade.py:2508` (`checar_texto`); o de `v0451-n1n3.json` em `hooks/conformidade.py:3311` (alias de shell `!`). O `para` troca o mesmo token de antes: a guarda provada não mudou, só ganhou contexto.
- Sem afrouxamento: a lista de pendentes só encolhe (7 linhas a menos, nenhuma nova), nenhum teste citado pelos mutantes mudou e nenhum hook mudou.
- `python3 -m unittest tests.test_forge_mutante.ConferirTodas.test_toda_spec_do_forge_confere_com_a_fonte_fora_as_pendentes`: OK (1 teste).
- `bin/forge-mutante <spec> --ids ... --processos 1`: recusado aqui pela trava de carga da máquina (load1/nproc 1.00, teto 0.75; nada executado), não contornado. A morte dos 7 vale pela prova do review e do QA no mesmo head (`docs/reviews/v049-pendentes-hooks.md`, `docs/qa/v049-pendentes-hooks.md`) e pelo CI.
- CI do head: suíte 1/10 a 10/10, passos, verificações longas, instalação, catraca e teto de pulados `pass`; só `bateria (espera parecer)` pendente, à espera deste parecer.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura do diff e da fonte, script local de contagem das âncoras (biblioteca padrão), o teste de conferência das specs, check-runs do head. Faltaram no PATH o varredor de segredos e o SAST da skill (lacuna; o diff só toca JSON de teste e texto, sem segredo nem dependência).
