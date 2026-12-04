---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-g2-c2-catraca
commit: 9cfda302a9e4597bea6597182d3aef707268d9de
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-03
---
# Review: v049 (E1.72, PR 1160, revalidação da volta E1.66)

Delta lido (`forge-check parecer delta`, intervalo `1f689684..2ca602f3`): no domínio só `tests/test_forge_vigia.py` (+2 −1) e `tests/mutantes/v049-g2-c2-catraca.json` (+10, M3), ambos do commit 9cfda302; o 2ca602f3 só toca `docs/security/`. O resto segue como no aprovado E1.61 (abaixo). Instância diferente da autora.

## CI
- ci: 9cfda302a9e4597bea6597182d3aef707268d9de verde

`gh run list --commit 9cfda302`: CI 47244265278, Catraca 47244265136 e Obsoletas 47244265149, todos `completed success`. No head 2ca602f3 (descendente só com o parecer da segurança), `gh pr checks 1160` com tudo em pass fora `bateria (espera parecer)`, que espera o parecer (PARECER-LE-O-CI). A suíte inteira não foi rodada aqui.

## Leitura do delta
- `tests/test_forge_vigia.py:443-444`: `assertNotIn` de `strategy` e `matrix` no texto inteiro dos jobs troca a âncora de linha `^    strategy:`. Pega a grafia entre aspas, o espaço antes dos dois pontos e a forma em fluxo, que a asserção anterior deixava passar (o A2 da segurança na E1.63). O lado ruim é só falso vermelho se um comentário nos jobs citar a palavra, o lado seguro para uma guarda de R-CUSTO; hoje o texto dos jobs não traz nenhuma das duas.
- `tests/mutantes/v049-g2-c2-catraca.json`: M3 põe `"strategy":` entre aspas após `timeout-minutes: 10` (âncora única, linha 34), ligado ao teste da exceção; uma guarda mudada, um mutante a mais, total 3 (abaixo de 8).
- Commit: Conventional Commits em português, um por mudança.
- Segurança: o parecer do `security-engineer` (E1.70, head 9cfda302) fecha o A2 pelo `assertNotIn`; citado, não refeito.

## Mutantes
Carga 7.79 (< 8). `bin/forge-mutante --processos 1 tests/mutantes/v049-g2-c2-catraca.json` na cópia (árvore de código igual à do 9cfda302): `M1 · morreu · .github/workflows/catraca.yml:34`, `M2 · morreu · .github/workflows/catraca.yml:100`, `M3 · morreu · .github/workflows/catraca.yml:34`, rc=0. Nada gravado na árvore.

## Parecer
Aprovado. A guarda da exceção do C1 agora recusa `strategy`/`matrix` em qualquer grafia, e os três mutantes declarados morrem com o CI do head verde.

---

# Review anterior (E1.61, PR 1160, revalidação da volta E1.60)

Delta lido (`forge-check parecer delta`, intervalo `47fe547d..1f689684`): no domínio só `tests/test_forge_vigia.py` (+3 −1) e `tests/mutantes/v049-g2-c2-catraca.json` (novo). O resto segue como no parecer E1.53 e no aprovado E1.35 (abaixo). Instância diferente da autora.

## CI
- ci: 1f689684b983c72da5dc4cd6ce72985dbf150982 verde
- suíte: 1f689684b983c72da5dc4cd6ce72985dbf150982 rc=0 módulos=test_forge_vigia,test_ci_workflow

`gh pr checks 1160` no head 1f689684: CI run 47240529541 e Catraca run 47240529598, checks concluídos em pass, fora os que esperam parecer ou rótulo (PARECER-LE-O-CI). Afetados à mão: `python3 -m unittest tests.test_forge_vigia tests.test_ci_workflow`, 48 testes, OK; a suíte inteira não foi rodada aqui.

