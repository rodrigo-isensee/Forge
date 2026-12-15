---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.49.9
branch: melhoria/v049-release-0499b
commit: 80ee33d49eb441bb681aad2eea2014928dc09a3c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-15
---
# Review de segurança: release-0.49.9 (E2.4, leva contra a main)

Leva `origin/main` (7e7a8a62) até 80ee33d4, a junção da marca do PR 1503: 20 PRs da develop mais a marca (165 arquivos). Um parecer só para a leva inteira.

Gatilhos: workflow do CI (`ci.yml` jobs de mutação, `diario.yml`), controle de portão (`forge-check entrega`, `checks_ruins`, `forge-testes`, `forge-fechar` P3, `promover-homolog`), escrita fora do sandbox (`forge-copia base`, limpeza do atalho `jarvis`), afrouxamento rotulado (PRs 1486 e 1496).

- ci: 80ee33d49eb441bb681aad2eea2014928dc09a3c verde (push na develop, run 49458892299, CI success; PR 1503 com `bateria` em success no head 1a81eea0)

## O que li
- Os 21 pareceres de segurança da leva estão em `aprovado`. Os `recomendado` que ficaram abertos começam todos por `não explorável:` (v049-brief-gerar-cache A1, v049-copia-clone-base A4, v049-promover-contrato-zero A1, v049-ritmo-pausa-limite A1, v049-testes-sem-mapa A2). Nenhum bloqueante aberto.
- `.github/workflows/ci.yml:810-897` (PR 1447): `mutacao-lista` e `mutacao` usam o evento `pull_request` (nunca `pull_request_target`), `permissions: contents: read`, `persist-credentials: false` e ações fixadas por SHA. O nome da spec vem do diff, filtrado por `[A-Za-z0-9._-]` (o nome fora do padrão reprova em `:837`) e entra no passo por `env:`, nunca interpolado no script. O agregador passa a exigir as duas em success (`:897`), o que aperta a regra. A família de matriz em `bin/forge-check:1811` exige todas as pernas em `pass`; um check extra com o mesmo prefixo não esconde a perna vermelha.
- `.github/workflows/diario.yml:148` (PR 1498): `timeout 900` por spec; sem o `timeout` no runner, falha fechado. Não é check exigido.
- `bin/forge-copia:848-905` (PRs 1487 e 1488): a base de objetos só é escrita fora do sandbox, com origin `https://github.com/<dono>/<repo>`, sem link, com trava, ambiente positivo e só https. O que vem do principal passa pelo `fsck --full` antes do `forge.conferida`. O clone só usa a base conferida, fora do que o sandbox escreve. Os objetos são endereçados pelo hash: a base não troca o conteúdo de um commit pedido.
- `scripts/jarvis:126-141` (PR 1485): a limpeza usa só a `forge-copia` do plugin (`python3 -I`), num projeto com `.forge/wt` real e na raiz do git. A própria `forge-copia varrer` recusa a cópia suja, com commit fora do remoto ou de agente vigente. O `FORGE_LIMPEZA` e o teto são validados antes de abrir o claude.
- `bin/forge-init:75-87` (PR 1478): o `sed` com escape foi trocado por uma substituição única em `python3 -I`, com os valores por argv. Um valor com `{{...}}` ou com metacaractere sai literal, o que fecha uma injeção no modelo.
- `bin/forge-fechar:1876` (PR 1495): sem execução de push na marca (a develop andou), o P3 segue só com aviso. O CI do PR de promoção decide e a junção segue com o dono (`R-MAIN`).
- `scripts/promover-homolog.py:133`, `bin/forge-ritmo` (lstat + `S_ISREG`, só a hora de retomada vai ao quadro), `bin/forge_erros.py` (bytes de um descritor só), `bin/forge-abrir-pr` (aviso), `hooks/agentes.py:1320` (o motivo `branch` sai de um conjunto fechado, sem o nome da branch): só leitura ou aviso, sem fronteira nova.
- Segredos: o diff da leva foi varrido pelas formas de token de forja, chave de nuvem, chave privada e token de chat. Nenhuma ocorrência. Shellcheck limpo em `scripts/jarvis`, `bin/forge-init` e `bin/forge-fechar`.

## Regras afrouxadas (tabela do corpo do PR 1503)
- PR 1486, `R-REVIEW`: confirmo o afrouxamento. `bin/forge-check:3720` e a chamada em `:4423` dão à volta com o portão retomado, sem brief selado novo, um caminho de aceite pelo registro do `parecer publicar` (`:3743`). A barreira do autor da volta (E50.6), o superado e o CR já foram fechados na revisão própria (`docs/security/v049-entrega-volta-pareceres.md`). O que resta não chega ao merge: o registro `pareceres-publicados.jsonl` é a única âncora da conferência de entrega. Ele mora na pasta de controle, protegida por caminho no hook (`hooks/conformidade.py:4802`), com falhas de grafia em cartão (CONTROLE-RUN-GRAFIA). Mesmo assim, a junção lê o status do GitHub da conta dona e falha fechada com uma linha do registro sem status (`bin/forge_pareceres.py:312`). Forjar o registro, então, falseia o registro da entrega, não o portão do merge. Já está em cartão (`docs/kanban/ideias.md:2616` e `:2618`, controle). Não abro achado novo.
- PR 1496, `R-TETO`/`R-QA` só na verificação local: confirmo. `bin/forge-testes:422`: tudo o que não é arquivo no disco segue na suíte completa. O plano do diff (pre-push e `--afetados`) não passa pelo `sem_mapa`. O CI do PR roda a suíte inteira, sem mudança. Decisão do dono de 10/12 18:45.
- PRs 1447, 1491 e 1498: nenhum afrouxamento, como a tabela diz. O 1447 e o 1491 apertam (agregador e catraca de `bin/forge_check_*`). O 1498 dá nome à spec lenta num workflow que não é exigido.

## Riscos aceitos e ferramentas
Sem risco aceito novo: os dois afrouxamentos estão rotulados e seguem a decisão do dono, que o PR `homolog` → `main` leva na tabela. Ferramentas usadas: git, gh (leitura) e shellcheck. A ferramenta de segredos, a de dependências, o SAST e os linters de workflow não estão no PATH (lacuna; os passos do CI cobrem). A suíte inteira fica no CI (run 49458892299 verde); nada local.

## Parecer
Aprovado: a leva não abre caminho de ataque novo até o merge nem afrouxa portão além do que o dono decidiu e o PR 1503 declara.
