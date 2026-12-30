---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-le-o-commit-real
commit: 4101cdcd75475eaa1bc68251ba821147feccae0d
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-30
---
# QA: v052, o fechamento lê a lista fechada do commit como ele é (E900.1139, PR 2014)

- ci: 4101cdcd75475eaa1bc68251ba821147feccae0d verde
  Lido por `gh pr checks 2014` com o PR no mesmo head: suíte (10 partes), instalação, catraca e as duas specs de mutação em `pass`; pendentes só os status que esperam os pareceres (`bateria (espera parecer)` e `pareceres`); os jobs de push na develop e a cobertura informativa saem `skipping`.

afrouxamento real: não. O único caso em que o head deixa de rodar o agregado é o da troca local que põe na cópia uma lista que o servidor não tem. Ali o agregado de verdade já sai dormente, porque o leitor dele ignora a troca local (`bin/forge_pareceres.py`, `lista_fechada`); nenhum controle que valia deixa de valer. No sentido contrário, o head passa a rodar o agregado onde a troca local o escondia.

## Plano e critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E900.1139: troca local não esconde a lista do servidor (commit) | `test_troca_do_commit_nao_esconde_a_lista`; lado a lado | merge sem o agregado | passou |
| E900.1139: idem, troca da árvore | `test_troca_da_arvore_nao_esconde_a_lista`; lado a lado | merge sem o agregado | passou |
| E900.1139: troca local não liga o passo sem lista no servidor | `test_troca_que_poe_a_lista_nao_liga_o_passo`; lado a lado | passo sem a lista | passou |
| Fechamento comum não muda de saída nem de código | lado a lado, sem troca e com troca sem relação | código, stdout, stderr, chamadas | passou |

## Cenários e resultado real
Fluxo inteiro em repositório de mentira (remoto em pasta, `gh` e `forge-check` falsos, `TMPDIR` próprio), com o `forge-fechar` da base 3d13a07b e o do head, cada um com e sem `--dry-run`. Comparados o código, o stdout, o stderr e a lista de chamadas, normalizados caminho temporário, nome do log, sha, hora e segundos.

| Cenário | base | head | Diferença |
|---|---|---|---|
| sem lista | rc 0, sem 3b, merge | igual | nenhuma |
| lista e linhas | rc 0, 3b, merge com `--body` | igual | nenhuma |
| lista sem linhas | rc 0, 3b, merge sem `--body` | igual | nenhuma |
| lista e agregado fora de `success` | rc 1 no 3b, sem merge | igual | nenhuma |
| troca do commit que esconde a lista | rc 0, merge sem agregado | rc 1 no 3b, sem merge | a correção |
| troca da árvore que esconde a lista | rc 0, merge sem agregado | rc 1 no 3b, sem merge | a correção |
| troca que põe a lista | rc 1 no 3b | rc 0, sem 3b, merge | a correção |
| troca sem relação com o que se lê | rc 0, merge com `--body` | igual | nenhuma |
| os oito acima com `--dry-run` | rc 0, sem merge | igual | nenhuma |

A função `git` do script reconhece o subcomando depois da opção global `--no-replace-objects`: o `cat-file` segue no mesmo caminho de config de leitura de antes.

## Vermelho antes do verde
`bin/forge-testes --vermelho 3d13a07b73f4eca0f5899fcd822eb060df64d066 --modulos test_fechar_le_o_commit_real`

```
vermelho: base=3d13a07b73f4 head=4101cdcd7547 módulos=test_fechar_le_o_commit_real (restrito por --modulos)
revertidos à base: bin/forge-fechar, changelog.d/v052-fechar-le-o-commit-real.md
mantidos no HEAD: tests/mutantes/v0481-f1p2-c3-4.json, tests/mutantes/v052-fechar-le-o-commit-real.json, tests/test_fechar_le_o_commit_real.py
tests.test_fechar_le_o_commit_real.FecharLeOCommitReal.test_sem_troca_a_lista_do_servidor_vale · H=ok · B=ok · não prova (passa na base)
tests.test_fechar_le_o_commit_real.FecharLeOCommitReal.test_troca_da_arvore_nao_esconde_a_lista · H=ok · B=falha · prova (asserção)
tests.test_fechar_le_o_commit_real.FecharLeOCommitReal.test_troca_do_commit_nao_esconde_a_lista · H=ok · B=falha · prova (asserção)
tests.test_fechar_le_o_commit_real.FecharLeOCommitReal.test_troca_que_poe_a_lista_nao_liga_o_passo · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=1; prova (asserção)=3
```

O teste que passa na base é o controle sem troca. A rodada foi como root; o CI roda sem root.

No head, `python3 -m unittest tests.test_fechar_le_o_commit_real`: `Ran 4 tests`, `OK`. `cpu.stat` do cgroup no início e no fim dessa rodada: usage_usec 693347618089 e 693396899432; throttled_usec 867898844908 e 867942177135 (máquina carregada; nenhum teste mede velocidade).

## Mutação
`bin/forge-mutante --cobertura --base 3d13a07b73f4eca0f5899fcd822eb060df64d066`: a linha de guarda mudada (`bin/forge-fechar:3309`) sai `coberta` nas duas specs, `tests/mutantes/v052-fechar-le-o-commit-real.json` (tirar a opção) e `tests/mutantes/v0481-f1p2-c3-4.json` (guarda sempre verdadeira). A rodada dos mutantes é a do CI no mesmo head: `mutação (specs do diff)` das duas specs em `pass`. Não rodei a mutação nem a suíte aqui.

## Permissões e acessibilidade
Não se aplica: sem tela e sem papel de usuário.
