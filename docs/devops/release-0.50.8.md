---
tipo: revisao-devops
contrato: 1
pedido: release-0.50.8
branch: melhoria/release-0.50.8
commit: 60e9574f87da562cc9ce6bbffd1feefb722b6901
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-26
---
# Review de devops: release-0.50.8

Leva da 0.50.8 contra a `main` (b189aec35..60e9574f8): os 21 PRs depois da marca da 0.50.7 e a marca desta versão.

afrouxamento real: não

## Achados

- A1 (recomendado) .github/workflows/release.yml:1 · `actionlint` e `zizmor` não estão na estação. A leva não muda workflow, então nada ficou sem leitura; instalar por `scripts/preparar-estacao.sh`.

## Detalhes

Aprovado: não achei defeito de pipeline, de publicação nem de volta.

### Os 21 PRs juntos
- A leva não muda `.github/`, `.githooks/`, `hooks/`, `docs/regras/`, `tests/config.json`, `tests/catraca.py`, `Dockerfile*`, `compose*` nem IaC. O parecer existe porque a promoção o exige.
- O que o CI executa e mudou: `scripts/suite-partes.py` (#1781, #1804), `bin/forge-mutante` (#1788, #1812) e `bin/forge-testes` (#1788). As trocas se somam sem desfazer uma à outra.
- O prazo de 12 min da parte em `suite-partes.py` passa a contar também a descoberta. No run 51940592178, do head, as 10 partes levaram de 3 min 47 s a 8 min, e o run inteiro, cerca de 9 min.
- `bin/forge-vigiar-ci` (#1780, #1792, #1813) só ganha saídas de erro, com código 2, onde antes dava verde sem o piso ou prendia.
- Merge simulado com `origin/main` e com `origin/homolog`: limpo, com a árvore igual à do head (e495cc36). A árvore da `main` e a da `homolog` ainda são a da marca da 0.50.7, então nada foi feito direto nelas.

### Regras afrouxadas na versão
| Regra | PR | Afrouxamento |
|---|---|---|
| nenhuma | os 21 da leva | nenhum |

Base: nenhum PR da leva tem o rótulo `afrouxa-regra` (lista do GitHub), e a `tests/catraca.py --modo regras` de `origin/main` até o head não apontou violação, só os 18 valores esperados trocados que o corpo do PR 1814 já explica. O #1808 passa a aceitar dois casos na volta (arquivo igual ao objeto guardado e filtro configurado depois do commit); não é regra protegida. O diff dos demais PRs que o corpo lista na tabela não foi relido um a um aqui: cada um tem parecer próprio.

### A versão publica sozinha neste head
Sim, no push da `main`. `plugin.json` em 0.50.8, seção `## [0.50.8]` presente (23 entradas, 4.659 caracteres, que viram as notas), tag `v0.50.8` ausente no remoto, `release.yml` sem mudança. As notas começam por `### Alterado`, então a release sai sem a marca "sem guarda".

A suíte é dispensada no `release.yml` se o run de push da `develop` sobre o merge do #1814 terminar verde; na 0.50.7 foi assim (run 51878696789, partes puladas, cerca de 1 min). Até esse run acabar, nada mais entra na `develop`; o pedido já segura os outros PRs até o merge na `main`.

### Promoção e volta
Estão ditas certo, nos corpos preparados (`corpo-promocao-0.50.8.md`, `corpo-main-0.50.8.md`) e no roteiro `docs/kanban/corpos-0508.md`, da área de controle; o corpo do PR 1814 não as descreve, e não precisa.
- **Promoção:** `promocao/0.50.8` no commit de merge do #1814 na `develop`, que é ancestral da `develop` e passa em "Nada pula degrau"; depois, `homolog` → `main`. Sem rótulo, porque nada protegido muda.
- **Volta, por projeto:** `forge voltar-versao`, num terminal fora do Claude Code, com o ponto de retorno da atualização. O texto está certo. As novidades da versão (arquivo fora do registro, filtro com só a data mudada) estão em "Para quem atualiza".
- **Volta para todos:** reverter na `main` pelo fluxo e publicar a 0.50.9; a tag e a release publicadas ficam, sem migração a desfazer. O `release.yml` pula tag que já existe, então a versão nova é obrigatória.

O roteiro manual não apaga o ramo `promocao/0.50.8` depois do merge; apague-o depois do passo 10.

### Ferramentas e limites
`shellcheck` limpo em `bin/forge-fechar` e `bin/forge-init`. `actionlint` e `zizmor` ausentes (A1). Suíte e mutação não rodaram aqui; a prova é o CI verde do head 60e9574f8 (run 51940592178 e a catraca). A volta e a atualização da 0.50.7 para a 0.50.8 não foram ensaiadas neste parecer.

## Custo e rollback
Nenhum recurso pago nem serviço novo (`R-CUSTO`); repositório público, runners padrão. Cada envio de parecer reinicia a rodada do CI, de cerca de 9 min. Volta: a descrita acima.
