---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-jarvis-so-orquestra
commit: a55aedd14828700f6d81aacf184e48a466a98c67
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-11
---
# Review: v049 (PR 1406, JARVIS-SO-ORQUESTRA, E1.1556; review E1.1563)

Diff `e6738ce2..a55aedd1`, 4 arquivos, +22 -16, só texto: `tests/config.json` (2 invariantes e 2 motivos, commit
9d7527bf), `agents/jarvis.md`, `agents/agile-coach.md` e `changelog.d/v049-jarvis-so-orquestra.md` (commit a55aedd1).
Revisor: instância que não é a autora.

- ci: a55aedd14828700f6d81aacf184e48a466a98c67 verde

## Achados
- A1 (recomendado) agents/jarvis.md:32 · "Checks em 15 min: você os confere" (invariante, JARVIS-CONFERE-CHECKS-15MIN, dono 28/11) segue com o Jarvis, e a linha 21 dá o acompanhamento do CI ao tech-lead (dono 10/12 18:35): dois donos. Cartão: perguntar ao dono se o de 28/11 passa ao tech-lead e mover invariante e autor-ate-o-merge.md:7.

## Sondas

## Parecer
Aprovado.

- **Faz o que o cartão pede (E1.1556):** o Jarvis conversa, grava, sela, aciona os briefs que o `agile-coach` prepara
  e confere e repassa os relatórios (`agents/jarvis.md:20`); o coach mantém 6 instruções seladas de reserva, confere as
  entregas e devolve a lista com hash e acionamento (`agents/agile-coach.md:26`); o CI e a junção ficam com o
  `tech-lead` (`agents/jarvis.md:21`). Bate com a DECISÃO DO DONO de 2026-12-10 18:35. `agents/tech-lead.md` não foi
  tocado (PR 1365), como o cartão manda. PR em rascunho.
- **Invariante antes do texto:** 9d7527bf (só `tests/config.json`) precede a55aedd1. Cada invariante novo tem motivo em
  `invariantes_motivo` com regra (`R-BRIEF`) e porquê. Na minha cópia, com ` (JARVIS-SO-ORQUESTRA)` apagado dos dois
  agentes, `python3 -m unittest tests.test_forge.RegrasInviolaveis.test_trechos_obrigatorios` dá `FAILED (failures=2)`;
  com o texto, `OK`. Trocar o dono (`do \`tech-lead\`` → outro; "O Jarvis grava, sela e aciona" → outro) também faz os
  dois padrões deixarem de casar.
- **Nada com ID nem invariante saiu:** todos os trechos de `invariantes` dos dois arquivos casam no head (conferido por
  regex sobre o `tests/config.json` do head: lista de faltantes vazia nos dois); o diff do `config.json` só acrescenta.
  IDs citados antes (`R-DECISAO`, `R-BRIEF`, `R-WIP`, `R-TETO`, `R-MAIN` etc.) continuam. O `jarvis.md` ficou com os
  mesmos 7898 caracteres (orçamento de `tests/test_orcamento_instrucao.py`; `test_jarvis_nucleo` e
  `test_orcamento_instrucao`: 58 testes `OK`), o que explica os cortes.
- **O que saiu tem fonte em outro lugar:**
  - "a de maior peso primeiro" e "sem resposta, ficam pendentes": `skills/falar-com-o-dono/SKILL.md:10` ("a mais pesada
    primeiro", "Sem resposta, fica pendente"), que o próprio item manda ler; "a de maior peso primeiro" segue também em
    `jarvis.md:17`.
  - "integração" do técnico: virou "acompanhamento do CI e da junção" (linha 21); a integração segue do `tech-lead` na
    Triagem e no passo 8.
  - "o aprendizado com os erros segue `fluxo-do-pedido`": passo 9 de `skills/fluxo-do-pedido/SKILL.md:31`; a linha 21
    mantém o aprendizado com o `agile-coach`.
  - "**Economia** (política, regras 9-11)": regras 9 a 11 em `docs/economia-de-tokens.md:14-16`; o arquivo segue
    citado em `jarvis.md:10` como política da fábrica, na ordem de precedência.
  - "o `tech-lead` promove e abre o PR da `main`, e você avisa o dono numa linha": `agents/tech-lead.md:44` (versão) e
    `jarvis.md:15` (Falar só no marco: versão, PR na `main`).
  - No coach, "e amostra mínima": `skills/kanban-metricas/SKILL.md` ("Percentis P50/P85 só com 20+ itens"); os
    exemplos cortados da descrição e de "fábrica" são só ilustração, sem regra.
- **Ponto aberto do "Checks em 15 min" (A1, recomendado):** a linha 32 manda o Jarvis conferir os checks em 15 minutos
  e devolver o vermelho; a linha 21 nova dá o acompanhamento do CI ao `tech-lead`. Não bloqueia: o trecho é invariante
  de decisão do dono de 28/11 (tirá-lo é afrouxamento, com destaque no título e motivo), o dono pediu em 10/12 18:45
  que nada dele seja dado como "superado" sem pergunta, e o `tech-lead.md` ainda não tem o texto do acompanhamento (PR
  1365). Hoje, na prática, o Jarvis segue conferindo, e o vermelho não fica sem dono. Resolver no cartão, depois da
  resposta do dono, junto com `skills/briefs-e-conferencia/autor-ate-o-merge.md:7`.
- **Commits:** dois, Conventional Commits em português, com o pedido e a etapa; fragmento de changelog presente.
- **CI:** no `a55aedd1`, `CI`, `Catraca` e `Obsoletas` concluídos `success`, com suíte 1-10/10, `bateria (passos)`,
  `bateria (verificações longas)`, `bateria (python 3.14)`, instalação e `catraca` verdes. O head atual (`ba11f590`)
  só acrescenta `docs/qa/v049-jarvis-so-orquestra.md` (parecer do QA).
