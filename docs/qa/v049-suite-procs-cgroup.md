---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-suite-procs-cgroup
commit: 4000ec6aa84690185f2229bcf9e7977b80bfef5b
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049-suite-procs-cgroup (E1.311)

- ci: 4000ec6aa84690185f2229bcf9e7977b80bfef5b verde (check-runs do sha: bateria (passos), (python 3.14), (verificações longas), (pareceres), catraca, catraca (conferência), instalação, teto de pulados e as partes da suíte, todos success)

## Achados

- A1 (bloqueante) scripts/suite-paralela.py:284 · o ramo do cgroup vence a carga alta: com load 20 de 16 núcleos e folga 13 GB devolve 3 processos, e sem cgroup devolveria 2; sob carga N sobe. Carga alta antes, ou o mínimo dos dois. Sem teste do cruzamento

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| cgroup apertado (limite 12 GB, uso 9 GB, folga 3) cai para 1 | Logica.test_cgroup_apertado_cai_para_um_processo | folga abaixo de 4 GB por processo | passa no head; vermelho na base (erro) |
| folga larga (20 GB) mantém 4 | idem | folga alta | passa |
| sem cgroup (None) igual ao atual | idem | None | passa |
| FORGE_SUITE_PROCS manda sobre a folga | idem | prioridade da variável | passa |
| carga alta segue limitando N a 2 com cgroup | nenhum | carga alta x folga de 8 a 16 GB | sem teste; defeito reproduzido (A1) |

## Provas
- vermelho: bin/forge-testes --vermelho ba53eebf460fcf7f3a3161af882e316b224a05e1 --modulos test_suite_paralela deu "vermelho: base=ba53eebf460f head=4000ec6aa846"; "test_cgroup_apertado_cai_para_um_processo · H=ok · B=erro · prova (exceção)"; contagem: não prova=75, prova (exceção)=1.
- mutante da spec: bin/forge-mutante tests/mutantes/v049-suite-procs-cgroup.json deu "M1 · morreu · scripts/suite-paralela.py:284". É a única linha de guarda nova; o cruzamento com a carga alta não tem mutante nem teste.
- A1 reproduzido: numero_de_processos({},16,20.0,46.0,46.0,13.0) devolve (3, 'folga do cgroup ...'); com None devolve (2, 'carga alta ...').
- afetados: python3 -m unittest tests.test_suite_paralela.Logica, 9 testes, OK (FORGE_SUITE_PROCS=1).
