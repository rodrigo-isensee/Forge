---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-ci-apt-so-ubuntu
commit: bd53cb5d8688e169dacb6f9767495c984704c5a2
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-12
---
# QA: v049-ci-apt-so-ubuntu (PR 1422, E1.1686)

- ci: bd53cb5d8688e169dacb6f9767495c984704c5a2 verde

Diff testado (base 13b03f58): `.github/workflows/ci.yml` (o `apt-get update` do passo do uutils, nas duas ocorrências, lê só `ubuntu.sources`, com `sourceparts=/dev/null`), `tests/test_ci_workflow.py` (classe `AptDoUutilsSoUbuntu`) e o fragmento do changelog. Toca controle (ci.yml); o rótulo `afrouxa-regra` é do dono, e não há afrouxamento real: o `set -euo pipefail` segue, o update que falha ainda reprova o passo e a instalação dos pacotes e as conferências do `env -a` ficam.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| update lê só as fontes do Ubuntu | test_update_le_so_as_fontes_do_ubuntu | os dois `-o` no argv | passou; cai na base |
| duas ocorrências (suíte e instalação) | test_duas_ocorrencias, test_a2 | job só com a correção | passou |
| falha do update reprova o passo | test_a1 (executa o `run` com `sudo` e `apt-get` falsos, update rc=100) | sem tolerância à falha; a instalação não roda | passou |
| nenhum repositório novo nem URL | test_a3 | fonte de terceiros | passou |
| pacotes e conferências do env mantidos | test_a4 | chamada única de instalação, `env -a` e `--version` | passou |

## Cenários e resultado real
- Classe `AptDoUutilsSoUbuntu`: 6 testes, OK.
- Vermelho (`bin/forge-testes --vermelho 13b03f587eb3deef931fe5ad17982d1e9f527acd --modulos test_ci_workflow`), rc=0: `vermelho: base=13b03f587eb3 head=bd53cb5d8688 módulos=test_ci_workflow (restrito por --modulos)`; `test_update_le_so_as_fontes_do_ubuntu · H=ok · B=falha · prova (asserção)`; nenhum teste cai no head. Os outros cinco da classe passam na base por guardarem o que já valia (A1 a A4), o esperado.
- Mutação à mão no `ci.yml` (cópia restaurada, árvore limpa): tirar o `sourceparts` (2 falhas), pôr `|| true` no update da 2ª ocorrência (3 falhas), trocar o nome do arquivo de fontes (3 falhas). Todos mortos.
- CI do head (`gh pr checks 1422`): tudo concluído e verde (suíte 1 a 10, python 3.14, pareceres, passos, verificações longas, teto de pulados), fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo. Sem E2E de navegador nem acessibilidade: a mudança é só de workflow.
- Limite: a prova do 403 real do runner só acontece no CI; o teste executa o `run` com falsos.
- Carga: não aplicável (sem velocidade nem E2E).
