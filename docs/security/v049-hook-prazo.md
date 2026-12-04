---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-hook-prazo
commit: bd6751e565123e95c8003b7f9a201348e1dac19c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049-hook-prazo (E1.207, PR 1182)

Escopo: `hooks/_comum.py` (`carga_por_nucleo`, `prazo_da_decisao`, `alongar_pela_carga`, a chamada em `executar`), os testes em `tests/test_pr_hook_prazo.py`, `tests/test_hooks.py` e `tests/test_hooks_volta_propriedades.py`, e os mutantes M1 a M9. Diff lido de `b4403ea8..bd6751e5`.

## Gatilhos
Gatilhos: hook de controle (vigia de prazo dos hooks `conformidade`, `parecer`, `agentes`), falha fechada no prazo vencido.

## Achados
- A1 (recomendado) hooks/_comum.py:3014 · Sem /proc (macOS), idade_do_processo dá 0 (:2917) e a carga é lida (getloadavg): o prazo de até 7,5 s conta de depois da partida e dos imports, e a folga até o timeout de 10 s cai de 6 s para 1,5 s. Alongar só quando a idade do processo foi medida.

## Sondas

## Detalhe dos achados
**Os quatro pontos pedidos, conferidos no head:**
- **Carga forjada não alonga além do teto.** A carga vem só do kernel (`os.getloadavg`, `os.sched_getaffinity`, `hooks/_comum.py:2852-2859`), sem ambiente nem arquivo do projeto. Um agente pode subir a carga real com processos, mas o ganho máximo é o teto `PRAZO_DO_MERGE_S` (`:2865`), e o prazo vencido continua recusando. A afinidade é a do processo do hook, herdada do Claude Code, fora do alcance do agente. Teste: `CalculoDoPrazo.test_ataque_carga_forjada_pelo_ambiente_nao_alonga`; mutantes M3 e M7.
- **Leitura lenta ou que falha fica nos 3 s e recusa.** A leitura roda dentro do vigia já armado no prazo comum (`:3012-3015`). `PrazoVencido` é `BaseException` e não cai no `except` de `carga_por_nucleo` (`:2857`). Falha, NaN, infinito ou valor negativo dão 0, e o prazo fica no comum (`:2857-2859`, `max(..., 1.0)` em `:2865`). Testes: `test_ataque_leitura_que_falha_ou_valor_invalido_fica_no_prazo_comum`, `test_ataque_leitura_da_carga_que_demora_recusa_no_prazo_comum` (relógio em 3 s, armados `[3, 0, 0.5, 0, 0.5, 0]`); mutantes M1, M2 e M8.
- **O teto cabe no timeout de 10 s.** 7,5 + 2 x 0,5 = 8,5 s, contados da partida do processo quando `/proc/self/stat` existe. `resta()` (`:3005-3006`) lê o `hook.prazo_s` já alongado, então a sessão e o registro depois do vencido ficam dentro do teto. O `agentes` (`PRAZO_DO_HOOK_S = 8.0`, `hooks/agentes.py:1711`) já está acima de 7,5 e não lê a carga (`:3014`). Todos os hooks com vigia têm `timeout: 10` em `hooks/hooks.json`. Teste: `test_ataque_teto_cabe_no_timeout_do_hooks_json_com_folga`; mutantes M3 e M9. A exceção é o A1.
- **O vencido nunca libera.** `prazo_vencido` não muda neste diff. `alongar_pela_carga` nunca encurta o prazo (`:2873`, M5), e `estender_prazo` ainda leva o merge a 7,5 s sem rearmar para baixo (`test_merge_sob_carga_nao_encurta`, M6). Se o alarme vencer entre `hook.prazo_s = prazo` e o rearme (`:2875-2876`), a chamada recusa do mesmo jeito; só o texto mostra o prazo alongado.

**A1** (recomendado; severidade baixa; esforço P; dono `forge:developer`).
- **Evidência:** `hooks/_comum.py:3014` chama `alongar_pela_carga` sem conferir de onde o prazo conta. Sem `/proc`, `idade_do_processo` devolve 0 (`:2917`) e `inicio` é o momento depois do interpretador e dos imports (`:3003`). Já `os.getloadavg` funciona no macOS, por outra via que não `/proc`. Sonda local, simulando a falta de `/proc` (script em `$TMPDIR`, fora da árvore): `idade_do_processo("parecer") = 0.0` e `prazo_da_decisao() = 7.5`, com carga 10 em 4 núcleos e sem `sched_getaffinity`.
- **Caminho de ataque:** num host macOS, um agente sobe a carga da máquina e manda uma linha crítica longa para a decisão passar do prazo. O vigia arma 7,5 s a partir de `inicio`, e a partida mais os imports, lentos sob essa carga, ficam fora da conta. Se a partida passar de 1,5 s, o Claude Code mata o hook aos 10 s e a chamada passa. Antes do PR, com 3 s, a folga era de 6 s. Partida medida aqui com a máquina livre: 0,06 s. Para passar de 1,5 s, a carga teria de chegar a cerca de 25 por núcleo, ou faltar o cache compilado. É uma regressão da garantia do A6 do #888 nas plataformas sem `/proc`. Severidade baixa, mas o ataque é viável.
- **Correção mínima:** só alongar quando o prazo conta da partida do processo. Por exemplo, em `executar`, guardar a idade medida e trocar a condição de `:3014` por `armado and hook.prazo_s < PRAZO_DO_MERGE_S and idade_medida > 0`. Nos testes em processo, `idade` vem por argumento: a condição deve aceitar a idade passada explicitamente. Outra opção: `carga_por_nucleo` devolver 0 quando `/proc/self/stat` não pode ser lido. Teste do ataque: `decidir(..., carga=10.0)` com `idade_do_processo` devolvendo 0 e sem `idade` explícita deve armar só `[3.0, 0]`.
- **Pré-existente:** a mesma folga de 1,5 s já existia no `gh pr merge` em macOS (`estender_prazo`). Isso fica fora deste item, e a correção acima não o cobre.

**Testes e CI.**
- `python3 -m unittest tests.test_pr_hook_prazo.CalculoDoPrazo tests.test_pr_hook_prazo.PrazoSobCargaNoVigia tests.test_pr_hook_prazo.LancadorDosTestes`: 12 testes, OK, com carga 1,99 em 4 núcleos.
- `forge-mutante --processos 1 tests/mutantes/v049-hook-prazo.json tests/mutantes/v049-hook-prazo-2.json` no rev `bd6751e56512`: M1 a M9 morreram. M1 e M8 morreram por erro no teste declarado.
- CI do PR 1182 no head `bd6751e5`: suíte 1 a 10, bateria, instalação e teto de pulados verdes. A catraca está vermelha só à espera do rótulo dos pareceres.
- O lançador dos fixtures muda (`tests/test_hooks.py`): os fixtures que liberam no prazo de produção passam a ler a carga real, e os que recusam ficam com a fronteira fixa de 3 s (`carga_por_nucleo = 0`). Assim a prova de recusa não depende da máquina. Não há afrouxamento.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usados: leitura estática, a sonda local acima, os testes novos e os mutantes do item. Não houve varredura de segredos: o diff só tem código de hook e testes.
