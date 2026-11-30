---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-semaforo-carga
commit: 4d346578dd6e64fdf01a7fa26b150bdab1272886
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (O7 PR2, admissão do hook pesado pela carga), volta 1

Revalidação (E14.348) do PR #1005 no head 4d346578, depois da 1.ª rodada (E14.323, reprovada no head 13ab9840 pelo A1 deste review e pelo A1 de QA e segurança). Leitura só do delta.

## Delta lido
`forge-check parecer delta docs/reviews/v048-semaforo-carga.md`, intervalo 13ab9840e1f3..4d346578dd6e, domínio de código e testes: `bin/forge-status`, `changelog.d/v048-semaforo-carga.md`, `docs/hooks.md`, `hooks/pesado.py`, `tests/mutantes/v048-semaforo-carga.json`, `tests/test_maquina.py`. Os pareceres de QA e de segurança da 1.ª rodada também estão no intervalo e ficam fora do domínio deste review.

## Checklist (regras de leitura, só o delta)
- A1 de QA e segurança (KeyError com leitura dupla): `tem_folga` (`hooks/pesado.py:200-201`) lê `pesado.json` uma vez e passa a leitura a `outras_vezes` pelo novo parâmetro `vezes`. `vezes[c]` em :203 indexa só chaves vindas dessa mesma leitura, então a corrida da S1 acabou. `motivo` (:453) segue chamando `outras_vezes` sem `vezes`: faz uma leitura só e não indexa, então não há risco. A mudança é pequena e o nome do parâmetro diz o que ele é.
- Teste `test_folga_le_o_estado_da_maquina_uma_vez_so`: `_maquina.ler` devolve leituras divergentes (vez viva, depois `{}`), como na sonda S1, e o teste espera a recusa pelo intervalo (`False`). É teste de comportamento, não lê a fonte. O intervalo vai fixado a 15 pelo ambiente do próprio teste.
- A1 deste review: `docs/hooks.md:101` descreve a admissão pela carga. Os valores batem com o código: `CARGA_MAXIMA = 0.75` (:165), `FOLGA_GB = 4.0` (:166), `PISO_GB_PADRAO = 2.0` (`hooks/agentes.py:92`), `INTERVALO_S = 15` (:56) e `ESPERA_S = 240` (:54). Resolvido.
- A2 deste review: `bin/forge-status:150` mostra "tarefas pesadas N (admissão pela carga)", sem `vagas()`. O import saiu, os dois testes de status foram realinhados e o fragmento do changelog cita a mudança. Resolvido.
- A3 deste review (variáveis de teste no ambiente de produção): fica como cartão, como o brief aceita. Repito abaixo como recomendado.
- Commits: dois commits de código, ambos em Conventional Commits em português e citando a etapa E14.338.

## Verificação
- `python3 -m unittest tests.test_maquina tests.test_pesado_livre` (ambiente limpo, `env -i`): 48 testes, OK.
- `bin/forge-mutante tests/mutantes/v048-semaforo-carga.json --ids M7,M8` (rev 4d346578dd6e, spec eed587f3): M7 morreu em `hooks/pesado.py:201`, M8 em `hooks/pesado.py:185`. As duas guardas novas do delta têm um mutante cada.
- ci: 4d346578dd6e64fdf01a7fa26b150bdab1272886 verde

## Achados
- A3 (recomendado) hooks/pesado.py:191 · FORGE_PESADO_INTERVALO_S, que existe para os testes, também zera o intervalo em produção (mesmo precedente de FORGE_PROC e FORGE_NPROC). Vira cartão depois do merge: restringir as variáveis de teste ao ambiente de teste.

## Parecer
Aprovado. O delta corrige o A1 de QA e segurança com uma leitura só, e o teste das leituras divergentes junto com M7 e M8 prova a correção. A doc do hook e o `forge-status` acompanham a admissão pela carga. O CI do head está verde. O A3 segue como cartão.
