---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-semaforo-carga
commit: 4d346578dd6e64fdf01a7fa26b150bdab1272886
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (O7 PR2, admissão do pesado por livre()), volta 1

Volta 1 (E14.350), PR #1005, head 4d346578 sobre a develop 1bc33680. A 1ª rodada (E14.325, head 13ab9840) fica no git.

Gatilhos: hook (controle do Forge: `hooks/pesado.py`, semáforo de tarefa pesada, R-TETO).

## Delta lido
`forge-check parecer delta` de 13ab9840..4d346578. No domínio: `hooks/pesado.py`, `bin/forge-status` e `docs/hooks.md`. Fora do domínio: `tests/test_maquina.py`, `tests/mutantes/v048-semaforo-carga.json` e o fragmento do changelog.
- `hooks/pesado.py:183-206`: `tem_folga` lê `pesado.json` uma vez (`:200`) e passa essa leitura a `outras_vezes` (parâmetro `vezes`, `:185`). As chaves de `outras` saem do mesmo dicionário, e `ocupada` exige `dict` (`:224`), então `vezes[c].get(...)` (`:204`) não dá mais `KeyError` nem `AttributeError`. Os outros chamadores de `outras_vezes` sem `vezes` continuam com uma leitura só. Em `motivo` (`:453`), a releitura só monta os nomes do texto da recusa e não indexa nada; numa corrida, o pior caso é a lista sair vazia, sem exceção.
- `bin/forge-status:129,150`: só tira `vagas()` da linha de status. É exibição, sem efeito na admissão.
- `docs/hooks.md`: a admissão pela carga descrita bate com o código: `CARGA_MAXIMA` 0,75 (`hooks/pesado.py:165`), `FOLGA_GB` 4 (`:166`), `INTERVALO_S` 15 (`:56`) e `ESPERA_S` 240 (`:54`).

## Achados anteriores
- A1 (bloqueante): **corrigido**. Reexecutei a sonda S1 em 4d346578 (`_maquina.ler` devolve a vez viva na 1ª chamada e `{}` depois; `pesado.tem_folga(H(),'u',time.time())`). Esperado: bool. Obtido: `False`, a recusa segue e não há exceção. O teste das leituras divergentes está em `tests/test_maquina.py:318`. `python3 -m unittest tests.test_maquina` deu `Ran 39 tests ... OK`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: o delta do `forge-check`, a sonda S1 reexecutada e a classe de teste local. A suíte inteira roda no CI.
- ci: 4d346578dd6e64fdf01a7fa26b150bdab1272886 verde
