---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-pesado-espera-relogio
commit: 313f9b1e31a2c814fe9ea82f89f4a6835707382f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-03
---
# Review de segurança: v049 (PR 1162, espera do pesado pelo relógio), revalidação da volta 2

Revalidação por delta no head 313f9b1e (E1.69). Delta lido: `forge-check parecer delta` em `e22da1dc..313f9b1e`: nenhum arquivo do domínio mudou; fora do domínio, só `tests/mutantes/v049-pesado-espera-relogio-2.json` (M19 a M22) e os pareceres. A rodada anterior está no git (1291d8cb).

**Afrouxa: não.** Gatilhos: hook de controle (hooks/pesado.py, R-TETO), analisador de comando.

## Estado dos achados anteriores
- A1 a A6 fechados (como em 8a79e2c3).
- A7, A8 e A9 seguem como ideia (I-PESADO-GRAFIA-A7-A9, ordem do dono 03/12): grafia de comando, não seguram o merge. Ficam abertos como recomendado, sem correção nesta branch.
- A10 fechado: M19 a M22 declaram as quatro guardas da `texto_do_c` (hooks/pesado.py:338, 340, 343 e 345; o `de` de cada uma bate com o código do head), e `catraca` e `catraca (conferência)` estão verdes no head (run 47243268802).

## Achados
- A7 (recomendado) hooks/pesado.py:342 · ideia I-PESADO-GRAFIA-A7-A9 (ordem do dono 03/12, grafia de comando, não segura o merge): `bash -c - "bin/forge-mutante x.json"` não pesa (S8 de 8a79e2c3)
- A8 (recomendado) hooks/pesado.py:363 · ideia I-PESADO-GRAFIA-A7-A9 (ordem do dono 03/12, grafia de comando, não segura o merge): python com curta junta terminada em W ou X não pesa (S9 de 8a79e2c3)
- A9 (recomendado) hooks/pesado.py:366 · ideia I-PESADO-GRAFIA-A7-A9 (ordem do dono 03/12, grafia de comando, não segura o merge): `/bin/bash -c "bin/forge-mutante x.json"` não pesa (S10 de 8a79e2c3)

## Riscos aceitos e ferramentas
Nenhum risco aceito (A7 a A9 vão a ideias por ordem do dono, não por aceite de risco).
- ci: run 47243268813 do head 313f9b1e todo verde (baterias, instalação python 3.14, suíte 1 a 10). A suíte 2/10 falhou na 1.ª tentativa (job 144740735566, tests/test_hooks.py:4386, `test_partida_lenta_recusa_o_merge_antes_do_corte`, falha de tempo num teste e num hook que o PR não toca) e passou na reexecução (job 144744883269). `bateria (espera parecer)` é o status que espera os pareceres.

O mutante não rodou nesta máquina: a carga estava em 9.01, acima do limiar 8 do brief; a declaração dos mutantes está coberta pela catraca verde do CI. Ferramentas: leitura do delta e dos logs do CI.
