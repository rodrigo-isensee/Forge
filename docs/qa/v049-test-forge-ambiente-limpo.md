---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-test-forge-ambiente-limpo
commit: 3cf49d6242c5bedb1aaacb1bd41e1dde00257170
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 0
data: 2026-12-23
---
# QA: v049, `tests/test_forge.py` sem o git herdado (E1.3534, PR 1695)

Parecer da etapa E1.3575. Base `d019399acbbfcab740b38b198d5b1241c8bda379`. O diff é `tests/test_forge.py` e um fragmento de changelog.

- ci: 3cf49d6242c5bedb1aaacb1bd41e1dde00257170 verde

Run 51439027604 (CI) e 51439027713 (Catraca), no merge do head com a develop `37ccf12664039b93b6c6277cdcb0329751849520`.

**Afrouxamento real: não.** Nenhuma asserção, teste ou item de `tests/config.json` saiu. As linhas retiradas só trocam o ambiente herdado por `ambiente_limpo()`, que isola mais (tira também `FORGE_*`, `CLAUDE_PROJECT_DIR` e a config global do git).

## Achados

- A1 (recomendado) tests/test_forge.py:9376 · a leitura por ast deixa passar `env=os.environ.copy()`, `os.environ | {...}`, `sem_manutencao()`, `env=com_gh_falso()` e `from subprocess import run`; nenhuma dessas formas herda hoje no arquivo, mas a chamada nova assim não reprova.
- A2 (bloqueante) tests/test_forge.py:9423 · o `suite.run` aninhado roda de novo `setUpModule`/`tearDownModule`; o de dentro esvazia o `_estado` do `guarda_git`, e o de fora não compara nada: mudança no `.git/config` comum passa calada nesse processo. Reproduzido.

## A2: defeito, passos e evidência

Este parecer substitui o `aprovado` que publiquei em 3cf49d6 (commit `326644589`): a minha primeira passada não olhou o efeito da suíte aninhada sobre as fixtures do módulo. Cheguei ao defeito depois de ler o parecer do review (o A1 dele) e o reproduzi por conta própria.

Severidade média, dono: `tech-lead` (autor da E1.3534). Passos, na raiz do head: trocar `setUpModule` e `tearDownModule` de `tests.test_forge` por invólucros que anunciam a chamada e dizem se `guarda_git._estado` tem conteúdo; rodar o teste por `unittest`.

- Esperado: um `setUpModule` e um `tearDownModule`, que compara o `.git/config` com a foto do começo.
- Obtido:

```
== test_a_leitura_acusa_cada_forma_de_herdar
setUpModule
tearDownModule; estado guardado: sim
== test_com_git_dir_de_isca_passam_e_a_isca_nao_muda
setUpModule
setUpModule
tearDownModule; estado guardado: sim
tearDownModule; estado guardado: NENHUM (guarda muda)
```

Sem o estado, `tearDownModule` compara vazio com vazio e passa (`tests/guarda_git.py`). Na base esse teste não existe, então a regressão é deste diff. Correção a cargo do autor: rodar os testes de dentro sem as fixtures de módulo, com um teste que caia se a foto de fora sumir.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| toda chamada a ferramenta recebe `env=` sem `GIT_*` (E1.3534) | `test_nenhuma_chamada_deste_arquivo_herda_o_ambiente` (ataque A1) | chamada sem `env=` e cópia inteira do `os.environ` | caiu na base, passou no head |
| `GIT_DIR` de quem roda a suíte não chega à ferramenta | `test_com_git_dir_de_isca_passam_e_a_isca_nao_muda` (ataque A2) | repositório isca intocado | caiu na base, passou no head |
| a leitura acusa as formas declaradas | `test_a_leitura_acusa_cada_forma_de_herdar` (ataque A3) | 7 formas que caem, 4 que passam | passou no head; ver A1 |
| métrica: chamadas sem `env=` = 16 → 0 | contagem por `ast` | arquivo inteiro, fora o `git` literal | 21 na base, 0 no head |

## Cenários e resultado real

**Vermelho antes do verde.** `forge-testes --vermelho` não se aplica: ele só devolve à base o que não é teste, e a correção está no próprio teste. Fiz à mão: em cópias da base e do head em `$TMPDIR`, levei a classe `FerramentaSemGitHerdado` (e o `import ast`) para o `test_forge.py` da base e rodei `python3 -m unittest tests.test_forge.FerramentaSemGitHerdado`.

```
base: rc=1
FAIL: test_com_git_dir_de_isca_passam_e_a_isca_nao_muda  (First list contains 44 additional elements)
FAIL: test_nenhuma_chamada_deste_arquivo_herda_o_ambiente  (32 linhas: 193, 1074, 1154, ... 6899, 6946)
head: rc=0
Ran 3 tests in 16.109s
OK
```

O PR cita 42 chamadas com o `GIT_DIR` da isca; na minha rodada foram 44. O veredito não muda.

**Mutação no diff** (sem spec em `tests/mutantes/`: o pedido é só de teste). Quatro mutantes no `test_forge.py` do head, lidos por `herdeiras`; todos acusados:

| Mutante | Linha acusada |
|---|---|
| retirar o `env=` da chamada de `--help` do `forge-check` | 193 |
| voltar a `{**os.environ, ...}` no `SandboxDoBash` | 2543 |
| voltar a `dict(os.environ, ...)` no `Cenario` | 5741 |
| `com_gh_falso()` sem argumento no `ConferirBrief` | 5386 |

**Classes alcançadas pelo diff com o git herdado de fora.** 18 classes, com `GIT_DIR`, `GIT_INDEX_FILE` e `GIT_WORK_TREE` apontando para uma isca: no head, 258 testes, 0 falhas, 0 erros, 0 pulados, isca igual byte a byte. Na base o resultado foi o mesmo; essa rodada não separa base de head e vale só como regressão. A prova que separa é a dos ataques acima.

**CI, suíte inteira, contra a base** (run 51432255342, push na develop em `d019399ac`):

- pulados: 1 no head e 1 na base, o mesmo, na parte 5, fora do `test_forge` (`test_pre_push_trava.PrePushTrava.test_duracoes_de_outro_dono_nao_e_tocado`, lido dos artefatos);
- `test_forge`: nenhum teste pulado; `teto de pulados` verde;
- total: 12044 na base e 12060 no head, ou seja, 13 testes que a develop ganhou até `37ccf126` mais os 3 deste PR.

**Permissões e acessibilidade:** n/a (não há tela nem controle de acesso no diff).
