---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-semaforo-sem-vez-rodada
commit: 245b4274e3dd5ae6a607b07fb9d20ce8853dab32
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-22
---
# QA: semáforo PR-2, o `--rodada` vencido sem a vez sai 4

- ci: 245b4274e3dd5ae6a607b07fb9d20ce8853dab32 verde

`gh pr checks 1654` no head: todos verdes (suíte 10 partes, instalação, mutação das duas specs do diff, catraca, teto de pulados), fora `bateria (espera parecer)`, pendente por falta de parecer. O run 50981967675 é do sha 245b4274e.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| C3 fila cheia sabida; ataques (b) e (c) | `FilaCheiaSabida.test_fila_cheia_rodada_vencida_sai_sem_vez` | 3 clientes com a dona viva e o prazo de 1 s: nenhum começa a rodada | passou; vermelho na base |
| C4 mutante sob carga; ataque (d) | `FilaCheiaSabida.test_fila_cheia_mutante_acima_do_teto_recusa` | carga 40 acima do teto: rc 2, "Nada foi executado", o teste da spec não roda | passou; vermelho na base |
| ataque (e) sandbox | `ContratoDaRodada.test_sandbox_sai_saida_sandbox_e_nao_sem_vez` | pasta da máquina não grava sai 3, nunca 4 | passou; passa na base (guarda de regressão) |
| ataque (c) só o módulo chama | `ContratoDaRodada.test_so_o_modulo_chama_o_rodada` | nenhum outro arquivo lê o rc do `--rodada` | passou; passa na base (guarda estrutural) |
| C1 e C2 | `SemaforoSobCarga` (2 testes) | exclusão e vivacidade | passou; inalterados |
| Mapa | `test_testes_tocados` (247 testes) | o mapa de `bin/forge-mutante` e de `hooks/pesado.py` inclui `test_semaforo_carga` | passou |

## 1. Vermelho antes do verde
Comando: `bin/forge-testes --vermelho b673bde27 --modulos test_semaforo_carga` (após `git fetch origin develop`):

```
vermelho: base=b673bde27d1e head=245b4274e3dd módulos=test_semaforo_carga (restrito por --modulos)
revertidos à base: bin/forge-testes, changelog.d/v049-semaforo-sem-vez-rodada.md, hooks/pesado.py
tests.test_semaforo_carga.ContratoDaRodada.test_sandbox_sai_saida_sandbox_e_nao_sem_vez · H=ok · B=ok · não prova (passa na base)
tests.test_semaforo_carga.ContratoDaRodada.test_so_o_modulo_chama_o_rodada · H=ok · B=ok · não prova (passa na base)
tests.test_semaforo_carga.FilaCheiaSabida.test_fila_cheia_mutante_acima_do_teto_recusa · H=ok · B=falha · prova (asserção)
tests.test_semaforo_carga.FilaCheiaSabida.test_fila_cheia_rodada_vencida_sai_sem_vez · H=ok · B=falha · prova (asserção)
tests.test_semaforo_carga.SemaforoSobCarga.test_exclusao_nenhuma_rodada_fora_da_vez · H=ok · B=ok · não prova (passa na base)
tests.test_semaforo_carga.SemaforoSobCarga.test_vivacidade_todos_pegam_a_vez_dentro_do_teto · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=4; prova (asserção)=2
```
C3 e C4 provam: caem na base e passam no head, por asserção. Os 4 que passam na base são guardas de regressão e não de correção: C1 e C2 já existiam, e (e) e (c) protegem o que não deve mudar (o rc 3 do sandbox, o módulo como único cliente).

## 2. Ataques (c) e (e)
Os dois têm teste (tabela). Não é teste vazio: o (e) roda o hook real com `FORGE_MAQUINA` apontando para dentro de um arquivo e confere rc 3 e a causa no stderr. O (c) varre `bin`, `.githooks` e `scripts` e exige só `bin/forge_semaforo.py` como chamador do `--rodada`, com guarda de mínimo (2 clientes).

## 3. Mutantes
- `forge-mutante --cobertura --base b673bde27`: `hooks/pesado.py:547` (o `if RODADA` do aviso) e `hooks/pesado.py:584` (o gate do contrato) estão cobertas pela spec `tests/mutantes/v049-semaforo-sem-vez-rodada.json`, mais "spec editada" do `tests/mutantes/v048-pesado-fila-real.json`. Nenhuma condição Python mudada fica sem mutante.
- A saída sem a vez, o prazo vencido com rc 4 em vez de 3, o aviso no stderr e o rc do sandbox têm mutante cada; o mutante do sandbox da spec v048 foi realinhado ao novo trecho.
- Evidência de que morrem: job do CI no mesmo sha 245b4274e, `mutação (specs do diff) (tests/mutantes/v049-semaforo-sem-vez-rodada.json)` pass (39 s) e `(tests/mutantes/v048-pesado-fila-real.json)` pass (54 s). Não rerrodei os mutantes à mão.

## 4. Mapa de `bin/forge-testes` e `tests/test_testes_tocados.py`
Coerentes: o `test_semaforo_carga` entra nas duas regras do mapa (`bin/forge-mutante`, `hooks/pesado.py`), e os dois testes que listam o mapa (`test_forge_mutante_tem_regra_no_mapa…` e `test_arquivo_mapeado_renomeado…`) citam o módulo, na ordem alfabética que o planejador devolve. `python3 -I -m unittest discover -s tests -p test_testes_tocados.py`: 247 testes, OK (skipped=1; o pulo já existia).

## Janela de carga (cgroup, sem `cpu.pressure`: PSI desligado)
Início da rodada: `cpu.stat` usage_usec 103716488446. Fim: usage_usec 103721766132 (Δ ≈ 5,3 s de CPU), nr_throttled 122369, throttled_usec 8220755907 no fim. O vermelho rodou 32 s no total, abaixo do prazo, sem estouro de teto.

## Observações sem bloqueio
O (c) não tem mutante que o mate; é guarda estrutural de leitura de arquivo, aceita sem mutante porque não decide por condição de produção (a cobertura não a lista).