## Leitura do delta
- `tests/test_forge_vigia.py:443`: `assertEqual(re.findall(r"^    strategy:", jobs, re.M), [])` barra `strategy:` no nível de job dos dois jobs, em bloco ou na forma `{matrix: ...}`. Fecha o A1 da E1.53: a sonda S5 de lá é o mutante M2, que agora morre.
- `tests/test_forge_vigia.py:433-436`: a docstring diz "somando até 15" e cita `strategy`/`matrix`, igual às asserções. Fecha o A2.
- `tests/mutantes/v049-g2-c2-catraca.json`: M1 (matriz no job `conferencia`, âncora `timeout-minutes: 10`) e M2 (no job `catraca`, âncora `timeout-minutes: 5`); cada âncora aparece uma vez no `catraca.yml` (linhas 34 e 100), um mutante por job, os dois ligados ao teste da exceção.
- Commit: Conventional Commits em português, um por mudança.
- Segurança: o parecer do `security-engineer` (E1.63, mesmo head) reprova pela grafia alternativa da chave (`"strategy":`, `strategy :`); fica com aquele portão, citado e não refeito.

## Mutantes
Carga 7.20 (< 8). `bin/forge-mutante --processos 1 tests/mutantes/v049-g2-c2-catraca.json` no head: `M1 · morreu · .github/workflows/catraca.yml:34`, `M2 · morreu · .github/workflows/catraca.yml:100`, rc=0. Nada gravado na árvore.

## Parecer
Aprovado. A1 e A2 da E1.53 corrigidos; a exceção do C1 fica presa ao arquivo leve, sem matriz, e os dois mutantes declarados morrem.

---

# Review anterior (E1.53, PR 1160, revalidação da volta E1.52)

Delta lido (`forge-check parecer delta`: `tests/test_forge_vigia.py` mudou depois do parecer): commit 47fe547d, só `tests/test_forge_vigia.py` (+16). O resto segue aprovado no head cf9d92f7 (E1.35, abaixo). Instância diferente da autora.

### CI (47fe547d)
ci: 47fe547daf1869bb8de6d67f17f99ee983020194 verde; suíte rc=0, módulos=test_forge_vigia,test_ci_workflow

Runs do head 47fe547d: CI 47235479647, Catraca 47235479605 e Obsoletas 47235479626, todos `completed success`. Afetados à mão: `python3 -m unittest tests.test_forge_vigia tests.test_ci_workflow`, 48 testes, OK; a suíte inteira não foi rodada aqui.

### Leitura do delta
- `tests/test_forge_vigia.py:428-429`: a exceção do C1 vale só para `ready_for_review` em `catraca.yml`; `converted_to_draft` segue proibido nela (S1) e `ready_for_review` nos outros workflows (S4). Sem a exceção, o C1 fica vermelho no head (S2): a guarda tem efeito.
- `tests/test_forge_vigia.py:432-444`: o teste novo prende a lista de jobs, os dois `timeout-minutes` (soma até 15), `runs-on` fixo, sem `uses:` de job e o `needs` único; terceiro job pesado cai (S3). Mas `strategy:`/`matrix:` num job existente passa (S5), e o corpo do PR declara a matriz coberta: A1.
- Docstring (linha 435) diz "cada um até 10"; a asserção é a soma até 15 (10 e 5 hoje): A2.
- Rótulo `afrouxa-regra`: o C1 fica mais largo num arquivo, sem item de `invariantes` tocado; com A1 corrigido, a exceção fica presa ao arquivo leve e não pede o rótulo.
- Commit: Conventional Commits em português, um por mudança. Segurança: o parecer do `security-engineer` (E1.55) reprova pelo mesmo ponto; citado, não refeito.

### Achados da E1.53 (corrigidos na E1.60)
A1 (bloqueante) tests/test_forge_vigia.py:438 · A exceção do C1 não barra `strategy:`/`matrix:` num job existente da catraca.yml: a matriz multiplica a conferência no ready_for_review e o teste passa (S5), contra o ataque "matriz" que o corpo diz coberto. Correção: exigir zero `^    strategy:` nos jobs.

A2 (recomendado) tests/test_forge_vigia.py:435 · A docstring diz `timeout-minutes` até 10 em cada job; a asserção confere a soma até 15. Alinhar o texto à asserção, ou asserir cada um até 10.

### Sondas
- S1 · `converted_to_draft` somado aos tipos do catraca.yml · espera: C1 falha · obtido: FAILED (failures=1)
- S2 · mutante: `if t == "ready_for_review" and arq.name == "catraca.yml":` trocado por `if False:` · espera: C1 falha no head · obtido: FAILED (failures=1), morto
- S3 · terceiro job `pesado` com `timeout-minutes: 360` no catraca.yml · espera: teste novo falha · obtido: FAILED (failures=1)
- S4 · `ready_for_review` nos tipos do ci.yml · espera: C1 falha · obtido: FAILED (failures=1)
- S5 · `strategy: matrix: n: [1..8]` no job `catraca`, depois do `timeout-minutes` · espera: teste novo falha · obtido: OK (passa)

