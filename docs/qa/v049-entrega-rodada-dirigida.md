---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-rodada-dirigida
commit: 32f94b835ca4a3cd4dd820f197fae8699a6b6a4d
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-07
---
# QA: v049 (PR 1288, E1.781: entrega recusa log de rodada dirigida com mutante `fora do diff:`; E1.784)

- ci: 32f94b835ca4a3cd4dd820f197fae8699a6b6a4d verde

CI: `gh pr checks 1288` no head: as 10 partes da suíte, `bateria (passos)`, `(python 3.14)`, `(verificações longas)`, `(pareceres)`, `(suíte verde, falta parecer)`, `teto de pulados`, `instalação`, `catraca (conferência)` e `árvore já provada na develop` em pass; `bateria`, `bateria (espera parecer)`, `catraca` e `catraca (espera rótulo)` esperam parecer e rótulo (fora do critério, PARECER-LE-O-CI). Os `skipping` são de push na develop.

Diff (083fb382..32f94b83): `bin/forge-check` (`RODADA_DIRIGIDA_PARCIAL` e 1 guarda em `motivo_da_mutacao`), 1 teste, spec ERD-M1, fragmento de changelog.

## Critério → teste → resultado

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Log com `fora do diff:` (sonda S2) é recusado pela entrega com o motivo exato | `test_base_num_commit_da_branch_deixa_o_sobrevivente_fora_e_a_entrega_recusa` | spec com 2 mutantes, `--base` depois da spec; rc=0 da rodada dirigida e rc=1 da spec inteira | passa no head; cai na base (asserção) |
| Linhas `isenta fora do diff ·` e `testes fora dos módulos do diff:` não viram recusa | regex `^fora do diff: ` ancorada no começo da linha, conferida à mão nas 3 formas (só `fora do diff: <id> · <arq>` casa); os 197 testes dos módulos `test_forge_mutante*` passam | começo de linha | passa |

## Provas
Vermelho (`FORGE_SUITE_PROCS=1 bin/forge-testes --vermelho 083fb382 --modulos test_forge_mutante_log_branch`, cópia do QA em `32f94b83`):
```
vermelho: base=083fb382f5fe head=32f94b835ca4 módulos=test_forge_mutante_log_branch (restrito por --modulos)
revertidos à base: bin/forge-check, changelog.d/v049-entrega-rodada-dirigida.md
test_base_num_commit_da_branch_deixa_o_sobrevivente_fora_e_a_entrega_recusa · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=10; prova (asserção)=1
```
Mutante: `bin/forge-mutante` recusou pela carga (load1/nproc 1.00 acima do teto 0.75, nada executado); ERD-M1 aplicado à mão (`if re.search(RODADA_DIRIGIDA_PARCIAL, texto):` → `if False:`): o teste do ERD-M1 falha (failures=1, morreu); no head limpo passa. A spec tem 1 mutante para 1 linha de guarda mudada. Árvore restaurada (`git status` limpo).
