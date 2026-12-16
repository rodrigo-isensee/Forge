---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-repo-codigo-brief-2
commit: a359d842edc67d96eaf8ea17f45f8f31aebf404f
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-16
---
# QA: v049 (brief gerar lê a linha do repositório de código, PR 1550, E1.2455)

Diff testado (Base-sha e20d66f6, head a359d842): `bin/forge-check` (função `mesmo_repositorio` e a leitura da linha do pedido em `cmd_brief_gerar`), `bin/forge-testes` (módulo na lista), `tests/test_repo_codigo_brief.py` (8 testes), a spec de mutantes `tests/mutantes/v049-repo-codigo-brief-2.json` (6 mutantes) e o fragmento de changelog.

- ci: a359d842edc67d96eaf8ea17f45f8f31aebf404f verde

`gh pr checks 1550` no head: as 10 partes da suíte, `teto de pulados (python 3.12)`, `bateria (python 3.14)`, passos, pareceres, verificações longas, instalação, árvore já provada, `mutação (lista das specs)` e `mutação (specs do diff)` da spec deste pedido, todas `pass`. Pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`, os que esperam parecer e rótulo. Não rodei a suíte inteira.

Contagem: 0 críticos, 0 altos, 0 médios, 0 baixos.

## Critério → teste → resultado
O pedido não está na árvore da branch; as obrigações são as do brief e do fragmento de changelog (E1.2453, origem PR 1546).

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Sem a opção, a linha do pedido vale como ela (shas do código, sem clone nem push) | `Gerar.test_a_linha_do_pedido_vale_o_codigo_em` | linha presente | passou; cai na base |
| Caminho que não é repositório git recusa com rc 3 | `Gerar.test_caminho_que_nao_e_git_recusa_com_rc_3` | falha fechada | passou; cai na base |
| Linhas divergentes recusam com rc 2 | `Gerar.test_linhas_divergentes_recusam_com_rc_2` | duas linhas diferentes | passou; cai na base |
| Linha que aponta o próprio controle não muda nada | `Gerar.test_a_linha_que_aponta_o_proprio_controle_nao_muda_nada` | mesma pasta | passou; guarda de regressão, morta por mutante |
| Sem a linha nada muda (clone e push na saída) | `Gerar.test_sem_a_linha_a_saida_traz_clone_e_push` | linha ausente | passou; guarda de regressão |
| Worktree do código é o mesmo repositório (`.git` comum) | `MesmoRepositorio.test_worktree_do_codigo_e_o_mesmo_repositorio` | `.git` comum | passou; cai na base (API ausente) |
| Raiz fora do git sem a linha não vira opção | `MesmoRepositorio.test_raiz_fora_do_git_sem_a_linha_nao_vira_codigo_em` | git que falha | passou; guarda de regressão, morta por mutante |
| Worktree do código como raiz não vira opção | `MesmoRepositorio.test_a_worktree_do_codigo_como_raiz_nao_vira_codigo_em` | raiz = worktree | passou; guarda de regressão, morta por mutante |

## Vermelho antes do verde (rodado por mim)
`bin/forge-testes --vermelho e20d66f61476606ecb5ceeed0ebd652317f9cba6 --modulos test_repo_codigo_brief` (rc=0):
```
vermelho: base=e20d66f61476 head=a359d842edc6 módulos=test_repo_codigo_brief (restrito por --modulos)
revertidos à base: bin/forge-check, bin/forge-testes, changelog.d/v049-repo-codigo-brief-2.md
tests.test_repo_codigo_brief.Gerar.test_a_linha_do_pedido_vale_o_codigo_em · H=ok · B=falha · prova (asserção)
tests.test_repo_codigo_brief.Gerar.test_a_linha_que_aponta_o_proprio_controle_nao_muda_nada · H=ok · B=ok · não prova (passa na base)
tests.test_repo_codigo_brief.Gerar.test_caminho_que_nao_e_git_recusa_com_rc_3 · H=ok · B=falha · prova (asserção)
tests.test_repo_codigo_brief.Gerar.test_linhas_divergentes_recusam_com_rc_2 · H=ok · B=falha · prova (asserção)
tests.test_repo_codigo_brief.Gerar.test_sem_a_linha_a_saida_traz_clone_e_push · H=ok · B=ok · não prova (passa na base)
tests.test_repo_codigo_brief.MesmoRepositorio.test_a_worktree_do_codigo_como_raiz_nao_vira_codigo_em · H=ok · B=ok · não prova (passa na base)
tests.test_repo_codigo_brief.MesmoRepositorio.test_raiz_fora_do_git_sem_a_linha_nao_vira_codigo_em · H=ok · B=ok · não prova (passa na base)
tests.test_repo_codigo_brief.MesmoRepositorio.test_worktree_do_codigo_e_o_mesmo_repositorio · H=ok · B=erro · prova (API ausente)
contagem: não prova (passa na base)=4; prova (API ausente)=1; prova (asserção)=3
```
Os 4 que passam na base guardam o que não deve mudar (limites do comportamento novo: própria raiz, sem a linha, fora do git, worktree como raiz). Não são testes de correção; cada um tem mutante que o derruba (abaixo). Nenhum cai no head.

## Mutantes (rodado por mim, depois do commit)
`bin/forge-mutante tests/mutantes/v049-repo-codigo-brief-2.json` (rc=0, rev=a359d842edc6):
```
RCB1 · morreu · bin/forge-check:12055
RCB2 · morreu · bin/forge-check:12056
RCB3 · morreu · bin/forge-check:12059
RCB4 · morreu · bin/forge-check:11805
RCB5 · morreu · bin/forge-check:11805
RCB6 · morreu · bin/forge-check:11802
```
Seis de seis morreram; nenhum sobrevivente. Cobertura: `bin/forge-mutante --cobertura --base e20d66f61476606ecb5ceeed0ebd652317f9cba6` (rc=0) lista as guardas de `bin/forge-check` linhas 11802, 11805, 12055, 12057 e 12059 como `coberta`, nenhuma sem mutante.

## Cenários e resultado real
- Caminho feliz, bordas (própria raiz, worktree, fora do git), erros (rc 2 e rc 3) e regressão sem a linha: cobertos pelos 8 testes acima, todos verdes no head.
- Permissões e acessibilidade: não se aplicam (CLI interna, sem tela).
- Janela de carga: não aplicável (sem E2E nem medida de velocidade).
