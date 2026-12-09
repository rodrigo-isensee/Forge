---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-forjado-publicar
commit: 4877e92cd298454b301bfc506bffd8f3d94742a9
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-09
---
# Review: v049 (E1.1197, PR 1365, PR-3 do desenho catraca-aprovado-forjado)

- ci: 4877e92cd298454b301bfc506bffd8f3d94742a9 verde

Diff lido: `a77c177d..4877e92c` (4 agentes, `skills/briefs-e-conferencia/envio-de-parecer.md`, fragmento). 0 linhas de código.

## Achados
- A1 (bloqueante) skills/briefs-e-conferencia/envio-de-parecer.md:8 · Portões paralelos no mesmo head: o 1.º commit de parecer avança o head, o `publicar` dos outros recusa (forge_pareceres.py:148, commit ≠ head) e o passo manda não commitar; o 2.º e o 3.º parecer não entram. Pede regra do CA3 (arquiteto) ou publicar que aceite head só com pareceres.

## Sondas
- S1 · `pr_aberto(raiz, branch, "4877e92c…")` de bin/forge_pareceres.py com o `gh` falso devolvendo o PR 1365 com headRefOid de outro commit (o parecer de outro portão) · espera: aceito, o código revisado é o mesmo · obtido: `Recusa: o commit 4877e92 não é o head do PR #1365 (aaaaaaa)`

## Parecer
Reprovado por A1. O resto confere:
- **O comando bate com a develop** (`origin/develop` c625a89e e a base a77c177d): `forge-check parecer publicar` existe (`bin/forge-check:12762`, `cmd_parecer_publicar` em 4698). Ele só aceita `.forge/pareceres/<pedido>/<tipo>.md` com `pedido:` e `tipo:` iguais ao caminho (`PARECER_A_PUBLICAR`, 4667; `recusa_do_publicar`, 4679-4682). Os quatro tipos do passo 2 são as chaves de `PAPEL_DO_PARECER` (1048). A pasta `.forge/` é ignorada pelo git (`.gitignore:20`), então o `git add` explícito do passo 3 não a leva.
- **Tirar o `git pull --rebase` dos agentes não afrouxa.** O passo segue na receita (`envio-de-parecer.md:14`, passo 4, e no resumo da linha 3), que cada agente cita na mesma frase. Ele também está na linha `envio:` do brief de portão. Não é invariante de `tests/config.json` nem texto de `docs/regras/` (grep sem ocorrência). Nenhum texto cita a receita pelo número do passo, então a renumeração não deixa referência velha (AR-9).
- O texto segue CA3 (ADR 0019) e a linha do PR-3 do desenho: arquivo gravado pelo Write (autoria), `publicar` do plugin pelo nome, commit só depois e, com recusa, relato.
- **A1 vem do CA3, não da redação do autor.** Mesmo assim, mesclar o texto agora trava todo item com review, QA e segurança paralelos. O PR-4 ainda não existe, então o CI não pede a publicação, e o único efeito do passo antes dele é a parada. A correção é do `software-architect`: emenda do CA3 ou mudança no `publicar`. Sugestão: o `publicar` aceita o `commit:` ancestral do head quando entre os dois só há commits de parecer. Isso é código, em outro item. Enquanto isso, o passo 2 pode dizer o que fazer com essa recusa.
- CI do head todo verde, fora de `bateria (espera parecer)`, que espera este parecer (G3).
