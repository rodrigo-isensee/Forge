---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-suite-procs-cgroup
commit: 819a8d2dd5a588fae9baaf03c294e9ff358b7413
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049-suite-procs-cgroup (E1.321, rodada 2)

Revalidação do delta 4000ec6a..819a8d2d (voltas 1 e 2 da E1.305). A rodada 1 (reprovada pelo A1: o ramo do cgroup vencia a carga alta) está no histórico da branch.

- ci: 819a8d2dd5a588fae9baaf03c294e9ff358b7413 verde

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| carga alta limita N a 2 também com folga de cgroup (A1: load 20 de 16 núcleos, folga 13 GB) | Logica.test_cgroup_com_carga_alta_nao_passa_de_dois | cruzamento carga alta x folga | falha no 4000ec6a (asserção), passa no 819a8d2d |
| folga menor que o teto (5 GB, carga alta) ainda vale 1 | idem | folga abaixo do teto | passa |
| sem carga alta, a folga limita como antes (3) | idem | sem carga alta | passa |
| cgroup apertado, folga larga, None, variável manda (rodada 1) | Logica.test_cgroup_apertado_cai_para_um_processo | folga, None, prioridade da variável | passa |

## Provas
- vermelho: bin/forge-testes --vermelho 4000ec6aa84690185f2229bcf9e7977b80bfef5b --modulos test_suite_paralela deu "vermelho: base=4000ec6aa846 head=819a8d2dd5a5"; contagem: não prova (passa na base)=76; prova (asserção)=1 (o teste do cruzamento).
- mutantes da spec, um por vez (FORGE_SUITE_PROCS=1): M2 · morreu · scripts/suite-paralela.py:288; M3 · morreu · :285; M4 · morreu · :290; M5 · morreu · :284.
- cobertura: bin/forge-mutante --cobertura --base 4000ec6a: M3, M2, M4 cobertas nas linhas 285, 288, 290; a isenta da :287(base) aceita: a condição `if carga_alta(...)` virou a atribuição da :284, que M5 troca por False e morre; os dois usos de `alta` têm M3 e M4. Nenhum ramo sem prova.
- afetados: python3 -m unittest tests.test_suite_paralela.Logica, 10 testes, OK, em 819a8d2d. O commit depois dele (28e2ef72) só mexe em docs/reviews/.
