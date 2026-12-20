---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-conformidade-forma-rc
commit: 20afb4ca5eccd61cd7466f272db5a194e1d5dcec
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-20
---
# QA: v049 conformidade, forma F-rc (PR 1621, E1.3094)

- ci: 20afb4ca5eccd61cd7466f272db5a194e1d5dcec verde

`gh pr checks 1621` no head 20afb4ca (igual ao head do PR): verde a suíte 10/10 (python 3.12), `bateria (passos)`, `(pareceres)`, `(python 3.14)`, `(verificações longas)`, instalação, teto de pulados, `mutação (specs do diff)` das 4 specs, `mutação (lista das specs)` e `catraca (conferência)`. Fora do que se confere: `catraca` (falha de 4s, espera o rótulo do dono), `bateria (espera parecer)` e `catraca (espera rótulo)`.

## Escopo
Diff `4b9cdc02..20afb4ca`: `hooks/conformidade.py` (+63: `rc_so_impresso` e o desvio em `Guarda`, regex compiladas no uso pelo E1.3101), 2 fixtures renomeadas de `-bloqueia` para `-libera`, 4 specs de mutantes, `tests/test_hooks_conformidade_formas.py` (56 casos dos dois lados) e o fragmento de changelog. Obrigação: só a forma `echo`/`printf` depois da ação abre o `$?`; os S1 a S11 e as regras da linha (`R-CONFORMIDADE`) seguem recusados.

## Afrouxamento
Há afrouxamento real e declarado: `[afrouxa-regra: R-CONFORMIDADE]` no fragmento e no título. Alcance medido: a linha `git push origin <branch>; echo rc=$?` (e `printf`, com `tail`, `head`, `cat` depois) passa; `$?` em condição, `exit`, `return`, argumento de ação, destino de redirecionamento, `printf -v`, linha com `alias`, `enable`, `shopt`, `IFS`, função ou comentário segue recusado. As 2 fixtures mudadas de recusa para liberação são a própria forma (E1.3092). O aceite é do dono (rótulo).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Forma F-rc passa (casos 1 a 7, 53 a 56) | `FormaImpressaPassa` (3 testes), `FormaPelaFuncao.test_forma_aceita`, 2 fixtures `-libera` | `$?` impresso só depois da ação; outro papel na própria branch | passou |
| `$?` que decide ou vai na ação recusa (8 a 17, 31, 32, 45 a 52, 54) | `RcQueDecideRecusa` (6 testes), `FormaPelaFuncao.test_fora_da_forma` | condição, `exit`, destino, `printf -v`, curinga, lançador, alias, IFS, `#` | passou |
| A1: linha conferida de novo sem o `$?` (S1 a S7, 44) | `ConstrucaoDepoisDoRcRecusa` | construção depois do `$?` | passou |
| Regras da linha seguem (18 a 30, 33 a 42) | `RegrasDaLinhaSeguem` (4 testes) | push a integração, força, hooks, escrita protegida, papel errado, reavaliação | passou |
| Custo do corpus no teto (E1.3101) | `tests/test_hooks_volta_corpus.py` na suíte do CI | teto 7181720 passos | passou (CI) |

## Vermelho antes do verde
`bin/forge-testes --vermelho 4b9cdc023 --modulos test_hooks_conformidade_formas`, fim da saída:
`vermelho: base=4b9cdc023db8 head=20afb4ca5ecc módulos=test_hooks_conformidade_formas (restrito por --modulos)`
`contagem: não prova (passa na base)=12; prova (API ausente)=2; prova (asserção)=2`
Provam: `test_forma_do_cartao_e_variantes_passam` e `test_outro_papel_que_envia_a_propria_branch_passa` (asserção) e os 2 de `FormaPelaFuncao` (API ausente). Os 12 que passam na base são as guardas de não afrouxar (recusa já vigente) e o legítimo de hoje, de propósito; nenhum cai no head.

## Mutantes
`bin/forge-mutante --cobertura --base 4b9cdc023`: toda linha de guarda do diff coberta (M1 a M25); a única isenta é `conformidade.py:2865`, com justificativa de equivalência que confere (a reconferência devolve o mesmo achado e o `$?` de nível interno é recusado no nível 0). Rodada local das 4 specs no head 20afb4ca (o semáforo saiu 3 no sandbox, a máquina tinha folga: carga 0.00, 11.6 GB livres): M1 a M25 `morreu`, nenhum sobrevivente (M5, M6 e M18 morreram por erro do teste declarado com o controle verde, o que vale como morte). O job `mutação (specs do diff)` do CI confere no mesmo sha.

## Sondas à mão
Fora da lista: `echo rc=$? | head -n 1` e `| cat -n` passam (leitura pura, esperado); `echo rc=$? | tee x`, `| tail -f /dev/null`, `| head --pid=1`, `cat $?` e `echo $(($?+1))` recusados; `echo rc=$? > out.txt` passa a forma, e a escrita segue sob a regra da linha sem o `$?`. Sem defeito.

## Janela de carga
`/sys/fs/cgroup/cpu.pressure` não existe (PSI desligado); `cpu.stat` do cgroup lido no início, `usage_usec 72869790861`, e a rodada local de 35 s do vermelho e dos mutantes correu com a máquina em load1/nproc 0.00. A suíte inteira é a do CI, não a local.
