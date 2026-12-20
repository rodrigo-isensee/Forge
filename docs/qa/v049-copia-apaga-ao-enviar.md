---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-apaga-ao-enviar
commit: b7217afc24a664f6ca744a600c53af38d3a02efd
parecer: reprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-20
---
# QA: v049 (PR 1615, `forge-copia varrer --apagar --entregues`, corte A1, volta 2, E1.3052)

- ci: b7217afc24a664f6ca744a600c53af38d3a02efd verde

Run 50686335314 (headSha b7217afc, tentativa 2): na tentativa 1 as partes 3 e 4 da suíte caíram por infraestrutura, fora do diff (a parte 3 em `ConferirBrief`: "origin/develop local em e9e80ee e o remoto em d19cf74", a develop andou durante o run; a parte 4 em `PqDeMerge`: "gh sem rede"). A tentativa 2 passou inteira. Conferido pela API dos check-runs do commit: 37 em success, nenhum em falha. Os dois testes rodados aqui, na cópia: `tests.test_volta_por_delta.PqDeMerge` e o do `ConferirBrief`, 3 testes, OK.

## O que mudou (`forge-check parecer delta`, de 3c442e34 a b7217afc)
Domínio do QA: `bin/forge-copia` (+13/-4 linhas de código), `tests/test_forge_copia_varrer.py` e as specs `v049-copia-apaga-ao-enviar-7.json` e `-8.json`. Li o diff inteiro. Os pareceres anteriores valem no resto; esta volta reexamina só o delta (a correção do A6 da segurança, o A4 do review, M56 a M58 e o M47 reapontado).

## Respostas do brief
- **Algum caminho apaga trabalho não enviado?** Não achei. O `falhou:` do `rmtree` troca só a palavra do desfecho e continua relançando o erro: nada passa a apagar; o HEAD, o inode, a sujeira e o commit entre as conferências seguem segurando a cópia.
- **Sai do sandbox?** Sim, por um caminho: a corrida S5 (bug `docs/qa/bugs/v049-copia-entregues-gitlink-entre-ls-files-e-status.md`). O A6 fecha S3 e S4 (filtro posto depois da leitura da config; submódulo já no índice: a marca fora do sandbox não nasce), mas o `avaliar` do `--entregues` chama o `conferida` com `rede=None`, e o `status` da sombra sai sem `--ignore-submodules=all` (`bin/forge-copia:598`). Um gitlink posto entre o `ls-files --stage` e o `status` faz o `status` descer ao submódulo e rodar o `filter.x.clean` dele com o HOME do dono, fora do sandbox. Reproduzi com um gancho em `ler` na classe `Entregues`: o teste falha no head (`o filtro do submodulo rodou`). Fora isso, o delta não toca `allowWrite`, `excludedCommands` nem hook.
- **Afrouxamento real, dentro da ordem do dono de 18/12 14:00?** Afrouxamento real: sim, o mesmo da rodada 1 (saem as travas "sem PR aberto" e "sem uso há 60 min" do `--enviadas` no caminho `--entregues`, trocadas por HEAD e inode da fila, agente relido e `/proc`), dentro da ordem. O delta desta volta aperta e não acrescenta afrouxamento.

## Critério → teste → resultado (só o delta)
| Item do delta | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Filtro clean posto depois da leitura da config não roda (S3) | `Entregues.test_filtro_posto_depois_da_conferencia_nao_roda` | status fora da sombra, mtime adiantado | passou; cai na base |
| Submódulo com filtro fica sem rodar o filtro (S4) | `Entregues.test_submodulo_com_filtro_fica_sem_rodar_o_filtro` | gitlink antes do status | passou; cai na base |
| Commit no meio da conferência segura a cópia, sem gh (gancho reapontado) | `Entregues.test_commit_durante_a_conferencia_fica_sem_gh` | janela entre conferência e rename | passou; cai na base |
| Sombra que não monta no `avaliar` segura a cópia | `Entregues.test_sombra_sem_o_gitdir_no_avaliar_fica` | `.git` da worktree fora do comum | passou; não cai na base (ver abaixo) |
| `rmtree` falho grava `falhou: <motivo>` (A4 do review) | `Entregues.test_rmtree_falho_grava_o_desfecho_falhou` | par da `tentativa` | passou; cai na base |
| Regressão: o módulo inteiro | `tests.test_forge_copia_varrer`, 84 testes | comportamento anterior | OK em 42 s |

