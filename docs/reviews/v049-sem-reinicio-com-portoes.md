---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-sem-reinicio-com-portoes
commit: 417bf0c016e9cbb1fc542a82ecda46668292a7fc
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-13
---
# Review: v049 (sem reinício com portões no ar), PR 1448 (E1.1913)

Escopo: `e1586482..417bf0c0`, um commit (`417bf0c0`): `agents/jarvis.md` (passo 5, passo 8 e `description:`), `changelog.d/v049-sem-reinicio-com-portoes.md` e `tests/test_jarvis_sem_reinicio.py`. O `headRefOid` do PR 1448 no início do review era `417bf0c0`, sem commit depois dele.

Contagem: 0 bloqueantes, 0 recomendados.

## Parecer
Aprovado. A regra nova está no passo 5 (`agents/jarvis.md:31`), presa aos portões, antes da retomada por `SendMessage`, que continua valendo depois de um reinício inevitável. A compactação não perdeu nenhum trecho exigido.

- Invariantes: conferi as 56 regex de `invariantes["agents/jarvis.md"]` (`tests/config.json`) contra o texto da base e o do head. Todas casam nos dois, e nenhuma mudou de estado.
- Passo 8 (`agents/jarvis.md:34`): os cinco trechos que o `test_o_passo_8_encerra_pelo_vazio_sem_apagar_nada` exige seguem na linha: `forge-check vazio --ref <branch>`, `só \`vazio: sim\` encerra` (agora seguido de "a branch sem PR", que mantém o sentido), `\`não verificável\` não encerra`, `linha inteira` e a limpeza normal com `R-VERIFY`. Os proibidos (`branch -D`, `worktree remove`, `push --delete`) não aparecem.
- `description:`: sai o resumo das regras de fala ("pergunta só decisão de produto, escopo, custo ou risco (com recomendação)", "fala só no marco, sem jargão"). Nenhum teste nem invariante exige esses trechos na `description`, e o corpo mantém o conteúdo: produto, escopo, custo e risco com recomendação na linha 14, a fala só no marco nas linhas 15 e 24, o jargão na linha 16. A `description` tem mais de 40 caracteres (`tests/test_forge.py:264`).
- Teto do núcleo: `agents/jarvis.md` + `docs/regras/*.md` = 37.495 caracteres para um teto de 37.511 (`docs/regras/orcamento.json`). O Jarvis tem 7.737 caracteres (antes 7.745) e 43 linhas, dentro do limite de 110.
- Teste novo: os quatro ataques testam o comportamento do texto do passo 5. O teste prende a regra ao trecho dos portões, confirma a ordem em relação à retomada, proíbe exceção (`salvo`, `exceto`, `a menos que`, `sem avisar`) e proíbe número de PR ou data no agente. A mudança só toca documentação de agente, então não há guarda de código nem mutante a declarar. São seis linhas fora dos testes, um comportamento só (H1).
- Testes afetados, rodados à mão: `python3 -I -m unittest discover -s tests -p 'test_jarvis_*.py'` deu 77 testes OK.
- R-NEUTRO: o texto novo não traz nome de projeto. O caso de 13/12 fica no docstring do teste, não no agente.
- ci: 417bf0c016e9cbb1fc542a82ecda46668292a7fc verde