### Parecer
Sondas numa cópia em `$TMPDIR` (`git archive` do head), carga 2.27 (< 8); nada gravado na árvore.

Reprovado pelo A1: a guarda de R-CUSTO que justifica a exceção deixa passar a matriz, que o próprio corpo do PR diz cobrir. Correção de uma asserção; na volta, revalido só o delta.

---

# Review anterior (E1.35, head cf9d92f7, aprovado)

Diff revisado: `88c4886e..cf9d92f7` (2 commits, 3 arquivos, +19 −1).

### CI (cf9d92f7)
ci: cf9d92f79fc2a8c9deba7036a253126b151f00fb verde; suíte rc=0, módulos=test_ambiente_git,test_apoio_sandbox,test_arvore_testada,test_catraca,test_catraca_limpeza_nao_cancela,test_catraca_rotulo_nao_cancela,test_changelog,test_ci_local,test_ci_workflow,test_cobertura,test_comparar,test_doutor,test_espera_amarela,test_fechar,test_forge,test_forge_mutante,test_forge_pareceres,test_forge_testes,test_hook_erro_libera,test_hooks,test_hooks_volta_corpus,test_modelo_ci,test_modelos_projeto,test_oraculo_sempre_atual,test_oraculo_v047,test_pre_envio_brief,test_pre_push_afetados,test_pre_push_trava,test_revisor_wt,test_suite_partes,test_testes_tocados,test_validar_yaml_workflow,test_vigiar_ci

Suíte dos afetados: `bin/forge-testes --base 88c4886e` no checkout de cf9d92f7, 3109 testes em 33 módulos, 4 processos com rc 0, `OK (skipped=16)` (pulos do sandbox). O `forge-testes` saiu com 1 só pelo passo da catraca (R-CONFORMIDADE: o `catraca.yml` pede o rótulo `afrouxa-regra` do dono), fora dos testes.

`gh pr checks 1160` no head cf9d92f7: runs 47204235518 (CI) e 47204235153 (Catraca), `headSha` cf9d92f7, `conclusion: success`; suíte 10/10, instalação (python 3.14), teto de pulados, verificações longas e `catraca (conferência)` em pass. Pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo (PARECER-LE-O-CI); a suíte inteira não foi rodada aqui.

### Leitura
- `.github/workflows/catraca.yml:8`: `ready_for_review` somado aos tipos do `pull_request`. O job não lê `github.event.action` nem `draft`; o evento só dispara de novo a mesma conferência sobre o mesmo head, sob o grupo de concorrência único por PR com `cancel-in-progress: false`. Continua só `pull_request` (sem o de contexto da base) e só leitura. Faz o que o C2 pede, nem mais.
- `.github/workflows/ci.yml:26` intocado: o CI pesado não roda no evento novo (R-CUSTO), e o teste P5 o prende.
- `tests/test_ci_workflow.py:192-205`: dois testes de comportamento do arquivo de configuração (a lista de tipos é lida e comparada por item, não por substring da fonte inteira). Guardas de código mudadas: nenhuma (só a lista de gatilhos), sem mutante declarado a exigir.
- `changelog.d/v049-g2-c2-catraca.md`: fragmento presente, seção `Alterado`.
- Tamanho (H1): 1 linha de código, um comportamento.
- Commits: Conventional Commits em português, um por mudança.
- Segurança e custo de pipeline: pareceres do `security-engineer` (E1.37) e do `devops-engineer` (E1.38), citados, não refeitos.

### Mutantes
Carga 6.38 (< 8). Sondas à mão numa cópia em `$TMPDIR` com os dois testes novos (`python3 -m unittest tests.test_ci_workflow.CatracaNoReadyForReview`):
- M1: `ready_for_review` tirado do `catraca.yml` · `test_p5_catraca_roda_no_ready_for_review` FAIL (morto).
- M2: `ready_for_review` posto no `ci.yml` · `test_p5_ci_nao_roda_no_ready_for_review` FAIL (morto).
No head, os 2 testes passam (OK).

### Parecer
Aprovado. Mudança de uma linha no gatilho da catraca, presa pelos dois testes P5 (os dois mutantes morrem), CI do head verde.
