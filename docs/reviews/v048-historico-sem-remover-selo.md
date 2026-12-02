---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-historico-sem-remover-selo
commit: 91ca41499d8a880e966e0156e39a4197e677e8ea
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-02
---
# Review: v048 (HISTORICO-SEM-REMOVER-SELO, PR 1128, 1ª rodada, E14.1275)

- ci: 91ca41499d8a880e966e0156e39a4197e677e8ea verde

## Achados
- A1 (recomendado) hooks/conformidade.py:2995 · `forge_check_grava` confere o destino fictício `docs/pedidos/pedido.md`; com a trava nova, se existir um pedido chamado `pedido` com linha protegida, `forge-check anotar` de QUALQUER pedido recusa (sonda: rc 2). Use um nome que não seja de pedido (ex.: `.forge-check-destino`).
- A2 (recomendado) tests/test_historico_sem_remover_selo.py:69 · `LIVRES` não tem o `forge-check anotar` sobre pedido com linha protegida, que é o caminho que a própria recusa manda usar; incluir o caso (e o `brief gerar --gravar`, que arquiva etapas) guarda o fluxo legítimo contra regressão.

## Parecer
Aprovado. O diff fecha o furo do A3 da segurança no #1127: Write, Edit e MultiEdit são conferidos pelo multiconjunto das linhas protegidas antes e depois da edição aplicada ao arquivo de hoje. A edição que o hook não lê recusa (falha fechada). O Bash que escreve num pedido com linha protegida recusa sem modelar o efeito, e isso vale também como trava na sessão do Forge. O código é legível, cada função tem um propósito e há 85 linhas de código contra o `Base-sha` 41d07b80 (82 em `hooks/conformidade.py`, 3 em `bin/forge-testes`), um comportamento só. Cabe no teto H1.

Fluxo legítimo, conferido por sonda no hook com o fixture do teste (pedido com selo, conferida, parecer e decisão): seguem livres `forge-check anotar p1 --tipo nota` (também `bin/forge-check`), `forge-check brief gerar --gravar`, `bin/forge-fechar p1 --ref ...`, `cat`/`grep`/`sed -n`, leitura por `python3 -c`, `cp` do pedido para fora, `git add`, `git switch`, `git stash` e o Write que só reordena (o multiconjunto não muda). O arquivamento de etapas (`arquivar_etapas_fechadas`, `bin/forge-check:9000`) roda dentro do `forge-check brief gerar`, fora do alcance do hook, e não tira linha do Histórico nem decisão. Recusam, como o `docs/hooks.md` declara: `>>`, `git mv`, `git rm` e `git restore` do pedido. Não há agente nem skill que acrescente ao Histórico por `>>` ou por Python em linha (procurei em `agents/`, `skills/`, `bin/`, `scripts/`, `templates/` e `docs/regras/`), então a recusa do `>>` não quebra nenhum fluxo documentado. O único falso positivo achado é o A1, que é raro.

Corpus (+544 passos): a conta fecha. 6719304 + 544 = 6719848 (+0,008%), e o total sobre 5897219 é 11,01%. A prova em `tests/provas/v0479-corpus-custo.md` lista o que saiu do caminho comum entre a 1ª versão (+2262, reprovada no run 46808561326) e o corte. É decisão do time, abaixo de 0,5%, como a autorização do dono de 27/11 permite. A parte 3/10 da suíte, onde fica a medida, passou no run 46817283413. A mesclagem da develop antes do merge se justifica pela dependência do teto do corpus (`R-FLUXO`).

Mutante de `tests/mutantes/v0432-integracao-4.json` que nega `"content" in entrada` (hooks/conformidade.py:1627): o `de` `    if "content" in entrada:` aparecia 2 vezes em 4e51cb4f, o que deixaria esse mutante ambíguo. Em 619aed53 o ramo do Edit passou para `if "content" not in entrada:`, e agora o trecho aparece 1 vez, na mesma linha de `acrescenta_linha_de_portao` da base. O mutante do Write inteiro (hooks/conformidade.py:1681) foi realinhado ao trecho novo. A `catraca (conferência)` passou no head.

Arquivos fora do brief: `tests/apoio_volta_unica.py` só troca a medida e acrescenta o comentário de origem, no mesmo formato das anteriores. A prova acrescenta a seção nova sem mexer nas anteriores. `docs/hooks.md` descreve a trava, o que recusa e o que fica livre, inclusive os limites aceitos (editor interativo, caminho em variável, link de outro nome). `bin/forge-testes` põe o teste novo em `FORGE_CHECK` e `RODAM_OS_HOOKS`. Tudo isso é coerente com o diff.

Ferramentas, só no diff: `tests.test_historico_sem_remover_selo` deu 3 testes OK (27 abusos, 12 livres e 9 casos na sessão do Forge). Os 16 mutantes de `tests/mutantes/v048-historico-sem-remover-selo{,-2}.json` morreram. `bin/forge-mutante --cobertura --base 41d07b80` cobre todas as linhas de guarda novas, com 2 isentas justificadas (equivalentes). O `--conferir --todas` aponta trechos repetidos em `v0451-n1n3.json`, `v0457-escopo-ponto-3.json` e `z075-prepush-relogio.json`, que já estão na base e não vêm deste PR. Não rodei o mutante da v0432 com `tests.test_hooks`, que passa do teto de 170 s; a catraca do CI o confere. Os commits seguem Conventional Commits em português, com o fragmento em `changelog.d/`. A suíte inteira fica a cargo do CI acima: o run 46817283413 no `91ca4149` está verde, fora `catraca`, que espera os pareceres.
