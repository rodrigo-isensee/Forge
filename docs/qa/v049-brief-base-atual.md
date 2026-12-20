---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-brief-base-atual
commit: fc43e68e74c4c7f3f1e6b1e3ecc256ee897a5217
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-19
---
# QA: v049-brief-base-atual (E1.2982, BRIEF-BASE-ATUAL-CONFERIDO)

O código e os testes da entrega passam na minha conferência. Revalidação (E1.2990): o parecer anterior reprovou só porque a parte 3/10 do CI caiu num teste de orçamento do hook fora do diff; o CI rodou de novo e a suíte está verde. Sem teste novo do código nesta volta.

- ci: fc43e68e74c4c7f3f1e6b1e3ecc256ee897a5217 verde via 3594fc16d6445b91cf4f639828bf7eb08f61eaac

O diff entre fc43e68e e 3594fc16 lista só pareceres (pastas de QA, review e segurança). O run 50533684396 é do descendente 3594fc16: as 10 partes da suíte, passos, verificações longas, python 3.14, teto de pulados, mutação (lista e as duas specs), instalação e árvore já provada passam. `bateria` e `bateria (pareceres)` ficaram vermelhos só por lerem o parecer anterior reprovado (fora do que PARECER-LE-O-CI exige).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| `brief gerar --branch` recusa (rc 1) com `origin/<base>` local atrasado e manda `git fetch`; depois do fetch grava a ponta | `BaseShaDoBrief.test_origin_local_sem_fetch_recusa_e_com_fetch_grava_a_ponta` | local = remoto menos 1 commit; sem `Base-sha` na saída | passou; cai na base 02bf98c0 |
| Base apagada no remoto recusa, "remoto em nenhum" | `test_base_apagada_no_remoto_recusa` | remoto vazio | passou; cai na base |
| Sem rede só avisa, rc 0, grava o do último fetch (não trava) | `test_sem_rede_avisa_e_grava_o_do_ultimo_fetch` | origin inalcançável | passou; cai na base |
| Repositório do código (`refs/heads/`) não compara com o remoto | `test_base_por_refs_heads_nao_compara_com_o_remoto` | `da_base` diferente de `refs/remotes/origin/` | passou; cai na base (erro: função inexistente) |
| Sem `--branch` não confere | os 6 testes anteriores de `BaseShaDoBrief` | `branch` vazio | passou |

## Execução
- `python3 -m unittest tests.test_forge.BaseShaDoBrief` no head: `Ran 10 tests ... OK`.
- Vermelho: `bin/forge-testes --vermelho` do módulo inteiro (`test_forge`) não terminou no prazo (máquina com load1/nproc acima de 1). Prova alternativa à mão, cópia do head com o `bin/forge-check` de `origin/develop`: `Ran 10 tests ... FAILED (failures=3, errors=1)`; os 4 testes novos caem, os 6 antigos passam.
- Mutação: `bin/forge-mutante` local recusou por carga (`forge-mutante: o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00`), sem execução. Vale o CI do head: `mutação (specs do diff)` das duas specs pass (26 s e 18 s) e `mutação (lista das specs)` pass. `forge-mutante --cobertura --base origin/develop`: as 5 linhas de guarda mudadas (11597, 11600, 11603, 11604, 12180) têm mutante declarado (B1 a B9).
- Sem rede e repositório sem remoto: a recusa não os trava (testes 3 e 4); `ls-remote` com prazo vencido cai em "não conferido" (`remoto_da_branch`, `TimeoutExpired`), só aviso.
- Afrouxamento real: não. O diff só acrescenta (158 inserções, 0 remoções); nenhuma regra, invariante ou teste removido.
- Janela de carga: o cgroup não expõe `cpu.pressure`; `cpu.stat` lido; loadavg do nó entre 3 e 9 em 4 CPUs (máquina carregada); nenhuma medição de velocidade neste parecer.

## CI do head (`gh pr checks 1602`, run 50533684396)
A falha anterior (suíte 3/10, teste de orçamento de CPU do hook, 3,000082 s contra 3,0 s, fora do diff) não se repetiu: `suíte (python 3.12, parte 3/10)` pass (4m11s).

Sem achados abertos: o A1 anterior (CI não verde) está resolvido.
