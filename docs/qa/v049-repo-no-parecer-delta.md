---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-repo-no-parecer-delta
commit: d196dde9606373b82245b9add243c3b76b449a0a
parecer: aprovado
escopo: incremental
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

## Revalidação no delta f883c8a0..d196dde9 (E1.1891, brief v049-qa-engineer-435)
Antes de começar: `gh pr view 1437 --json headRefOid` deu d196dde9606373b82245b9add243c3b76b449a0a (o head do brief); sem código novo depois dele. O delta traz `bin/forge_repo_codigo.py` (função `fora_de_cerca`, `LINHA` com recuo de até 3 espaços, `CERCA`), os testes novos, o mutante RC1 reancorado e a spec `v049-repo-codigo-3.json` (RC14 a RC20). O delta fecha o A1 da segurança (sondas S1 e S2: linha em bloco de código declarava o repositório).

- ci: d196dde9606373b82245b9add243c3b76b449a0a verde

`gh pr checks 1437` no head d196dde9: 10 partes da suíte (python 3.12), teto de pulados, `bateria (python 3.14)`, verificações longas, passos, pareceres, instalação, árvore já provada, catraca e conferência, todos `pass`; `bateria (suíte verde, falta parecer)` também `pass`. A prova completa é o CI (decisão do dono de 13/12 15:56); sem suíte local.

Contagem: 0 críticos, 0 altos, 0 médios, 0 baixos.

| Critério do delta | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Linha em bloco cercado não declara | `NaoMedido.test_linha_em_bloco_cercado_nao_conta` | cerca de crases | passou |
| Linha com 4 espaços não declara; 3 espaços vale | `test_linha_com_4_espacos_de_recuo_nao_conta`, `DepoisDaCerca.test_linha_com_3_espacos_de_recuo_vale` | recuo 3 e 4 | passou |
| Cerca de til sem fechamento vai ao fim do texto | `test_cerca_de_til_sem_fechamento_vai_ate_o_fim` | sem fechamento | passou |
| Cerca menor ou com texto depois não fecha | `test_cerca_menor_nao_fecha_a_cerca`, `test_cerca_com_texto_depois_nao_fecha_a_cerca` | tamanho; sufixo | passou |
| Linha depois da cerca fechada vale | `DepoisDaCerca.test_linha_depois_da_cerca_fechada_vale` | sem sobrebloqueio | passou |
| Bare recusa com rc 3 (recomendado A1 do review) | `Recusas.test_repositorio_bare_da_rc_3` | repositório bare | passou |

Vermelho antes do verde, `bin/forge-testes --vermelho f883c8a0 --modulos test_forge_repo_codigo` (saída 0): `base=f883c8a07ffe head=d196dde96063 módulos=test_forge_repo_codigo (restrito por --modulos)`, reverteu `bin/forge_repo_codigo.py` e o fragmento de changelog; `prova (asserção)=5` (cerca_com_texto_depois, cerca_de_til, cerca_menor, 4_espacos, bloco_cercado), `não prova (passa na base)=23`. Os dois testes de `DepoisDaCerca` e o do bare passam na base por desenho: guardam o contrário (não bloquear em excesso) e o bare já recusava.

Mutação: `bin/forge-mutante` recusou por carga (`load1/nproc 1.00` acima do teto 0.75, semáforo indisponível no sandbox; nada executado), então rodei à mão (`PYTHONDONTWRITEBYTECODE=1`), cada mutante numa cópia de d196dde9 com o teste declarado, âncora `de` única: RC14 a RC20 `morreu` (7 de 7); RC1 a RC8 (spec principal, RC1 reancorado) `morreu`. Nenhum sobrevivente. A tentativa com `--base f883c8a0` imprimiu `base=f883c8a07ffe919e4f1c9fe09c76a0bbf574260b` mas também não executou (mesma recusa por carga). Cada linha de guarda mudada tem mutante: recuo (RC14), cerca (RC15, RC16, RC20), fechamento igual ou maior (RC18), sem texto depois (RC19), saída da cerca (RC17).

## Parecer da revalidação
Aprovado no head d196dde9: 0 bloqueantes, CI do head verde, 5 testes vermelhos na base e verdes no head, RC14 a RC20 mortos.
