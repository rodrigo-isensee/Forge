---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-selar-premissas
commit: 756a3057eddbdfd33e497fbb9ba6e554381a67cf
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049 (PR 1255, BRIEF-SELAR-CONFERE-PREMISSAS, E1.561)

Escopo: `d2dd4dd2..756a3057` (1 commit de código): `bin/forge-check` (`premissas_do_brief`, `caminhos_que_faltam` extraída de `caminhos_ausentes_do_ler`), `tests/test_selo_e_entrega.py` (classe `SelarPremissas`, 6 casos), `tests/mutantes/v049-selar-premissas.json`, `tests/mutantes/acelera-p2-parte3.json` (V1-8 realinhado), fragmento de changelog. O head da branch avançou só com pareceres (`f0476e06` review, `1dd4defa` segurança); o código é o do `commit:`.

- ci: 756a3057eddbdfd33e497fbb9ba6e554381a67cf vermelho (run 47546810066: `suíte (python 3.12, parte 3/10)`, `test_hooks_volta_corpus.CorpusDaVoltaUnica.test_corpus_nos_dois_hooks`, teto do corpus estourado; mesmo achado do review). O run do head atual `1dd4defa` estava em fila ao fechar este parecer; não vale para o `commit:`.

## Achados
- A1 (bloqueante) tests/apoio_volta_unica.py:297 · CI vermelho no commit testado: o corpus dos hooks passou do teto (bin/forge-check cresceu +43 linhas); é o A1 do review, aqui só confirmado no run 47546810066. Fecha com a medida nova gravada no padrão.
- A2 (recomendado) bin/forge-check:10303 · PR_NA_PROVA exige o número logo após a ação: `gh pr checks --watch 9` não é lido (escapa da conferência) e `gh pr view 1255 -R outro/repo` é lido contra o PR errado. Aceitar flags antes do número ou avisar.
- A3 (recomendado) bin/forge-check:10327 · os ramos `/.forge-contrib/wt/` e `/tmp/` da dispensa e o `c.removeprefix("./")` não têm caso de teste; só a linha do ramo `declarado` e as existentes são cobertas (confirma A3 do review).

## Critério → teste → resultado
Obrigação: BRIEF-SELAR-CONFERE-PREMISSAS (cartão); sem `CA-n` de UX (ferramenta interna).
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| PR da prova diferente do PR da `Branch:` reprova | `SelarPremissas.test_pr_da_prova_que_nao_e_o_da_branch_reprova` | número errado | passou (cai na base) |
| PR igual sela, sem linha `premissa:` | `test_pr_da_prova_igual_ao_da_branch_sela` | número igual (limite do falso positivo) | passou (já verde na base: guarda de não regressão) |
| branch sem PR reprova | `test_pr_da_prova_sem_pr_na_branch_reprova` | PR ausente | passou (cai na base) |
| `gh` sem rede só avisa | `test_gh_sem_rede_so_avisa` | falha da API | passou (cai na base) |
| caminho inexistente no `Entregar` reprova | `test_caminho_inexistente_no_entregar_reprova` | entrada inválida | passou (cai na base) |
| caminho criado pela entrega, existente, só na ref, da sonda ou do achado sela | `test_caminho_criado_pela_entrega_ou_existente_sela` | dispensas e ref da branch | passou (já verde na base: não regressão) |
| extração preserva o veredito do `Ler` | `tests.test_citacao_p2` (inclui V1-8) | `(novo)` do Ler | passou |

## Cenários e resultado real
- Vermelho antes do verde: `bin/forge-testes --vermelho` sobre o módulo inteiro (`test_selo_e_entrega`) não terminou aqui (processo some com o fim da chamada do Bash, saída vazia; sem veredito, não vale como vermelho). Feito à mão: cópia em `$TMPDIR` com `git checkout d2dd4dd2 -- bin/forge-check` (código da base, testes do head), `python3 -m unittest tests.test_selo_e_entrega.SelarPremissas`: `Ran 6 tests`, `FAILED (failures=4)`: `test_caminho_inexistente_no_entregar_reprova`, `test_gh_sem_rede_so_avisa`, `test_pr_da_prova_que_nao_e_o_da_branch_reprova`, `test_pr_da_prova_sem_pr_na_branch_reprova`; os outros 2 passam na base por serem de não regressão.
- Verde no head: `FORGE_SUITE_PROCS=1 python3 -m unittest tests.test_selo_e_entrega.SelarPremissas tests.test_citacao_p2`: `Ran 30 tests`, `OK`.
- Bordas lidas na regex (sonda local): `gh pr checks 9`, `gh pr view #12`, `gh  pr  merge 0123` casam; `gh pr checks 9a`, `gh pr checks melhoria/x` não casam (certo); `--watch 9` não casa (A2).
- Cobertura das linhas mudadas: tudo coberto por teste, exceto os ramos de A3 e o caso `branch` vazio (`if citados and branch`), que o brief sempre preenche.
- Mutantes: nenhum rodado aqui (a mutação é do CI); a spec `tests/mutantes/v049-selar-premissas.json` tem 7 mutantes (SP-M1 a SP-M7), um por linha de guarda, e confere com o diff.
- Acessibilidade e E2E: n/a (sem interface).