## Vermelho antes do verde
`bin/forge-testes --vermelho 3c442e34af6a06a0c73db481e8816592b82bf234 --modulos tests.test_forge_copia_varrer`, rc=0:
```
vermelho: base=3c442e34af6a head=b7217afc24a6 módulos=test_forge_copia_varrer (restrito por --modulos)
contagem: não prova (passa na base)=80; prova (asserção)=4
```
Provam (`H=ok · B=falha`): `test_commit_durante_a_conferencia_fica_sem_gh`, `test_filtro_posto_depois_da_conferencia_nao_roda`, `test_rmtree_falho_grava_o_desfecho_falhou`, `test_submodulo_com_filtro_fica_sem_rodar_o_filtro`. O `test_sombra_sem_o_gitdir_no_avaliar_fica` passa na base porque o `remover` já barrava o mesmo caso com o mesmo texto; a prova dele é a mutação da guarda do `avaliar` (abaixo), não a base.

## Mutação
`bin/forge-mutante tests/mutantes/v049-copia-apaga-ao-enviar-8.json tests/mutantes/v049-copia-apaga-ao-enviar-7.json --base 3c442e34af6a06a0c73db481e8816592b82bf234`, rc=0 (a rodada local correu: carga 0,00 contra o teto 0,75; o semáforo de máquina disse "indisponível no sandbox" e a máquina tinha folga):
```
base=3c442e34af6a06a0c73db481e8816592b82bf234 mb=3c442e34af6a06a0c73db481e8816592b82bf234 rev=b7217afc24a664f6ca744a600c53af38d3a02efd
apoio de teste no diff: tests/test_forge_copia_varrer.py · todos os mutantes entram
morreram os 12: bin/forge-copia:1205, 654, 662, 657 (por erro do teste declarado sob o mutante, que passa sem ele), 609, 982, 1171, 1189, 825 (três), 133
```
Nenhum sobrevivente. A lista cobre as linhas de guarda mudadas (`bin/forge-mutante --cobertura --base 3c442e34...`): 654, 657 e 662 `coberta` pelas três specs novas da `-8`, 982 pela `-7`; a linha 662 também tem a `isenta` declarada (o `solto` só escolhe o texto do motivo, que o varrer troca no `--entregues`), e a justificativa se sustenta. O CI repete a mutação das specs do diff, verde no mesmo sha.

## Janela de carga
O cgroup não tem `cpu.pressure`; `cpu.stat` ao fim da rodada: `usage_usec` 33770306603, `nr_periods` 105290; sem janela de início gravada. O vermelho (67 s) e a mutação rodaram até o veredito, sem prazo estourado. Sem teste de velocidade nem E2E neste pedido.

## Achados
- A4 (bloqueante) bin/forge-copia:598 · S5 reproduzida: gitlink posto entre o ls-files e o status da sombra roda o filtro do submódulo fora do sandbox (sem --ignore-submodules=all no --entregues); a flag sempre na sombra, mais o teste S5; bug em docs/qa/bugs, dono: o autor
- A3 (recomendado) bin/forge-copia:860 · segue aberto de rodadas anteriores e fora deste delta: `em_uso` conta como livre o `OSError` de `/proc/<pid>/cwd` de outro usuário; o desenho diz que o ilegível segura. O review da volta 2 o leva ao `software-architect`, junto do corte A2.

## Cenários e resultado real
Sem E2E de navegador nem acessibilidade (ferramenta de linha de comando). Bug aberto: um (alta), o do A4. O que o delta pretendia está provado (as tabelas acima); a reprovação é só pela S5, que a sonda da segurança achou e eu reproduzi.
