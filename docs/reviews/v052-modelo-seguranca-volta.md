---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-modelo-seguranca-volta
commit: 821ed1e337705e75819a7ec4de850cfc7329450a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052-modelo-seguranca-volta (PR 1937, E900.652)

- ci: 821ed1e337705e75819a7ec4de850cfc7329450a verde

afrouxamento real: não. O diff só acrescenta texto (3 linhas em cada modelo e 2 no fragmento, nenhuma removida); nenhuma exigência saiu ou mudou e nenhum código foi tocado. O bloqueante aberto continua no bloco e o fechado passa a pedir prova escrita.

## Parecer
Aprovado, sem achados.

- **Modelos iguais entre si:** `cmp` de `docs/security/_modelo.md` e `templates/projeto/docs/security/_modelo.md` sem diferença.
- **Coerência com o resto do modelo:** as linhas novas detalham o que o parágrafo anterior já pedia (os achados anteriores com o estado de cada um) e respeitam o formato do bloco: só linhas de achado dentro dele, ao menos um `bloqueante` no reprovado, só `(recomendado)` ou bloco vazio no aprovado.
- **Coerência com o agente, as regras e a ferramenta:** nada contradiz `agents/security-engineer.md`, a `R-SEGURANCA` nem a `R-REVIEW`. Manter o mesmo id é o que o `forge-check` usa para reconhecer o bloqueante repetido da rodada anterior (`bin/forge-check:5810`), e a ressalva do aceite do usuário é a da `R-SEGURANCA`.
- **Fragmento e corpo do PR:** descrevem o que muda, com medida e critério de reversão, e declaram o que não foi verificado. Sem teste novo, o que é aceitável: o entregável é só texto de modelo.

## Provas
- `gh pr checks 1937`, rodada 52452504087: suíte (10 partes), instalação, verificações longas e mutação das specs do diff em `pass`; só `bateria (espera parecer)` pendente, que espera este parecer.
- `forge-check docs <arquivo>` sobre pareceres montados de cada um dos dois modelos, com o mesmo resultado nos dois:
  - aprovado, fechado na prosa e bloco vazio: `docs: ok`;
  - reprovado, um fechado na prosa e um aberto no bloco: `docs: ok`;
  - `riscos-aceitos`, com um aberto no bloco: `docs: ok` (só o formato; o aceite é conferido no `forge-check pr`);
  - reprovado com o bloco vazio: recusado;
  - prosa do fechado dentro do bloco: recusada.
