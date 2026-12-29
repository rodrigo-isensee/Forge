---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-config-chave-e-valor
commit: 6c943d127ef18c331e2db422d9e010afddfff441
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: v052, leitura dos argumentos do git config (PR 1948), segunda passada

Aprovado. O que mudou desde `7af1eb74ec918a8fda510919cd320b46eb8c875a` faz o hook ler as opções do `git config` por lista positiva: a opção que ele não conhece conta como gravação. As leituras do dia a dia seguem com o mesmo veredito. O recomendado A1 da primeira passada está resolvido: a dica diz que o `--worktree` vem antes da chave.

- ci: 6c943d127ef18c331e2db422d9e010afddfff441 verde

`gh pr checks 1948` no head: suíte, verificações longas, instalação, catraca (conferência) e as specs de mutação do diff passaram; os pulados são os jobs do push na develop; ficam à espera só `bateria (espera parecer)` e `catraca (espera rótulo)`.

afrouxamento real: não. No hook inteiro, os 86 casos de leitura da primeira passada e mais 40 casos (20 formas, dois papéis) têm no head o mesmo veredito da develop (`3d2de63173ae`) e do head aprovado. Na função, em 8.308.824 vetores de argumentos (até 5 palavras), os que alguma das duas referências barra e o head não barra foram passados ao git 2.53.0 em repositório descartável: 47.414 vetores, nenhum gravou.

## Escopo

Commits `bd6e8cb06` e `e54994005` (hook, testes, specs de mutantes e fragmento). O merge `6c943d127` da develop não teve resolução manual (`git diff-tree --cc` vazio) e o que veio dela ficou fora.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E900.724: opção desconhecida conta como gravação | `test_opcao_desconhecida_conta_como_gravacao` | antes da chave, com valor, com ação de leitura, com `--worktree` | passou |
| E900.724: leitura segue a ordem do git desde o começo da linha | `test_traco_duplo_inicial_nao_encerra_as_opcoes`, `test_traco_duplo_repetido_conta_como_gravacao` | `--` na primeira posição e repetido | passou |
| E900.724: opção com valor separado e opção de exibição | `test_opcao_com_valor_separado`, `test_opcao_de_exibicao_nao_e_acao_de_leitura` | `-t` e o valor dele; só a chave e chave com valor | passou |
| E900.724: opção de gravação conhecida | `test_opcao_de_gravacao_vale_com_so_a_chave`, `test_opcao_de_gravacao_conhecida_guarda_a_posicao_da_chave` | só a chave; chave não protegida | passou |
| E900.724: a recusa diz o motivo e a saída | `test_a_dica_diz_onde_vai_a_opcao` e saída do hook no head | opção desconhecida; opção depois da chave | passou |
| E900.723: leituras seguem aceitas | `test_leituras_seguem_aceitas`, `test_leituras_com_opcoes_seguem_aceitas` e a comparação no hook inteiro | ação de leitura, tipo, exibição, `get`, `list` | passou |

## Cenários e resultado real

- `python3 -m unittest tests.test_hooks_conformidade_formas`: 32 testes, OK, em 97 s.
- Hook inteiro, comando passado como dado, papéis `tech-lead` e `qa-engineer`: 86 casos de leitura, 84 aceitos no head, 0 diferentes das referências; 40 casos extras, 38 aceitos, 0 diferentes. Os recusados são duas formas que citam `core.hooksPath`, recusadas igual nas referências.
- Mensagem na opção desconhecida: nomeia a chave, diz que a opção que o hook não conhece conta como gravação e manda tirar a opção ou deixar ao usuário. Na chave `core.hooksPath` vale a recusa própria dela (`R-VERIFY`).
- Mensagem na opção depois da chave: diz que o comando grava a chave na configuração compartilhada e manda pôr o `--worktree` antes da chave ou deixar ao usuário.
- `bin/forge-mutante --cobertura --base 7af1eb74ec918a8fda510919cd320b46eb8c875a`: nenhuma linha de condição mudada no hook ficou sem mutante declarado. A rodada de mutantes é a do CI (jobs verdes), por ordem do brief.
- A suíte inteira não rodou aqui; vale o check do CI no head.

## Vermelho antes do verde

`bin/forge-testes --vermelho 7af1eb74ec918a8fda510919cd320b46eb8c875a --modulos test_hooks_conformidade_formas` (linhas que provam e a contagem; a lista de arquivos voltados à base inclui o que veio da develop):

```
vermelho: base=7af1eb74ec91 head=6c943d127ef1 módulos=test_hooks_conformidade_formas (restrito por --modulos)
tests.test_hooks_conformidade_formas.ConfigChaveEValor.test_a_dica_diz_onde_vai_a_opcao · H=ok · B=falha · prova (asserção)
tests.test_hooks_conformidade_formas.ConfigChaveEValor.test_opcao_com_valor_separado · H=ok · B=falha · prova (asserção)
tests.test_hooks_conformidade_formas.ConfigChaveEValor.test_opcao_de_exibicao_nao_e_acao_de_leitura · H=ok · B=falha · prova (asserção)
tests.test_hooks_conformidade_formas.ConfigChaveEValor.test_opcao_desconhecida_conta_como_gravacao · H=ok · B=falha · prova (asserção)
tests.test_hooks_conformidade_formas.ConfigChaveEValor.test_traco_duplo_inicial_nao_encerra_as_opcoes · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=27; prova (asserção)=5
```

Os demais testes novos passam na base por guardarem o que não pode mudar.
