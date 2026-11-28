---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-bateria-pareceres-amarela
commit: 9e04af0458c8d1b8d521756fb3189dc2937d9fd4
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-28
---
# Review de segurança: v048 (espera amarela da bateria, pareceres; E14.2)

1ª rodada completa no head 9e04af04 (E14.9), diff `9479650b..9e04af04`: `tests/catraca.py`, `tests/test_catraca.py`, `tests/mutantes/v048-bateria-pareceres-amarela.json`, `tests/mutantes/v0481-espera-amarela-3.json`, `changelog.d/v048-bateria-pareceres-amarela.md`.

## Gatilhos
Gatilhos: controle de merge (catraca, modo `pareceres`), arquivo protegido `tests/catraca.py`.

## Resumo
A mudança põe em `velhos` o `reprovado` cujo `commit:`, lido como se fosse aprovado, recebe veredito `commit` do `forge-check` (`veredito_do_parecer`), e então a saída é espera (rc 3) em vez de defeito (rc 1). O rc 3 nunca abre o merge. `espera()` (`tests/catraca.py:2331`) só devolve `ESPERA`. O job `bateria (pareceres)` (`.github/workflows/ci.yml:617-621`) só aceita rc 3 quando o último `bateria` do head não está verde e então renomeia o agregador, de modo que o check exigido `bateria` fica pendente e segue barrando a junção. Nenhum ataque testado chega a rc 0.

Mesmo assim, o requisito da E14.2 ("reprovado do código atual segue rc 1") não se cumpre. O veredito `commit` também sai quando o `forge-check` não sabe qual código foi revisado, e um reprovado do código atual vira amarelo (A1).

Ataques tentados (ordem do dono das 10:08), com sondas locais (harness `EsperaNaoEVermelho`, CLI `--modo pareceres`):
- Parecer forjado com commit antigo real (a base): rc 3. Bate com o critério, porque o código mudou desde aquele commit. Não abre o merge.
- Parecer forjado com commit inexistente: rc 3 (S1, S2). Pela base, era rc 1. Esta é a falha.
- Reprovado reescrito com `commit:` apontando para o commit só de parecer (AQ-5), com o QA aprovado: rc 3 (S3), e o código é o atual. A mesma sonda foi feita pelo code review. Sem o QA aprovado, outra linha do `cmd_pr` mantém rc 1.
- Commit só de documentação depois do reprovado: `README.md` dá rc 1. `docs/x.md` dá rc 3 porque `docs/` é domínio do parecer de review no Forge, e o mesmo commit desatualizaria um aprovado. Um fragmento `changelog.d/` alheio dá rc 3 (`FRAGMENTOS` estritos). Nesses casos o critério é o de sempre e não fica mais fraco.
- Reprovado velho junto com outro reprovado atual (QA, e também revisão de segurança): rc 1 nos dois casos.
- Forja de linha pelo nome de arquivo: `linha_de_espera` (`tests/catraca.py:2104`) só aceita o `dono` tirado dos caminhos reais dos pareceres e exige o prefixo exato da linha do `cmd_pr`. Qualquer outra linha do mesmo parecer continua defeito.

Os 19 testes de `tests.test_catraca.EsperaNaoEVermelho`, entre eles os 3 novos, passaram no clone (rc=0).

## Achados
- A1 (bloqueante) tests/catraca.py:2137 · `veredito[0] == "commit"` aceita também `commit não existe`, `não foi possível comparar`, `não comparei` e o AQ-5: reprovado do código atual com sha inventado ou commit só de parecer sai rc 3 (S1 a S3), contra o requisito da E14.2 e a falha fechada da E47.6

## Sondas
- S1 · hooks/novo.py commitado, review reprovado com `commit: 0000000000000000000000000000000000000000` (inexistente), `--modo pareceres` · espera: rc 1 · obtido: rc 3, `catraca: espera`
- S2 · só docs/x.md alterado, review reprovado com `commit: 0000000000000000000000000000000000000000` (inexistente), `--modo pareceres` · espera: rc 1 · obtido: rc 3, `catraca: espera`
- S3 · hooks/novo.py commitado, QA aprovado commitado, review reprovado com `commit:` = commit só de parecer (código igual), `--modo pareceres` · espera: rc 1 · obtido: rc 3, `catraca: espera`

## Detalhe dos achados
**A1.** Evidência: `tests/catraca.py:2135-2138` toma qualquer `veredito[0] == "commit"` como velho. Em `bin/forge-check`, o mesmo campo `commit` também sai em quatro casos: `commit_de_pareceres_paralelos` (AQ-5, :2241), `commit não existe no repositório` (:937), `não foi possível comparar com` (:940) e `desatualizado: não comparei ... merge simulado` (:958). Caminho de ataque: o autor da branch, ou um parecer malformado, faz o reprovado do código atual sair amarelo ("só falta o parecer"), escondendo um defeito. A junção segue barrada pelo check pendente, então a severidade é baixa. Bloqueia porque é requisito explícito do controle provado por sonda (`R-REVIEW`), não pela gravidade.

Correção mínima: em `pareceres_que_nao_aprovam`, só pôr o caminho em `velhos` quando o motivo do veredito começar por `desatualizado: ` e contiver `mudou depois do parecer` (o domínio mudou depois do commit, que é o caso da E14.2). Os outros quatro motivos seguem defeito: o AQ-5, `commit não existe no repositório`, `não foi possível comparar com ...` e `desatualizado: não comparei ...`. Testes: S1 e S3 como casos de rc 1, cada um com um mutante que o mata. Esforço: P. Dono: devops-engineer (autor da E14.2).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usei só leitura de código e sondas locais no harness do próprio teste. Nenhuma ferramenta externa foi necessária. CI do PR #971 no 9e04af04 quando conferi: `bateria (pareceres)`, `bateria (passos)`, `bateria (verificações longas)`, `bateria (python 3.14)` e a instalação verdes, as 5 partes da suíte ainda em andamento e a `catraca (conferência)` vermelha (arquivo protegido, espera o rótulo). Este parecer não afirma CI verde.
