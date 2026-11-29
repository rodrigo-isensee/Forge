---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-ci-sem-repetir
commit: 3c0992b518c983e0fbd7058b1f60a35f18b0ae13
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 E14.489 (CI-SEM-REPETIR), PR #1015, revalidação da volta 1 até cfad452c

## Gatilhos
Gatilhos: workflow de CI (o passo que decide pular a suíte exigida), dados lidos da API do GitHub como prova, controle do Forge (check exigido `bateria`)

- ci: 3c0992b518c983e0fbd7058b1f60a35f18b0ae13 verde (run 46289138348, as 5 partes e o teto de pulados rodaram a suíte inteira); head cfad452c verde no run 46292046920, que reaproveitou a suíte (envio só de parecer, o DEPOIS medido)

## Achados
- A1 (bloqueante) .github/workflows/ci.yml:281 · a exclusão confere a citação em tests/ pelo caminho inteiro, mas test_decisor.py:208 monta o caminho por partes: apagar ou mudar docs/security/release-0.47.15.md ou heredoc-donos.md (2 dos 4 arquivos do A2 anterior) reaproveita o verde e o teste quebrado não roda (S1, S2).

## Sondas
- S1 · o laço da ci.yml:280-282 copiado para um script, no cfad452c, com os caminhos docs/security/release-0.47.15.md e docs/security/heredoc-donos.md · espera: suite roda (so_parecer=false) · obtido: REAPROVEITA para os dois
- S2 · cópia do cfad452c, `git rm docs/security/release-0.47.15.md`, commit, rodar tests.test_decisor.ConfirmacaoDaSeguranca.test_parecer_de_outro_item_ja_na_develop_vira_pergunta · espera: OK · obtido: FAILED (failures=1, assertTrue(original.is_file()))

## Detalhe dos achados
Delta lido: `forge-check parecer delta` no intervalo 6d3fdc2a..cfad452c. No domínio: `.github/workflows/ci.yml` e `scripts/ci-reaproveita.py`, lidos inteiros. Fora do domínio: o teste do workflow, os mutantes, o doc de tempos, o índice e o fragmento do changelog. Os commits 73af0ffc e cfad452c, depois do Revisar-sha, tocam só `docs/devops/ci-tempos.md`.

Estado dos achados anteriores (parecer de 6d3fdc2a, no git):
- **A1 anterior (base de outro momento): corrigido.** O job `arvore` de todo run de PR envia o artefato `base-<base.sha do evento>-<tentativa>` (`ci.yml:294-305`). O reaproveitamento exige esse artefato, não expirado, no run escolhido (`ci.yml:287`, `scripts/ci-reaproveita.py:22`). Sem o artefato, `provada=false`. Um fork não falsifica o artefato: o run só é aceito com `head_repository.full_name` igual ao repositório (`ci-reaproveita.py:16-17`), e o artefato pertence ao run que o enviou. Outro workflow também não: o filtro exige `path == .github/workflows/ci.yml`. Um run de outro PR com o mesmo head e a mesma base testou a mesma combinação, então não há ganho para quem ataca. Só quem altera o próprio `ci.yml` poderia forjar o nome, mas esse já desliga a suíte direto, e isso é coberto pela revisão protegida do workflow. Fora disso, o filtro fecha em caso de falha: JSON inválido, chave ausente ou subcomando desconhecido imprimem vazio, e o shell exige `^[0-9]+$`, `1` e `6`. Nenhuma permissão nova (`actions: read` já existia), ação fixada por SHA e nenhum custo novo (R-CUSTO). O run do Revisar-sha gravou `base-6cf0da50…-1`, a base do brief.
- **A2 anterior (arquivo lido pela suíte): corrigido em parte, segue como o A1 desta rodada.** Agora reaproveita só `.md` direto nas 4 pastas de parecer, sem `_` no início, fora de subpasta (o que exclui `ameacas/` e `aceites/`) e sem `docs/pedidos`. Nome com caractere estranho sai entre aspas no `--name-only` e falha o padrão, o que fecha. Pela S1, `_modelo.md` e `pp1-pre-push.patch` já rodam a suíte. A falha está na citação: `grep -rqF -- "$f" tests/` procura o caminho inteiro, e `tests/test_decisor.py:207-208` cita `release-0.47.15.md` e `heredoc-donos.md` só pelo nome, com o caminho montado como `RAIZ / "docs" / "security" / nome`. O teste do workflow (`tests/test_ci_workflow.py:115-121`) cobre só a citação pelo caminho inteiro (`citado.md`).
  Caminho: o papel de segurança ou qualquer envio do mesmo repositório altera ou apaga um desses pareceres num envio só de parecer. A suíte é pulada, a `bateria` fica verde e o `--do-pr` do push na develop aceita a mesma árvore sem rodar a suíte. A develop fica vermelha com todos os checks verdes. Isso fere o "nenhum envio reaproveita verde de arquivo lido pela suíte" do brief. O passo de neutralidade e referências (`ci.yml:428-429`) não cobre esse teste. Severidade: média.
  Correção mínima: conferir também o nome do arquivo, `grep -rqF -- "${f##*/}" tests/`, que já inclui o caminho inteiro. Hoje, 20 nomes de parecer aparecem em `tests/`, e 2 deles são lidos da raiz. Rodar a suíte por um nome curto citado só em fixture é falha fechada e custa só tempo. Acrescentar ao teste do workflow um caso com o caminho montado por partes (só o nome em `tests/`), esperando `provada=false`. Esforço P. Dono: devops-engineer (workflow protegido; quem envia é o dono).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usei o git, a biblioteca padrão e o `gh` só para ler runs, jobs e artefatos. As sondas rodaram numa cópia descartável. O linter e o auditor de workflows não estão no PATH (lacuna registrada). Não rodei o detector de segredos, porque o delta não traz credencial.
