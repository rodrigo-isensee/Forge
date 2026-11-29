---
tipo: revisao-devops
contrato: 1
pedido: v048
branch: melhoria/v048-ci-sem-repetir
commit: a55f240f6ab5cc3cda108d0d6525d65c5413e07e
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-11-29
---
# Parecer de devops: v048 CI-SEM-REPETIR (PR 1015, E14.596)

- ci: a55f240f6ab5cc3cda108d0d6525d65c5413e07e verde

## Escopo lido
Diff inteiro `origin/develop...a55f240f` em `.github/workflows/ci.yml`, `scripts/ci-reaproveita.py` e `docs/devops/ci-tempos.md`. O run 46298278395 (pull_request, ci.yml, head a55f240f) terminou em success; só pularam os jobs de `push na develop`. O head atual 37ba22b7 difere do Revisar-sha só em docs/reviews, qa e security, e o run 46322202058 dele também está verde (`gh pr checks 1015`, rc=0).

## Pode pular a suíte com código novo?
Não, pelo que li. `provada=true` por reaproveitamento exige tudo isto, e qualquer dúvida deixa `false`:
- evento `pull_request`, base `develop`, ação `synchronize`, head do mesmo repositório, `ANTES` existente no clone (force-push ou sha ausente falha fechado);
- todo caminho de `git diff --name-only --no-renames ANTES HEAD_SHA` casa `^docs/(reviews|qa|security|devops)/[^_/][^/]*\.md$` e nenhum arquivo de `tests/` cita o nome; `ci.yml`, `scripts/`, `tests/`, código, merge da base (que traz arquivos de fora) e renomeação reprovam;
- o run anterior do `ANTES` é de `ci.yml`, concluído e do mesmo repositório; tem o artefato `base-<BASE_SHA>-*` (mesma base, não expirado) e as 5 partes mais o teto de pulados em success;
- a saída do filtro `scripts/ci-reaproveita.py` é validada (`^[0-9]+$`, `= 1`, `= 6`); exceção ou JSON ruim imprime vazio.
- Encadeamento: um run reaproveitado grava jobs "success" com passos pulados, e o seguinte só-parecer o reaproveita de novo; o código continua o do último run que rodou a suíte, porque cada elo exige diff só de parecer. Base que mudou no meio dá artefato diferente e a suíte roda.
- Os testes que leem docs (Neutralidade, Referencias, AntiDuplicacao) rodam no job de pulados quando há reaproveitamento. `bateria`, catraca, pareceres, verificações longas e instalação 3.14 rodam sempre.

## Permissões e segurança do workflow
- `permissions` do workflow `contents: read`; o job `arvore` só soma `actions: read` (já existia). O upload do artefato não pede escopo novo. Nenhum job ganhou escrita.
- Entradas do evento (`BASE_SHA`, `ANTES`, `ACAO`, `HEAD_REPO`) passam por `env:`, nunca interpoladas no `run:`; `$f` é filtrado pelo regex antes de ir ao `grep -F --`. O token fica só no passo que lê a API; o checkout usa `persist-credentials: false`.
- `actions/upload-artifact` fixada por SHA com a tag em comentário (v7.0.2), a mesma já usada nas outras 2 ocorrências; retenção 7 dias.
- Não há `pull_request_target`, `continue-on-error` nem `[skip ci]`; nada escreve na `main` (R-MAIN, R-VERIFY).

## Custo (R-CUSTO)
Zero: runner padrão, artefato de uma linha (poucos bytes, 7 dias) dentro da franquia gratuita, e a chamada de API usa o `github.token`. A mudança reduz minutos: no envio só de parecer as 5 partes saíram em 6 a 8 s (antes 5 a 8 min cada), conforme `docs/devops/ci-tempos.md` (n = 1, a própria nota já ressalva).

## Achados
- A1 (recomendado) .github/workflows/ci.yml:34 · o comentário de CI-NAO-CANCELA lista só reviews, qa e security; envio só de docs/devops pode cancelar o run anterior, e sem run concluído o reaproveitamento cai em suíte cheia (falha fechada, só custo). Alinhar o texto ou a exceção do obsoletas.yml.
- A2 (recomendado) scripts/preparar-estacao.sh:1 · actionlint e zizmor ausentes nesta estação (só shellcheck); o lint de workflow não rodou aqui, vale o CI. Ferramenta ausente é achado; quem instala é o script.
