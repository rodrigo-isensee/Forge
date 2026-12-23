---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-versao-patch-ataques-v2
commit: 424b7498ade3d0753d3556e9a8494090ee53a65b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-21
---
# Review: v049 (lista v2 de ataques V1.1 a V1.3 da versão patch, PR 1643)

Etapa E1.3245. Diff contra a base 5ab147a0f: `docs/security/ameacas/v049-versao-patch-v2.md` (novo, 67 linhas) e `changelog.d/v049-versao-patch-ataques-v2.md` (fragmento). Só documento: sem código de produção, sem guarda, sem mutante a declarar, sem teto H1 a medir.

## Achados
- A1 (recomendado) docs/security/ameacas/v049-versao-patch-v2.md:3 · A decisão do dono de 18/12 07:14 é citada como `docs/pedidos/v049.md:472`, e a V1.1i e a D5 a chamam "decisão 472". A linha 472 é outra ordem (17/12 16:36); hoje a decisão está na 503. Cite pela data e hora, que não se move.
- A2 (recomendado) docs/security/ameacas/v049-versao-patch-v2.md:26 · V1.1f atribui a `hooks/doutor.py:121-126` a herança do cache antigo; ali só está o `novo = antigo` do mesmo dia. A falha que herda é `:113` (`{**antigo, "falhou_em"}`) e a desligada que mantém `defasado` e `ultima` é `:127-129`. Corrija a âncora para o autor do PR-1b.

## Parecer
Aprovado. A lista cumpre o que a E1.3168 pede: substitui V1.1, V1.2 e V1.3 da base, mantém V1.4 a V1.8 pelo ID, e cada ataque traz sonda, esperado, legítimo que não pode quebrar, teste, corte e PR dono. Os mutantes pedidos por PR (PR-1a, 1b, 1c, 1e) estão ligados ao ataque que matam, e a seção "O que muda no desenho" separa o que é do arquiteto (D1 a D4) do que vai ao dono (D5, V1.1h), conforme `R-DECISAO`.

Conferi as âncoras de código da lista contra a base 5ab147a0f: `bin/forge-changelog:41-61` (continuação com espaço aceita, base da V1.1a), `bin/forge_versoes.py:31` (`\d+` aceita zero à esquerda, V1.1b), `.github/workflows/release.yml:65-66` e `:73` (`exit 0` com tag existente e `--target` leve), `hooks/doutor.py:30-31` (`FORGE_HOJE`, V1.3a), `hooks/_comum.py:2520`, `:2579`, `:2699`, `hooks/parecer.py:891`, `bin/forge-check:13532-13533` e `:13549-13550` (tolerância Z-1 sem marca, V1.1i), `hooks/conformidade.json:39` e `templates/projeto/.claude/settings.json:38-43` (o `denyWrite` sem `abertura` nem `versao-nova`, S5). Todas batem, fora as duas dos achados A1 e A2, que são de citação e não mudam nenhum ataque.

O mérito dos ataques e das sondas S1 a S5 é do portão de segurança (`R-SEGURANCA`); aqui não os refaço. D1(iii) pede cartão próprio já, fora deste PR: fica com o Jarvis.

Regras de leitura do `docs/engineering/praticas.md` que alcançam o diff: regras com ID e ADRs (cita `R-DECISAO` pelo papel, sem copiar texto; não toca código nem regra); nomes e duplicação (sem duplicar a base: substitui o que muda e cita o resto pelo ID). Fragmento do changelog no formato `### tipo` + `- texto`, validado pelo CI. Commits: dois, Conventional Commits em português, um por mudança coerente.

- ci: 424b7498ade3d0753d3556e9a8494090ee53a65b verde
gh pr checks 1643 no head: todos pass, fora `bateria (espera parecer)` pendente, que espera este parecer.
