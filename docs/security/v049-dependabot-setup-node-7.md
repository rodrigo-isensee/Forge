---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: dependabot/github_actions/develop/actions/setup-node-7.2.0
commit: a4e6735c7e506bd5ca8ce2a529a8e655967cd742
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049, PR 1286 (setup-node 4.4.0 para 7.2.0, E1.806)

## Gatilhos
Gatilhos: pipeline/CI (`.github/workflows/ci.yml`, `.github/workflows/diario.yml`), cadeia de suprimentos (ação de terceiro).

Diff revisado: `0577bd10..a4e6735c`, 3 linhas trocadas, só o pino da ação em `ci.yml:412`, `ci.yml:535` e `diario.yml:77`.

## Achados

## Sondas

## Detalhe dos achados
Sem achado. Verificado no head `a4e6735c`:
- **Pino por SHA de 40 caracteres:** as três ocorrências usam `8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce # v7.2.0`. A API pública do GitHub (`repos/actions/setup-node/git/ref/tags/v7.2.0`) devolve esse SHA, tipo `commit`, no repositório oficial `actions/setup-node`; o SHA anterior `49933ea5` confere com `v4.4.0` pela mesma consulta.
- **Entradas usadas:** só `node-version: "24"` literal, sem `*-version-file`, `registry-url`, `cache`, `mirror` nem `token` explícito; a ordem do job (CI-ORDEM-LINT, `ci.yml:539`) não muda.
- **`action.yml` nos dois SHAs:** o `token` padrão (`github.token`) é o mesmo; sai `always-auth` (sem uso aqui); entram `allow-alpha` (padrão falso), `package-manager-cache` (padrão verdadeiro) e as saídas de chave de cache; o runtime vai de `node20` para `node24`; `post` de cache igual (`post-if: success()`).
- **Changelog de 4.4.0 a 7.2.0:** nenhuma permissão nova pedida ao `GITHUB_TOKEN`; a rede segue os mesmos destinos (manifesto e distribuição oficiais; a 7.2.0 deixa de mandar o `mirror-token` a endpoints do GitHub e reduz chamadas à API, o que só estreita o uso de credencial); a v7.0.0 remove o `NODE_AUTH_TOKEN` fictício. A única execução nova é o cache automático (v5, restrito ao gerenciador padrão na v6), que só atua com `packageManager` num arquivo de pacote na raiz: o repositório não versiona nenhum (`git ls-files`), então o passo não restaura nem grava cache. As permissões dos jobs (`contents: read`; `issues: write` só no job de aviso do `diario.yml:138-140`) não mudam.
- **CI no head:** 21 check runs `success`, 5 `skipped`; os jobs que usam a ação (`instalação (python 3.14)` em `ci.yml:412` e `bateria` em `ci.yml:535`; o `diario.yml` não roda em PR) verdes. Falham só `catraca` e `catraca (conferência)`, pela mudança em arquivo protegido; o rótulo que libera é do dono e fica fora desta etapa.
- Nota sem achado: se o Forge passar a versionar um arquivo de pacote com `packageManager`, convém `package-manager-cache: false` nos três passos, para não abrir cache sem decisão.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, API pública do GitHub (tags, releases, check runs do head) e `action.yml` nos dois SHAs. `zizmor`, `actionlint` e `gitleaks` ausentes do PATH local (lacuna; os dois primeiros rodam no CI sobre estes arquivos, verde).
