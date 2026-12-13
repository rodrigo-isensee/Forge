---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-repo-no-parecer-delta
commit: 4b6c68d5ab4fda05f2271be5ca4849190e086d16
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-13
---
# QA: v049 (resolver_repo, F-2 parte 1, PR 1437)

Etapa E1.1865, brief v049-qa-engineer-428, head 4b6c68d5, base 4c23d947. Primeira rodada, passada única (`R-QA`). Antes de começar: `gh pr view 1437 --json headRefOid` deu 5bf15f54; `git diff 4b6c68d5 5bf15f54` traz só `docs/reviews/v049-repo-no-parecer-delta.md` (parecer do review), então não há código novo.

- ci: 4b6c68d5ab4fda05f2271be5ca4849190e086d16 verde

CI do head 4b6c68d5 (check-runs): 10 partes da suíte (python 3.12), teto de pulados, `bateria (python 3.14)`, verificações longas, passos, pareceres, instalação, catraca e conferência, todos `success`. A prova completa é o CI (decisão do dono de 13/12 15:56); não rodei a suíte local.

Contagem: 0 críticos, 0 altos, 0 médios, 0 baixos.

## Achados

## Critério → teste → resultado
| Critério (decisão do dono, F-2 opção 1) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Linha `Repositório de código: <caminho>` lida (absoluto, `~`, item de lista) | `RepoDeclarado.*` | começo de linha; `~` | passou |
| `--repo` vence a linha | `test_repo_vence_a_linha_do_pedido` | precedência | passou |
| Sem dado: `não medido`, sem usar o diretório atual | `NaoMedido.*` | vazio; linha citada no meio do texto não conta | passou |
| Relativo, pedido ilegível, linhas divergentes: rc 2 | `Recusas.*` | caminho relativo; divergência | passou |
| Não é repositório git: rc 3 (com `GIT_DIR` herdado e sem git no PATH) | `Recusas.*`, `Linha.test_repo_que_nao_e_git_sai_3_com_mensagem` | ambiente herdado | passou |
| Linha de comando: rc 0 e saída | `Linha.*` | saída e rc | passou |

## Vermelho antes do verde
`bin/forge-testes --vermelho 4c23d9470906602dbf9c54aff9fb41948ff64be6 --modulos test_forge_repo_codigo` (cópia do head 5bf15f54, mesmo código do 4b6c68d5): `base=4c23d9470906 head=5bf15f54f1b1`; reverteu `bin/forge_repo_codigo.py`; contagem: `não prova (passa na base)=17; prova (asserção)=3`. O resultado por teste é estranho, porque `bin/forge_repo_codigo.py` não existe na base e o módulo de teste não carrega sem ele. Conferi à mão numa cópia em `$TMPDIR`: sem o arquivo, `python3 -m unittest tests.test_forge_repo_codigo` dá `Ran 1 test ... FAILED (errors=1)` (ImportError na carga); com o head, `Ran 20 tests ... OK`. Vermelho na base, verde no head: aceito. A classificação por teste da ferramenta fica como observação (Melhoria vista no relatório).

## Mutação
`bin/forge-mutante tests/mutantes/v049-repo-codigo.json tests/mutantes/v049-repo-codigo-2.json` em 4b6c68d5ab4f: RC1 a RC13, todos `morreu`, nenhum sobrevivente. `bin/forge-mutante --cobertura --base 4c23d9470906`: nenhuma condição mudada sem mutante (as 5 linhas saem `declarado, não provado`, já provado pela rodada acima).

## Bordas e achado do review
O A1 do review (repositório bare sem teste) é recomendado dele e não bloqueia; a sonda do review deu rc 3. Subpasta de repositório devolve a raiz (teste próprio). Acessibilidade e E2E não se aplicam (ferramenta de linha de comando).

## Parecer
Aprovado no head 4b6c68d5: 0 bloqueantes, CI do head verde, vermelho provado e 13 mutantes mortos.
