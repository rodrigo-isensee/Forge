---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-catraca-tres-pareceres
commit: 0852ebdf22ddfd7da68d61bafb67b8d2797c3307
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: v048 E14.747 (E14.727, três pareceres em todo PR para a develop), 1ª rodada do #1057 no 0852ebdf

## Gatilhos
Gatilhos: controle do Forge (a catraca, modo pareceres do check exigido `bateria`)

## Achados
- A1 (bloqueante) tests/catraca.py:2198 · a regra dos três vale só com base_ref develop; o mesmo head num PR irmão para outra base (ou o PR aberto em outra base e depois redirecionado à develop, ci.yml:25 sem `edited`) deixa o check `bateria` verde no sha e o merge na develop passa sem os três (S1)

## Sondas
- S1 · catraca.py --modo pareceres --base 0852ebdf --head <um commit qualquer sobre o 0852ebdf que só toca agents/jarvis.md, sem parecer> --ramo=melhoria/sonda-x, com --base-ref develop e com --base-ref melhoria/lixo · espera: rc 3 nas duas (mesmo head, sem parecer) · obtido: develop rc 3, melhoria/lixo rc 0

## Detalhe dos achados
Diff lido inteiro (`git diff cb885d9a...0852ebdf`, 4 arquivos): `tests/catraca.py:2178-2233`, os testes e mutantes da catraca e o fragmento do changelog.

**O que está certo:** `exigir_os_tres` troca `exigidos_do_pr` só na instância do módulo carregada por esta chamada (`tests/catraca.py:2002-2008` carrega uma nova a cada `forge_check()`); o `cmd_pr` (`bin/forge-check:2215`) lê o nome pelo global do módulo, então a troca vale e não vaza para o `bin/forge-check` de quem roda à mão. Na develop, todo arquivo do diff conta (`:2199`), o QA deixa de ser filtrado (`:2209`), PR sem pedido cai em `sem_parecer` (espera amarela) e reprovado sai 1. As exceções que sobram são as previstas: diff vazio (`:2204`) e o Dependabot só com troca de SHA de `uses:` (`:2319`, autor vindo de `pull_request.user.login`, que o autor do PR não forja). Fork recusa antes (`:2093`); a develop não está em `PROMOCOES`, então `promocao_aceita` não abre nada. Rodei os 15 testes novos e os ajustados (`-k sem_arquivo_sensivel`, `seguranca_ausente_sem_gatilho`, `toca_hooks_sem_qa`): OK.

**A1, caminho de ataque:** quem pode abrir PR no repositório (o bot do time ou um agente que quer pular os pareceres) tem um head H sem os três pareceres. O PR A (H para a develop) fica em espera. Ele abre o PR B com o mesmo head H para uma base qualquer (`melhoria/lixo`). O `ci.yml` roda para B com `BASE_REF=melhoria/lixo` e, para diff sem caminho de `SENSIVEIS` (agentes, skills, docs, testes), a catraca sai 0 (S1). O agregador de B grava o check `bateria` em success no sha H. A proteção da develop exige `bateria` por sha, não por PR, então o PR A pode ser mesclado. O comentário em `.github/workflows/ci.yml:620` já admite o "`bateria` verde já no head (mesmo sha, outra base)", mas só trata o caso em que o verde chega antes. Variante sem segundo PR: abrir A com base `melhoria/lixo`, esperar o verde e editar a base para develop. O `ci.yml:25` não reage a `edited`, e o `catraca.yml` reage mas não roda o modo pareceres. Com caminho em `SENSIVEIS`, a outra base ainda pede o review, mas não o QA nem a segurança. O `bin/forge-fechar` não cobre a falta, porque o `forge-check pr` dele segue a classe, não os três (o `exigir_os_tres` não muda o `bin/forge-check`). Severidade: média (pula um portão do time sem credencial nova, sem dano direto fora do repositório). Esforço P. Dono: o autor da E14.727.

**Correção mínima:** no `_pareceres_e_espera`, a regra dos três vale para toda base que não é promoção (`base_ref not in {"homolog", "main"}`, as bases de `PROMOCOES`), não só para `develop`: na homolog continua review e QA, e a main não recebe PR fora da promoção (degrau). Assim, o verde de `bateria` em qualquer PR do mesmo sha também exige os três. Teste: o S1 com `--base-ref melhoria/lixo` precisa sair 3, mais um mutante que volta a `== "develop"`. Recomendo também, ao `devops-engineer`, `edited` nos `types` do `ci.yml:25`, para o check ser refeito quando a base muda. Isso não basta sozinho, porque o PR irmão segue aberto.

**CI do #1057 no 0852ebdf:** as 5 partes da suíte, os passos, as verificações longas, a instalação, o teto de pulados e a árvore provada estão verdes. `bateria (pareceres)` está verde em espera (sem parecer). `catraca (conferência)` e `catraca` estão vermelhos: falta o rótulo do dono para `tests/catraca.py`, que é espera, e falta preencher `## Projeto de origem` e `## Como medir` no corpo do PR (R-CONTRIB), que é defeito do texto do PR, não do código. Por isso este parecer não traz a linha `- ci:`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usei git, a biblioteca padrão e o `gh` só para ler checks e logs. A sonda S1 rodou numa cópia local descartável, com um commit que nunca foi enviado. O linter e o auditor de workflows não estão no ambiente (lacuna). Não rodei o detector de segredos, porque o diff não traz credencial.
