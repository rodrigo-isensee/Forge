---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-selar-premissas
commit: 9ab70e653b8916513472e000c6d7eef5888e71e3
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049 (PR 1255, BRIEF-SELAR-CONFERE-PREMISSAS, E1.561)

Escopo: `d2dd4dd2..756a3057` (1 commit de código): `bin/forge-check` (`premissas_do_brief`, `caminhos_que_faltam` extraída de `caminhos_ausentes_do_ler`), `tests/test_selo_e_entrega.py` (classe `SelarPremissas`, 6 casos), `tests/mutantes/v049-selar-premissas.json`, `tests/mutantes/acelera-p2-parte3.json` (V1-8 realinhado), fragmento de changelog. O head da branch avançou só com pareceres (`f0476e06` review, `1dd4defa` segurança); o código é o do `commit:`.

- ci: 9ab70e653b8916513472e000c6d7eef5888e71e3 verde

## Revalidação (volta 3, delta 80edd027..9ab70e65, junção da develop 2aebb533, E1.668)
Delta lido por `forge-check parecer delta`: `MEDIDA_DO_CORPUS` 7151272 -> 7170397 em `tests/apoio_volta_unica.py`, prova JUNÇÃO em `tests/provas/v0479-corpus-custo.md` (soma exata: +1106 do PR 1255 sobre os +19125 do PR 1256, +0,283% sobre 7150166, na alçada de 0,5%; subprocessos iguais, 6816) e o código do `bin/forge-check` que veio da develop (PR 1267, fora do caminho dos hooks). Aviso do delta: a base dele estava atrasada, por isso listou código da develop no domínio.
- Parte 3/10 (`test_corpus_nos_dois_hooks`) e as outras 9 partes verdes no head 9ab70e65; `teto de pulados`, `bateria (passos)` e `instalação` verdes. `catraca` e `catraca (conferência)` do 9ab70e65 vermelhos (esperam parecer; fora da leitura do CI). O rótulo afrouxa-regra é do dono e não reprova.
- Achados anteriores (A1 a A3) seguem fechados; defeito novo no delta: nenhum.
- Testes afetados, 1 processo: `FORGE_SUITE_PROCS=1 python3 -m unittest tests.test_selo_e_entrega.SelarPremissas tests.test_citacao_p2`: `Ran 34 tests`, `OK` (com o código da develop junto). Mutantes: no CI.
- O head remoto avançou para e01eb439 só com o parecer de review (docs/reviews).

## Revalidação (voltas 1 e 2, delta `756a3057..80edd027`, E1.635)
Na 1.ª rodada (head 756a3057) o parecer reprovou com A1 (bloqueante, corpus), A2 e A3 (recomendados). Delta lido por `forge-check parecer delta`: `bin/forge-check` (`PR_NA_PROVA`, `O_QUE_A_ENTREGA_CRIA`, `valida`), `tests/apoio_volta_unica.py`, `tests/provas/v0479-corpus-custo.md`, `tests/test_selo_e_entrega.py` (+4 casos), specs de mutantes (SP-M5 a SP-M7 ajustados, `-2.json` novo com SP-M8 a SP-M14), changelog.
- A1 fechou: medida nova 7151272 gravada em `MEDIDA_DO_CORPUS`, com prova em `tests/provas/v0479-corpus-custo.md`; as 10 partes `suíte (python 3.12, parte n/10)` verdes no run 47574255557 (head 80edd027).
- A2 fechou: `test_pr_com_opcao_antes_do_numero_ou_url_e_conferido` cobre `--required 9`, `-R o/r 9`, URL `/pull/9` e `--watch 9` (4 subTests, todos reprovam com "o PR da branch é #7").
- A3 fechou: `test_copia_de_trabalho_e_tmp_no_entregar_sao_dispensados` cobre os ramos `/.forge-contrib/wt/` e `/tmp/`; SP-M9 e SP-M10 apontam para ele.
- Motivo do vermelho da catraca (run 47571434132, log): `R-QA: guarda de bin/forge-check mudada sem mutante declarado` nas linhas 10355, 10356, 10358 e 10366. Correspondem a SP-M11 (`valida = ... if branch`), SP-M12 (`int(a or b)`), SP-M13 (`valida`) e SP-M14 (`not LINHA_DE_ARQUIVOS.match(l)`), declarados em 80edd027; catraca verde no head (run 47576753351).
- `bin/forge-mutante --cobertura --base d2dd4dd2`: rc=0, nenhuma linha "sem mutante"; os 14 trechos `de` das duas specs existem uma vez em `bin/forge-check`. Os mutantes rodam no CI, não aqui.
- Defeito novo no delta: nenhum. A `Branch:` com hífen inicial não chega ao `gh` (`test_branch_que_vira_opcao_do_gh_so_avisa`; o `gh` falso registra o argv).
- Teste afetado, 1 processo: `FORGE_SUITE_PROCS=1 python3 -m unittest tests.test_selo_e_entrega.SelarPremissas`: `Ran 10 tests`, `OK`.

Abaixo, o parecer da 1.ª rodada (histórico).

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
