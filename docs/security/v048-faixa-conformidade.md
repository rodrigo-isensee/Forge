---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-faixa-conformidade
commit: d9d1d73bf09d030d34d0aa9c4258c4b444c810ce
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (HOOK-PROPRIA-COPIA, PR 1011, volta 1, E14.477)

Revalidação por delta do parecer reprovado em 82868c68 (E14.355, ele fica no git). Revisor: security-engineer, não o autor.

- ci: d9d1d73bf09d030d34d0aa9c4258c4b444c810ce verde (run 46287395416: as cinco partes da suíte, passos, verificações longas, python 3.14, instalação, teto de pulados, catraca e árvore provada verdes)

Gatilhos: hook de controle (R-CONFORMIDADE), guarda de escrita do time, `hooks/conformidade.py` protegido (herdado da 1ª rodada).

## Revalidação por delta
`forge-check parecer delta` no intervalo `82868c68..d9d1d73b`, sem o que veio da develop: no domínio, `hooks/conformidade.py`, as fixtures `propria-copia-{ligacao-raiz,papel-no-meio,papel-vazio}-bloqueia` e `propria-copia-papel-no-slug-libera`, `tests/test_conformidade_pareceres.py` (mínimo 14, lados 8/6) e `tests/test_hooks.py` (`links` no arnês, que só cria a ligação simbólica dentro da cópia do fixture); fora, `docs/melhoria/faixa-conformidade.md` e `tests/mutantes/v048-faixa-conformidade.json`. O que veio da develop (`hooks/parecer.py`, `hooks/pesado.py`, `tests/apoio_volta_unica.py`) não é deste delta.

Delta lido por inteiro: `hooks/conformidade.py:4945-4946` passa a `papel and re.search(rf"-{re.escape(papel)}(?:-[0-9]+)?$", nome)`. O papel só vale como o último token, com o sufixo numerado opcional que é o que `bin/forge-copia:99-106` (`nome_unico`) gera (`-2`, `-3`...); o meio do nome, texto livre da branch, não conta. `[0-9]` não aceita dígito Unicode.

Sondas locais (chamada direta de `fora_da_propria_copia`, cópias com `.git`): tech-lead em `v1-tech-lead-fix-qa-engineer-2` recusa; em `v1-qa-engineer-fix-tech-lead` e `v1-tech-lead-3` libera (são dele); `v1-tech-lead-2-3`, `v1-tech-lead-d2` e `v1-tech-lead-٣` recusam (falha fechada para o dono, sem abrir escrita alheia); papel `forge:` em `v1-` e papel `""` em `v1--2` recusam. Nenhum agente do plugin tem nome que seja sufixo `-<x>` de outro (`agents/` e `stacks/*/agents/`), logo a âncora não confunde papéis. Mutantes `HOOK-PROPRIA-COPIA-M4`, `M7` e `M8` (`bin/forge-mutante --ids`, rev d9d1d73bf09d): os três morreram. Teste novo: `python3 -m unittest tests.test_conformidade_pareceres.PropriaCopia`, OK.

Achados anteriores:
- A1 (bloqueante) papel no meio do nome: fechado. Âncora no fim, fixture `propria-copia-papel-no-meio-bloqueia` (S1 literal, rc 2), legítimo `propria-copia-papel-no-slug-libera` (rc 0) e o mutante M7 (âncora de volta a `(?:-|$)`) morre.
- A2 (recomendado) ligação para a raiz sem teste: fechado. Fixture `propria-copia-ligacao-raiz-bloqueia` (`wt/v1-tech-lead/raiz -> {raiz}`, rc 2 "raiz da sessão").
- A3 (recomendado) papel vazio: fechado. `papel and` antes da regex, fixture `propria-copia-papel-vazio-bloqueia` (`forge:` em `v1--2`, rc 2) e o mutante M8 morre.

Fora do delta, sem achado: `agent_type` ausente vira o papel `None` e libera só uma cópia terminada em `-None`, que o `forge-copia` não gera (o comentário em `:4945` o registra).

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: `forge-check parecer delta`, leitura do diff, sondas locais, `bin/forge-mutante` e o teste novo; a suíte inteira roda no CI. `gitleaks`, `zizmor`, `actionlint` e Semgrep ausentes do PATH (lacuna; sem segredo nem workflow no delta).
