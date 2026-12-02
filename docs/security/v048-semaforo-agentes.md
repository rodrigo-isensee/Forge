---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-semaforo-agentes
commit: 8aa3f0a7db3d2b3c6b36caac13841440ec0f4b8c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-02
---
# Review de segurança: v048 (E14.1454, O7-SEMAFORO-PESADO, PR 1143)

Primeira rodada, o PR inteiro (base 7b9a4b06..8aa3f0a7). O CI não rodou neste head (o GitHub não o disparou; `gh pr checks 1143` respondeu erro de GraphQL): este parecer não afirma CI; o portão do merge continua a pedir o CI do head todo verde.

Lido: `hooks/pesado.py` (o `--rodada` e `evento_da_rodada`), `bin/forge-testes` e `bin/forge-mutante` (`esperar_a_vez`), as linhas novas do `MAPA`, `tests/test_semaforo_rodada.py` e os ajustes de `tests/test_afetados_catraca_custo.py` e `tests/test_testes_tocados.py`.

## Gatilhos
Gatilhos: controle do Forge (hook `pesado`, R-TETO), sem credencial, dependência nem workflow.

## Detalhe dos achados
Sem achado. O que sustenta o parecer:
- Código que roda: o hook vem da raiz do próprio script (`Path(__file__).resolve().parent.parent`, `bin/forge-testes:1504` e `bin/forge-mutante:1317`), não do cwd; link simbólico ou arquivo ausente não roda (`bin/forge-testes:1328`); o interpretador sobe com `-s -E` (sem site do usuário nem PYTHONPATH). Testes `test_hook_ausente_ou_symlink_nao_barra_a_rodada` e `test_forge_mutante_com_symlink_nao_roda_o_hook`.
- Entrada do hook: o `--rodada` só casa com o argv exato e o evento sai de `json.dumps` com comando fixo (`hooks/pesado.py:489`), sem dado externo além do cwd e do ppid; quem o chama é o mesmo usuário, sem fronteira nova.
- Nunca barra e nunca trava: a espera tem teto pelo `timeout` do `subprocess.run`, que mata o hook; as travas do hook são `flock` (`hooks/_maquina.py:50`, `hooks/_comum.py:2745`), soltas pelo núcleo quando o processo morre, e a vez gravada tem o pid do chamador, que sai com ele (`pid_vivo`). Valor estranho em FORGE_SEMAFORO_ESPERA_S (texto, `nan`, `inf`) não derruba a rodada: o `ValueError` é pego e a espera do hook continua limitada pelo `espera_s()` dele.
- Pasta da máquina não gravável (sandbox, ADR 0009): `evento_da_rodada` devolve None e o hook sai 0 sem tocar estado (`hooks/pesado.py:488`); teste `test_pasta_da_maquina_nao_gravavel_pula_sem_erro`, com o controle `test_o_hook_com_rodada_pega_a_vez`.
- Pular com FORGE_ENTRADA=push só abre mão da fila (justiça de carga), não um controle de segurança; o envio já pede a vez.

Rodado aqui no head 8aa3f0a7: `python3 -m unittest tests.test_semaforo_rodada` (10 testes, OK).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, o teste novo e uma sonda local do `timeout` com `nan`; sem varredor de segredos nem SAST no PATH (lacuna do ambiente; o delta não traz credencial).
