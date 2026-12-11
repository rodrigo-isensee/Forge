---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-jarvis-so-orquestra
commit: a55aedd14828700f6d81aacf184e48a466a98c67
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-11
---
# QA: v049 o Jarvis só orquestra (E1.1564, PR 1406, classe C)

- ci: a55aedd14828700f6d81aacf184e48a466a98c67 verde

Escopo: diff `e6738ce2..a55aedd1` (agents/jarvis.md, agents/agile-coach.md, tests/config.json, fragmento do changelog). `gh pr checks 1406` no head: tudo verde (suíte 10/10, instalação, catraca conferência, pareceres, passos, verificações longas, teto de pulados); só `bateria (espera parecer)` pendente, que espera este parecer. Local, só os afetados.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Os 2 invariantes novos (jarvis.md, agile-coach.md) caem quando o texto sai | `RegrasInviolaveis.test_trechos_obrigatorios`, com mutação à mão revertida | cada ponta do regex: início, meio, fim | passou |
| Cada invariante novo traz `regra` e `porque` | `test_invariante_traz_regra_e_porque_e_o_legado_so_encolhe` | R-BRIEF existe em docs/regras | passou |
| Prompts dentro do teto (agente 110 linhas) | `test_tamanho_dos_prompts` | jarvis 43 linhas, agile-coach 34 | passou |
| O que saiu dos dois agentes tem fonte noutro lugar | leitura do diff contra as fontes | n/a | ver abaixo |

Mutação à mão (comando: `python3 -m unittest discover -s tests -p test_forge.py -k trechos_obrigatorios -k tamanho_dos_prompts -k invariante_traz`; base: 3 testes OK; cada mutante revertido com `git checkout agents`, árvore limpa ao fim):
- M1 jarvis.md: "não redige brief de etapa nova quando há instrução selada pronta." removido: FALHOU (1).
- M2 jarvis.md: "o acompanhamento do CI e da junção são do `tech-lead`" removido: FALHOU (1).
- M3 agile-coach.md: "O Jarvis grava, sela e aciona" removido: FALHOU (1).
- M4 agile-coach.md: "mantém 6 instruções seladas" vira "mantém instruções seladas": FALHOU (1).
- M5 jarvis.md: ID JARVIS-SO-ORQUESTRA trocado por JARVIS: FALHOU (1).

Fontes do que saiu:
- "Economia (política, regras 9-11): conversa curta, modelo certo, 2 tentativas": mora em `docs/economia-de-tokens.md` (regra 11 confere as 2 tentativas).
- Promoção e PR da `main` pelo `tech-lead`: `agents/tech-lead.md:44` (versão, PR `homolog` → `main`).
- Perguntas pendentes ("sem resposta, ficam pendentes"): `skills/falar-com-o-dono/SKILL.md:10` e `pergunta-pendente.md`.
- Aprendizado com erros e retrospectiva: `skills/fluxo-do-pedido/SKILL.md:31` e a tabela do time (linha do `agile-coach`).
- Enxugos no agile-coach ("Kanban Method", "amostra mínima na skill", "relançamento do mesmo prompt"): redação, sem regra; "regra de amostra" segue em `kanban-metricas`.
- O jarvis.md diz que CI e junção são do `tech-lead`, o que bate com `tech-lead.md` ("você mescla na `develop`").

Vermelho antes do verde: o item não cria teste novo; muda só dados de `tests/config.json`, e a mutação acima faz o papel (os trechos novos falham sem o texto).
