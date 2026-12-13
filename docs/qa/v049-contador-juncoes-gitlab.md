---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-contador-juncoes-gitlab
commit: 49e360858f29f23c92af9ceca3c65ec3fcd39c59
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-13
---
# QA: v049 contador conta junções do GitLab (E1.1799)

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CONTADOR-JUNCOES-GITLAB: sem changelog.d/, junção GitLab e PR GitHub contam só depois da marca | test_conta_os_dois_formatos_so_depois_da_marca | marca vX.Y.Z (antes não conta) | verde no head, vermelho na base |
| só junção GitLab dá número, não "sem contagem" | test_so_juncoes_do_gitlab_dao_numero_e_nao_sem_contagem | só um formato presente | verde no head, vermelho na base |
| commit comum, texto colado e junção para outra branch não contam | test_nao_conta_commit_comum_nem_juncao_para_outra_branch | âncoras ^…$, 'main', 'develop-velha' | verde no head, vermelho na base |
| junção interna do ramo não conta de novo | test_juncao_dentro_do_ramo_nao_conta_de_novo | --first-parent | verde no head, vermelho na base |

## Cenários e resultado real
- Vermelho antes do verde (`bin/forge-testes --vermelho 4a108a5745561d833a715aa08a85c441c9f77fcb --modulos test_contador_gitlab`): `vermelho: base=4a108a574556 head=49e360858f29`; os 4 testes "H=ok · B=falha · prova (asserção)", `contagem: prova (asserção)=4`.
- Mutantes (M1, M2, M3 da spec nova e M28 da spec v0480, cuja linha `de` foi atualizada): `bin/forge-mutante` recusou duas vezes ("máquina acima do teto: load1/nproc 1.00", nada executado). Prova à mão, cópia sem `.git` em `$TMPDIR`, troca `de`→`para` da spec e `unittest tests.test_contador_gitlab tests.test_forge_contador`: M1 rc=1 (4 falhas), M2 rc=1 (1), M3 rc=1 (1), M28 rc=1 (4); todos morreram. Não é a saída do `forge-mutante`.
- Cobertura (`forge-mutante --cobertura --base 4a108a57…`): `coberta · bin/forge-contador:103 · …v049-contador-juncoes-gitlab.json:M1`; a regex (linha 19) tem M2 e M3. Nenhuma condição mudada sem mutante.
- Diff conferido contra os CA: `bin/forge-testes` só liga o módulo novo ao MAPA; o docstring do contador ficou com uma linha longa, sem efeito.
- ci: 49e360858f29f23c92af9ceca3c65ec3fcd39c59 verde
