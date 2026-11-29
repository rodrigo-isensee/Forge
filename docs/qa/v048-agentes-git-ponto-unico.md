---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-agentes-git-ponto-unico
commit: b4af760c61124d9939ffb9a4c78a3a52f5df1e7f
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 GIT-FORA-DO-PONTO-UNICO no GitEmLote (E14.446, PR 1025, 1ª rodada, head b4af760c)

Diff de 1e2ac345 a b4af760c: `hooks/agentes.py` (o Popen do cat-file em lote passa a usar `fc.GIT_NEUTRO` e `fc.GIT_SEM_TRANSPORTE`), `tests/test_hook_agentes_git.py` (novo), `tests/mutantes/v048-agentes-git-ponto-unico.json` (M1) e o fragmento de changelog. O teste novo falha na base e M1 morre. Reprovo por dois motivos: a linha `*self.fc.GIT_NEUTRO` é guarda mudada sem mutante (M2, escrito por mim, sobreviveu) e o check `catraca (conferência)` do head está vermelho. Não gravo a linha de CI verde: o CI do head não está todo verde.

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| GIT-FORA-DO-PONTO-UNICO: objeto ausente em clone parcial não roda o `uploadpack` da pasta | `LoteSemTransporte.test_objeto_ausente_no_clone_parcial_nao_roda_o_uploadpack_da_pasta` | objeto ausente com promisor e `uploadpack` armado | passa; falha na base (asserção) |
| Objeto presente segue respondido | `LoteSemTransporte.test_objeto_presente_segue_respondido` | objeto presente no mesmo clone parcial | passa; passa também na base (regressão, não prova a correção) |
| `GIT_NEUTRO` no comando do lote | nenhum | n/a | sem teste (A1) |

## Execução
- `bin/forge-testes --vermelho 1e2ac34505f7 --modulos test_hook_agentes_git`: `vermelho: base=1e2ac34505f7 head=b4af760c6112`; revertidos à base: `hooks/agentes.py`, `changelog.d/...`; `test_objeto_ausente_...` H=ok B=falha · prova (asserção); `test_objeto_presente_...` H=ok B=ok · não prova (passa na base); contagem: prova=1, não prova=1; saída 0.
- `bin/forge-mutante tests/mutantes/v048-agentes-git-ponto-unico.json`: `M1 · morreu · hooks/agentes.py:1125`.
- Mutante meu (M2, tirar `*self.fc.GIT_NEUTRO` do comando): `M2 · sobreviveu · hooks/agentes.py:1126`. Para `cat-file --batch-check` as três opções de `GIT_NEUTRO` (fsmonitor, hooksPath, showSignature) não mudam o resultado observável; o autor pode declarar M2 como `equivalente` com essa justificativa, que eu aceito, ou escrever o teste.
- `bin/forge-mutante --cobertura --base 1e2ac345...`: só imprimiu a linha `base=... mb=... rev=...`, sem condição listada (a checagem lê condição Python; a mudança aqui é argumento de chamada).
- `python3 -m unittest tests.test_hook_agentes_git tests.test_hooks_agentes_autor tests.test_agentes_clone tests.test_agentes_interrompidos`: Ran 76 tests, OK.
- CI do head (`gh pr checks 1025`): suíte 3.12 partes 1 a 5 pass, bateria (pareceres/passos/python 3.14/verificações longas) pass, instalação pass; `teto de pulados (python 3.12)` pending na última leitura; `catraca (conferência)` fail: o corpo do PR não tem as seções "Projeto de origem" e "Como medir" (R-CONTRIB, mínimo de 20 caracteres). O check `catraca` falha em cascata (esse e `bateria (pareceres)` são exceção do brief; a conferência não é).

## Achados
- A1 (bloqueante) hooks/agentes.py:1126 · `*self.fc.GIT_NEUTRO` é linha de guarda mudada sem mutante; removê-la deixa todos os testes verdes (M2 sobreviveu). Declarar M2 como equivalente com justificativa, ou testar.
- A2 (bloqueante) .github/pull_request_template.md:1 · corpo do PR 1025: `catraca (conferência)` vermelho: preencher "## Projeto de origem" e "## Como medir" no corpo do PR; depois confirmar `teto de pulados` verde no head.
