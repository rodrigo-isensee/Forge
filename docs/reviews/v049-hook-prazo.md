---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-hook-prazo
commit: bd6751e565123e95c8003b7f9a201348e1dac19c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049 · HOOK-PRAZO-SOB-CARGA (PR 1182, E1.195; review E1.205)

Instância diferente do autor. Diff lido contra o `Base-sha` b4403ea8: `hooks/_comum.py` (+37/-1), `tests/test_pr_hook_prazo.py`, `tests/test_hooks.py`, `tests/test_hooks_volta_propriedades.py`, specs `tests/mutantes/v049-hook-prazo.json` (M1 a M8) e `-2.json` (M9), fragmento `changelog.d/v049-hook-prazo.md`.

## Verificação
- ci: bd6751e565123e95c8003b7f9a201348e1dac19c verde
- CI lido em `gh pr checks 1182`, run 47302368243 do head (suíte 1/10 a 10/10, bateria (passos, python 3.14, verificações longas, suíte verde), instalação, teto de pulados e árvore já provada, todos `pass`; fora `bateria (pareceres)`, `bateria` e `catraca`, como manda o G3).
- Testes do item, à mão (carga 1,70 em `/proc/loadavg`, abaixo de 8): `python3 -m unittest tests.test_pr_hook_prazo.CalculoDoPrazo tests.test_pr_hook_prazo.PrazoSobCargaNoVigia tests.test_pr_hook_prazo.LancadorDosTestes`: 12 testes, OK.
- Mutantes: `bin/forge-mutante --processos 1` nas duas specs, rc=0: M1 a M9 morreram (M1 e M8 por erro do teste declarado, o que conta como morte: a exceção escaparia e derrubaria o hook). `bin/forge-mutante --cobertura --base b4403ea8`: rc=0, toda condição mudada do diff coberta por mutante declarado (2855, 2856, 2859, 2873, 3014).
- Tamanho (H1): 37 linhas de código em `hooks/_comum.py`, um comportamento só; dentro do teto.

## O que conferi, item a item do brief
- **O prazo cresce com a carga:** `prazo_da_decisao` faz `min(round(3 s vezes max(carga por núcleo, 1), 1), max(PRAZO_DA_DECISAO_S, PRAZO_DO_MERGE_S))`; piso 3 s, teto 7,5 s. A carga é a de 1 min do kernel sobre os núcleos da afinidade (`sched_getaffinity`), com `cpu_count` sem afinidade e 1 núcleo quando desconhecido. Nada do ambiente entra na conta (teste do ataque de carga forjada).
- **O vencido segue recusando:** `alongar_pela_carga` só rearma para cima (`prazo <= hook.prazo_s` retorna), com o tempo já gasto descontado de `inicio` (inclusive a idade do processo, A6 do #888); a mensagem de recusa usa `hook.prazo_s`, então cita o prazo efetivo. `test_carga_alta_libera_o_que_cabe_e_recusa_o_vencido` prova as duas pontas e a sequência de armes.
- **Teto dentro do `timeout`:** 7,5 s mais os dois vigias de 0,5 s dá 8,5 s, o mesmo orçamento já aceito para o `gh pr merge` (`estender_prazo`); o teste lê o menor `timeout` do `hooks.json` e desconta a folga de parede.
- **Leitura da carga só quando pode alongar:** guarda `armado and hook.prazo_s < PRAZO_DO_MERGE_S` (M6, M9); o prazo largo dos testes e o `prazo_do_hook` no teto não leem `/proc`. A leitura roda sob o vigia já armado: se trava, o prazo comum vence e recusa (teste da leitura lenta), sem o corte de 10 s liberar.
- **Interação com o merge:** `estender_prazo` depois da carga continua sem encurtar (`PRAZO_DO_MERGE_S <= hook.prazo_s`); `test_merge_sob_carga_nao_encurta` cobre carga 2 e carga no teto.
- **Custo do corpus:** o CI do head inclui `bateria (verificações longas)` e a suíte verdes; a leitura extra é uma chamada a `getloadavg` e outra a `sched_getaffinity` por decisão, só abaixo do teto.
- **Fixtures e lançador:** `producao` fixa a carga em 0 (fronteira dos 3 s determinística); `producao-carga` só para fixture que libera (`codigo == 0`), que é o que a carga real pode mudar de forma legítima. Determinismo preservado nos que recusam.
- **Troca do 3.0 em `test_hooks_volta_propriedades`:** `assertLess(cpu, _comum.prazo_da_decisao())` mede contra o prazo que o hook teria em produção naquela máquina; como o prazo é de parede e parede não fica abaixo de CPU, o invariante real é esse. Aceito.
- Regras: `R-VERIFY`, `R-CUSTO` e `R-NEUTRO` sem impacto; o afrouxamento (prazo maior sob carga) está destacado no título, como pedem os invariantes, e depende do rótulo `afrouxa-regra` do dono (`hooks/_comum.py` é controle, ADR 0008).

## Pendências fora do código (não mudam o veredito)
- A `catraca (conferência)` do run 47302452958 falha também pelo texto do PR, não só pelo rótulo: `R-CONTRIB: PR sem a seção 'Projeto de origem'` e `sem a seção 'Como medir'`. O corpo do PR 1182 precisa dessas duas seções (modelo em `.github/pull_request_template.md`) antes do rótulo; muda só o texto, não o head.

## Parecer
Aprovado no head bd6751e5. O cálculo é pequeno, isolado em três funções com um propósito cada, com teto que cabe no `timeout` e sem caminho de alongar pelo ambiente; o rearme nunca encurta e o vencido recusa com o prazo efetivo no texto. Guardas com teste de comportamento do ramo de falha e mutante declarado por linha, todos mortos.
