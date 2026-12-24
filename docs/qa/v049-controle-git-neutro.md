---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-controle-git-neutro
commit: cd1b1fcb410567070178de83f350e3ab5aa0c955
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-24
---
# QA: v049, controle, decisor e reuso da suíte leem o git pelo caminho protegido (PR 1731)

- ci: cd1b1fcb410567070178de83f350e3ab5aa0c955 verde

No `commit:` acima, as 10 partes da suíte, os 8 jobs de mutação das specs do diff, o teto de pulados, a instalação e a catraca concluíram com sucesso. No head da branch (só pareceres depois dele), o `gh pr checks 1731` mostrava pendente apenas `bateria (espera parecer)`.

**Afrouxamento real: não.** O diff acrescenta duas recusas (submódulo de pasta não vazia; estado da árvore ilegível na suíte). O filtro das `GIT_*` que saiu de duas funções continua no `git()` do `bin/forge-check`, por onde elas passaram a ler. O `add` e o `commit` seguem no git comum, com as recusas de antes. Onde a base respondia `erro` e o head responde `nada`, nenhum commit é criado. Nos testes antigos, as mudanças ligam o módulo novo no repositório de brinquedo ou apertam a expectativa.

## Achados

- A1 (recomendado) bin/forge_controle.py:78 · Nenhum teste cobre a falha do git na comparação com o HEAD; os mutantes da linha só trocam opções. Falta um caso: repositório sem commit, `salvar` deve sair `salvo`.
- A2 (recomendado) bin/forge-testes:235 · A linha do mapa para `bin/forge_controle.py` não tem teste que a fixe; só a linha do decisor ganhou um.

## Gravidade do A1

**Por que o A1 não bloqueia:** não há defeito. Em repositório de brinquedo sem commit, o código de diferença saiu 128, a comparação respondeu `False` e o salvamento saiu `salvo`, que é o certo. A linha tem mutante declarado, e a falha cai do lado conservador nos dois consumidores (o salvamento segue para o commit; o decisor não confirma). O que falta é teste de regressão. A classe já está registrada como recorrente em `docs/engineering/achados-recorrentes.md` (ramo de falha de guarda sem teste); o commit deste parecer não mexe nesse arquivo.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Árvore igual reaproveita a suíte | CT-01 | commit vazio, só parecer, só fragmento | passou |
| Árvore mudada roda de novo | CT-02 | código, modo, índice, arquivo novo, `assume-unchanged` | passou |
| Controle e decisor iguais ao de antes em repositório comum | CT-03 | sem commit, nome acentuado, ignorados | passou |
| Quadro mudado só no índice sai `nada` | CT-04 | sem commit vazio | passou |
| Submódulo de pasta cheia sai `nao-verificavel` | CT-05 | pasta cheia, vazia, apagada, fora de `docs/` | passou |
| A leitura não roda programa definido na cópia | `tests/test_controle_git_neutro.py` | config, submódulo, objeto ausente | passou |

Acessibilidade e permissões de usuário: `n/a` (sem tela nem papel).

## Cenários e resultado real

Ensaio em repositórios de brinquedo, com os módulos da base `d0b4f7998` e os do head lado a lado.

- **CT-01:** árvore igual, `touch` sem mudança, commit vazio, commit só de parecer e commit só de fragmento reaproveitam.
- **CT-02:** commit de código, commit de modo, arquivo sujo, mudança só no índice, arquivo sem rastrear, `assume-unchanged` e submódulo de pasta cheia rodam de novo. Submódulo de pasta apagada não gera hash (o `status` mostra a remoção). O de pasta vazia gera.
- **CT-03:** 23 cenários de controle e decisor. Resposta do decisor, estado do salvamento e arquivos do commit foram iguais em 18.
- **CT-04:** mudança só no índice (quadro e documento) saiu `erro` na base e `nada` no head, sem commit. O mesmo vale para dois casos da mesma regra, "pasta igual ao último commit": arquivo novo posto no índice e apagado, e diferença só de fim de linha com `core.autocrlf`.
- **CT-05:** submódulo de pasta cheia em `docs/` saiu `nada` na base e `nao-verificavel` no head, com o nome dele. Fora de `docs/`, o salvamento segue igual. Pasta apagada grava a remoção nos dois lados.

As 5 diferenças do CT-03 são as descritas no CT-04 e no CT-05. As duas declaradas no corpo do PR se confirmam.

## Testes rodados aqui (só os do diff)

- `python3 -m unittest tests.test_controle_git_neutro tests.test_forge_controle tests.test_suite_reuso tests.test_decisor tests.test_forge_dono`: `Ran 232 tests`, `OK`.
- `python3 -m unittest tests.test_suite_paralela tests.test_suite_partes tests.test_testes_tocados tests.test_pre_push_leve tests.test_pre_push_parecer`: `Ran 428 tests`, `OK (skipped=1)`; o pulado é do sandbox (leitura de `/proc`) e fora do diff.
- A suíte inteira ficou no CI (check-runs acima).

## Vermelho antes do verde

`bin/forge-testes --vermelho d0b4f7998b8f5a1c3818c03fbb2b3b409e6b660d --modulos test_controle_git_neutro`, rc 0:

```
vermelho: base=d0b4f7998b8f head=4d7c606ad2ba módulos=test_controle_git_neutro (restrito por --modulos)
contagem: prova (API ausente)=32
```

A prova é fraca para comportamento: na base, os 32 caem porque a API não existe. O que prova cada guarda é a mutação.

Com `--modulos test_testes_tocados`, rc 0:

```
tests.test_testes_tocados.Mapa.test_forge_decisor_roda_tambem_o_teste_da_leitura_do_git · H=ok · B=erro · prova (API ausente)
contagem: não prova (herdada da base)=251; prova (API ausente)=1; pulado=1
```

## Mutação e linhas de guarda

- A mutação não rodou aqui. Evidência: os jobs `mutação (specs do diff)` do CI no `commit:`, todos com sucesso, entre eles os 4 de `tests/mutantes/v049-controle-git-neutro*.json` (31 mutantes declarados).
- `bin/forge-mutante --cobertura --base d0b4f7998b8f5a1c3818c03fbb2b3b409e6b660d`, rc 0: as linhas saem `coberta ... declarado, não provado` e há 2 `isenta`. As isentas são o filtro das `GIT_*` que saiu do decisor e da suíte; o motivo confere com o código.
- Conferência à mão do diff: não há linha de guarda em shell (nenhum arquivo shell mudou). Em `bin/forge_controle.py`, `bin/forge_decisor.py` e `scripts/suite-paralela.py`, as guardas mudadas têm mutante declarado. As ressalvas são o A1 (há mutante, mas não do resultado da comparação) e o A2 (tabela de seleção de testes, não guarda).
