---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-g2-r4-origin-git-lido
commit: d604e1614213f1b0d3fe7029fdba6237267eb329
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049-g2-r4-origin-git-lido

- ci: d604e1614213f1b0d3fe7029fdba6237267eb329 verde
  `gh api .../commits/d604e161.../check-runs`: tudo success fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam parecer e rótulo; o commit seguinte (08da4a25) só traz o parecer do tech-lead.

Escopo: `repositorio_do_remoto` em `bin/forge_pareceres.py` passa a ler o `origin` por `git_lido` (sem `GIT_*` herdado, sem hooks, fsmonitor e `ext::` da cópia). Pedido de controle (G2 R4, M1.4 e M18.1); sem especificação de UX nem contrato de API; sem critério `CA-n`, o teste responde à regra M1.4/M18.1 do plano do G2.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| M1.4/M18.1: `GIT_CONFIG_*` no ambiente não muda a tupla do `origin` | `RemotoDoPr.test_c23_origin_por_git_config_no_ambiente_ignorado` (2 subtestes: URL trocada e `insteadOf`) | ambiente hostil herdado | passou; cai na base |
| `origin` em https e ssh seguem aceitos | `RemotoDoPr.test_formas_do_remoto_que_valem` (existente) | formas aceitas | passou |
| sem `origin` ou forma fora de https e ssh: mensagem de hoje | `RemotoDoPr.test_c23_sem_origin_ou_origin_fora_das_formas` (existente) | vazio | passou |
| `GIT_DIR` e `GIT_CONFIG_GLOBAL` no ambiente não mudam a tupla | sonda manual, abaixo | ambiente hostil | passou |

## Cenários e resultado real
Vermelho antes do verde (`forge-testes --vermelho 086cb87f --modulos test_forge_pareceres`, rodado por mim):

```
vermelho: base=086cb87ff25d head=d604e1614213 módulos=test_forge_pareceres (restrito por --modulos)
tests.test_forge_pareceres.RemotoDoPr.test_c23_origin_por_git_config_no_ambiente_ignorado · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=178; prova (asserção)=1
```
Saída 0: o teste novo prova e nenhum cai no head.

Afetados no head: `python3 -m unittest tests.test_forge_pareceres` → `Ran 179 tests ... OK`.

Sondas à mão (cópia de revisão, `python3 -I`):
- `origin` ssh `git@github.com:Dono/Repo.git` → `('github.com', 'dono', 'repo')`.
- Mesma cópia com `GIT_DIR` apontando outro repositório (origin `x/y`) e `GIT_CONFIG_GLOBAL` com `insteadOf` para `x/y` → continua `('github.com', 'dono', 'repo')`.
- Cópia sem `origin` e `GIT_DIR` apontado a ela → `Recusa: o `origin` da cópia não é um repositório lido (https ou ssh); publicar pede o remoto do PR (M18.1)`.

Mutantes: não rodados nesta máquina; o M1 de `tests/mutantes/v049-g2-r4-origin-git-lido.json` fica para o CI diário. A lista tem uma linha de guarda mudada no diff (a leitura do `origin`) e um mutante para ela.

Oráculo e casos de abuso de segurança: n/a (pedido sem oráculo declarado neste brief).
