---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-apaga-ao-enviar
commit: 59165572f0365d159bf45a59e14bed4057021f63
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-20
---
# QA: v049 (PR 1615, `forge-copia varrer --apagar --entregues`, corte A1, volta 3, E1.3052)

- ci: 59165572f0365d159bf45a59e14bed4057021f63 verde

Conferido pela API dos check-runs do commit (43): nenhum em falha fora `bateria (pareceres)` e `bateria` (o agregador, que cai só pelos pareceres ainda sem verde); os de push na develop ficaram `skipped`, como esperado em PR. As 10 partes da suíte e a mutação (lista e specs do diff) estão em success.

## O que mudou (`forge-check parecer delta`, de b7217afc a 59165572)
Domínio do QA: `bin/forge-copia` (a função `sujeira` ganha o parâmetro `sombra`; o `conferida` o passa como `True`), `tests/test_forge_copia_varrer.py` (teste novo da corrida e o `grava` da classe `Apagar` com o parâmetro novo), as specs `v049-copia-apaga-ao-enviar-8.json` (mutante novo da guarda) e `v049-copia-varrer-apagar-4.json` (mutante da S2 reapontado). Li o diff inteiro; o resto dos pareceres anteriores vale.

## Respostas do brief
- **Algum caminho apaga trabalho não enviado?** Não. O delta só acrescenta `--ignore-submodules=all` ao `status` quando o git é a sombra; o `status` passa a ver menos (nunca desce ao submódulo), mas o gitlink posto depois segue segurando a cópia pelo `ls-files --stage` do `conferida` do `remover`. Nada passa a apagar.
- **Sai do sandbox?** Não mais por este caminho: a corrida S5 está fechada (teste abaixo, vermelho na base do delta e verde no head). O delta não toca `allowWrite`, `excludedCommands` nem hook.
- **Afrouxamento real, dentro da ordem do dono de 18/12 14:00?** O mesmo das rodadas anteriores (no `--entregues` saem as travas "sem PR aberto" e "sem uso há 60 min" do `--enviadas`, trocadas por HEAD e inode da fila, agente relido e `/proc`), dentro da ordem. Este delta aperta e não acrescenta afrouxamento.

## Critério → teste → resultado (só o delta)
| Item do delta | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| S5: gitlink entre o `ls-files --stage` e o `status` não roda o filtro do submódulo | `Entregues.test_gitlink_entre_ls_files_e_status_nao_roda_o_filtro` | status da sombra sem descer ao submódulo, com `rede=None` | passou; cai na base |
| S2 (a flag antes só com `rede`) segue valendo | `Apagar.test_s2_submodulo_depois_da_leitura_do_indice` | status da sombra no `--apagar` | passou |
| Regressão: o módulo inteiro | `tests.test_forge_copia_varrer`, 85 testes | comportamento anterior | OK |

## Vermelho antes do verde
`bin/forge-testes --vermelho b7217afc24a664f6ca744a600c53af38d3a02efd --modulos tests.test_forge_copia_varrer`, rc=0:
```
vermelho: 1 módulos em duas cópias, em série; prazo de 600 s por módulo e cópia (teto 1200 s)
vermelho: [1/1] test_forge_copia_varrer H 32.5 s, B 40.5 s; 75 s no total
tests.test_forge_copia_varrer.Entregues.test_gitlink_entre_ls_files_e_status_nao_roda_o_filtro · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=84; prova (asserção)=1
```

## Mutação
`bin/forge-mutante tests/mutantes/v049-copia-apaga-ao-enviar-8.json tests/mutantes/v049-copia-apaga-ao-enviar-7.json tests/mutantes/v049-copia-varrer-apagar-4.json --base b7217afc24a664f6ca744a600c53af38d3a02efd`, rc=0 (a 1.ª tentativa recusou por carga acima do teto; repetida quando baixou):
```
base=b7217afc24a664f6ca744a600c53af38d3a02efd mb=b7217afc24a664f6ca744a600c53af38d3a02efd rev=59165572f0365d159bf45a59e14bed4057021f63
mutante novo da guarda do status da sombra · morreu · bin/forge-copia:599
mutante da S2 reapontado · morreu · bin/forge-copia:599
(os demais das três specs também morreram; nenhum sobrevivente, nenhum sem veredito)
```
`bin/forge-mutante --cobertura --base b7217afc...`: a linha 599, única guarda mudada, sai `coberta` pelos dois mutantes acima. O CI repete a mutação das specs do diff, verde no mesmo sha.

## Janela de carga
Sem `cpu.pressure` no cgroup; `cpu.stat` na rodada: `usage_usec` 40270360179 (início da volta). Loadavg do nó entre 3 e 6 em 4 CPUs; a mutação esperou o teto baixar e rodou até o veredito, sem prazo estourado. Sem teste de velocidade nem E2E neste pedido.

## Achados
- A3 (recomendado) bin/forge-copia:860 · segue aberto de rodadas anteriores e fora deste delta: `em_uso` conta como livre o `OSError` de `/proc/<pid>/cwd` de outro usuário; o desenho diz que o ilegível segura. Vai ao `software-architect` com o corte A2 (já encaminhado pelo review).

## Cenários e resultado real
Sem E2E de navegador nem acessibilidade (ferramenta de linha de comando). Bug aberto: nenhum (o `docs/qa/bugs/v049-copia-entregues-gitlink-entre-ls-files-e-status.md` está corrigido no head 59165572, provado pelo teste acima). Aprovado.
