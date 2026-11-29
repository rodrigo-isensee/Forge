---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-vigiar-ci
commit: c759c2488f940e6e7f23ad915d564f22c7f0f9e7
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048, vigia do CI (O6 PR-2), revalidação da volta 1

E14.221 (tech-lead): [branch melhoria/v048-vigiar-ci] review delta da volta 1 do #991 (até c759c248) (E14.221).

## Achados
- A1 (recomendado) bin/forge-vigiar-ci:60 · em_espera só vê se o nome de espera está no rollup: com o rótulo, a catraca roda de novo no mesmo SHA; o "catraca (espera rótulo)" antigo pode ficar ao lado do "catraca" pendente e o vigia dá verde cedo. Sugestão: em espera só sem o exigido no rollup.

## Verificação
- Delta lido: `forge-check parecer delta docs/reviews/v048-vigiar-ci.md`, intervalo a27039a7..c759c248, domínio bin/forge-vigiar-ci, skills/esperar-estado/envio-longo.md, tests/test_vigiar_ci.py e as specs tests/mutantes/v048-vigiar-ci{,-3,-4}.json.
- A1 da 1ª rodada (rollup vazio): resolvido. Exigido ausente segura a espera (linha 61); test_rollup_vazio_ou_ausente_segue_esperando e test_rollup_sem_os_exigidos_segue_esperando reproduzem S1 e S2 e passam.
- A2 (nomes): resolvido. ESPERA usa os sufixos reais, e test_agregadores_do_vigia_sao_os_dos_workflows os lê de ci.yml (linha 681) e catraca.yml (linhas 61 e 70); "pareceres" saiu.
- A3 (STALE): resolvido, em QUEBRADO com teste e mutante M19.
- Fora dos achados: estado desconhecido sai com fim=erro e 2; nomes e estado saem escapados (sem forjar `fim=`). O `--exige` é o mesmo comportamento (quais checks a espera exige) parametrizado para CI de projeto, sem contrariar R-NEUTRO. A decisão do autor de manter "bateria (pareceres)" reprovado como vermelho bate com o ci.yml: em espera o job sai verde com a saída `espera`, então o vermelho dele é defeito real.
- Tamanho (H1): bin/forge-vigiar-ci com 93 linhas no total, um comportamento; dentro do teto.
- Testes do item: `python3 -m unittest tests.test_vigiar_ci`, 17 testes, OK.
- Mutantes: `bin/forge-mutante --processos 1` nas 3 specs, M1 a M25 morreram (M8, M13 a M15, M22, M24 e M25 por erro, o teste declarado erra sob o mutante e passa sem ele); `--cobertura --base a27039a7`, sem guarda descoberta.
- CI do head lido em `gh pr checks 991`: 16 pass, 5 skipping, nenhum pendente nem falho.
- ci: c759c2488f940e6e7f23ad915d564f22c7f0f9e7 verde

## Parecer
Aprovado. Os três achados da 1ª rodada estão corrigidos, cada um com teste e mutante, e o CI do head está verde. A1 é recomendado (rótulo posto depois, mesmo SHA; o forge-fechar confere os checks de novo) e vira cartão depois do merge.
