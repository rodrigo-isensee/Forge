---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-vagas-disparados
commit: 068cad8f7c57669f11cf392fb822cc8c73e1e779
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-11
---
# QA: v049 vagas-disparados (PR 1407, H1 das vagas cheias, E1.1568)

Base: o desenho `docs/arquitetura/v049-vagas-cheias-cortes.md` seção 3 (T1 a T13, ataques 1 a 10). Sem critério `CA-n` de UX: a obrigação é o critério de parada do desenho (o brief em voo ou já fechado sair como pronto, ou a leitura em dúvida virar lista parcial). Só `bin/forge_disparados.py` é código; não toca `forge-check`, hooks, catraca nem workflows.

## Volta 2 (delta 4d4aacc2..068cad8f)
Delta: `bin/forge_disparados.py` (guarda `e_clone_do_forge` na linha 49, antes do `arquivo_de_estado`), `tests/test_forge_disparados.py` (classe `Projeto`: S1 e T12 de projeto), `tests/mutantes/v049-vagas-disparados-2.json` (M9); o resto é docs. Não toca hooks nem workflows. O A1 da volta 1 está resolvido: raiz de projeto dá `None` sem rodar git; o bug `v049-vagas-disparados-projeto-git-falho` foi fechado.

## CI
- ci: 068cad8f7c57669f11cf392fb822cc8c73e1e779 verde

`gh pr checks 1407` no head 068cad8f (headRefOid conferido): suíte partes 1 a 10, instalação, verificações longas, pareceres, passos, teto de pulados e `catraca (conferência)` verdes; fora do exigido pelo parecer, só `bateria (espera parecer)` pendente.

## Provas da volta
- `python3 -B -m unittest tests.test_forge_disparados`: `Ran 19 tests ... OK`.
- `bin/forge-testes --vermelho 4d4aacc2 --modulos tests.test_forge_disparados`: `Projeto.test_s1_worktree_de_projeto_com_git_falho_da_none · H=ok · B=falha · prova (asserção)` e `Projeto.test_t12_projeto_sem_subprocesso_nem_socket_da_none · H=ok · B=falha · prova (asserção)`; `contagem: não prova (passa na base)=17; prova (asserção)=2` (os 17 já eram verdes na base, esperado).
- `bin/forge-mutante --cobertura --base 4d4aacc2`: `base=4d4aacc27500925a10f072bf95f709bab58eaa93 ... rev=068cad8f7c57669f11cf392fb822cc8c73e1e779` e `coberta · bin/forge_disparados.py:49 · tests/mutantes/v049-vagas-disparados-2.json:M9 · declarado, não provado`.
- `bin/forge-mutante` da spec -2 não rodou: semáforo da máquina acima do teto (load1/nproc 1.00, teto 0.75). Prova à mão do M9 (cópia do HEAD, `if False: return None` no lugar da guarda): `FAILED (failures=2)`, caem `test_s1_...` e `test_t12_projeto_...`; sem a mutação, 19 OK. M1 a M8 seguem como na volta 1 (código deles intocado).

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Em voo sai (T1) | `test_t1_registro_em_voo_sai_como_disparado` | n/a | passou |
| Reselo com hash novo (ataque 3, T2) | `test_t2_reselo_...` | mesmo caminho, hash distinto | passou |
| Vencido conta (T3) | `test_t3_registro_vencido_ainda_conta` | `desde: 0` | passou |
| Interrompido fora (ataque 7, T4) | `test_t4_interrompido_fica_fora` | `interrompidos` | passou |
| Registro forjado (ataque 2, T5) | `test_t5_registro_forjado_fica_fora` | `..`, absoluto, controle, hash de 63 | passou |
| Lixo no registro (ataque 4, T6) | `test_t6_lixo_...`, `test_t6_desde_nao_numerico_nao_derruba` | item não objeto, `briefs` não lista, `desde` texto | passou |
| Fechados (ataque 5, T7) | 3 testes `test_t7_*` | `Cobre:` parcial, vazio | passou |
| Estado ilegível (ataque 1, T8) | `test_t8_estado_ilegivel_da_none` | 6 formas: symlink, FIFO, 1 MiB+1, aninhado, quebrado, raiz lista | passou |
| Estado ausente (T9) | `test_t9_...` | arquivo ausente | passou |
| Teto (ataque 6, T10) | `test_t10_...` | 256 passa, 300 dá None | passou |
| Sem diretório comum (ataque 8, T11) | 2 testes `test_t11_*` | `arquivo_de_estado` None; `.git` forjado | passou |
| Sem rede e git (ataque 9, T12) | `test_t12_...` e `Projeto.test_t12_...` | `subprocess.run`, `Popen`, `socket` trocados; raiz de projeto | passou |
| Projeto com git falho dá None (ataque 9, A1 da volta 1) | `Projeto.test_s1_...` | `git` devolvendo 128 em worktree de projeto | passou (vermelho na base) |
| União sem repetição e ordenada (T13) | `test_t13_...` | par duplicado | passou |
| Ambiente isolado (ataque 10, AR-4) | `Base.setUp` | `HOME` e raiz temporários | passou |

## Janela de carga
Sem E2E nem rodada longa (testes de 0,1 s); a máquina estava no teto de carga, o que só impediu o `forge-mutante`.

## Cenários e resultado real
Volta 1: o A1 (projeto com git falho dava `[]`) foi o único achado; resolvido na volta 2 com a guarda e dois testes de projeto (S1 e T12). No resto, o `None` nunca vira lista parcial: 6 formatos ilegíveis dão `None`, o teto dá `None`, e raiz de projeto dá `None` sem git.
