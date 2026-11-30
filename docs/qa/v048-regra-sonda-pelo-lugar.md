---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-regra-sonda-pelo-lugar
commit: ef1fefb748b2917d71194891b20741dcd513a3f9
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-30
---
# QA: v048 regra da citação pelo lugar (PR 1047, E14.710, 1ª rodada)

Base b8a052cd. Diff lido por inteiro (4 arquivos: `docs/regras/R-BRIEF.md`, `skills/briefs-e-conferencia/autor-ate-o-merge.md`, `tests/config.json`, fragmento do changelog): só texto de regra e invariantes, sem código. Obrigação: decisão do dono de 30/11 06:56 (B), E14.699.

- ci: ef1fefb748b2917d71194891b20741dcd513a3f9 verde (run 46401029171, `completed success` no `headSha` ef1fefb7). O run do descendente 1b59e04d (só `docs/security/`) também está verde no `gh pr checks 1047`.

## Critério → teste → resultado
| Critério (decisão E14.699) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| R-BRIEF diz que o trecho barrado pelo selo vai pelo lugar e que as três revisões conferem | `RegrasInviolaveis.test_trechos_obrigatorios` (invariante novo em `R-BRIEF.md`) | frase sumir ou ser enfraquecida | passou; cai com o texto da base |
| Skill (PAR-P1): ordem cita arquivo, `commit:` e `S<n>`/`A<n>`, sem reescrever o texto do revisor | mesmo teste (invariante novo em `autor-ate-o-merge.md`) | idem | passou; cai com o texto da base |
| As três revisões conferem na revalidação | mesmo teste (2º invariante da skill) | idem | passou; cai com o texto da base |
| Fora do caso da trava, a cópia segue literal | leitura: a frase "Fora desse caso, a cópia segue literal" está na skill | n/a | confirmado por leitura |
| Regra com ID e invariantes sem regressão | `RegrasInviolaveis`, `RegrasComId`, `AntiDuplicacao` (8 testes) | contagens mínimas de trechos | OK, 8 testes |

## Cenários e resultado real
- Vermelho (mutação manual): cópia do head com `R-BRIEF.md` e `autor-ate-o-merge.md` voltados ao texto da base: `test_trechos_obrigatorios` cai com 3 falhas, uma por trecho novo. O `forge-testes --vermelho` do módulo inteiro `test_forge` passou de 120 s e foi interrompido por mim; a mutação direta acima é a prova usada.
- Mutantes declarados: não se aplica (nenhuma linha de guarda de código mudou).
- Regra: o texto novo não contradiz o que o selo faz hoje; ressalva em A1.

## Achados
- A1 (recomendado) skills/briefs-e-conferencia/autor-ate-o-merge.md:11 · a regra manda citar a sonda pelo lugar, mas `conferir_volta` (bin/forge-check:5168-5173) ainda reprova a volta sem a sonda copiada ("falta sonda"); o caminho só vale na prática quando a ferramenta o aceitar. Abra cartão de ferramenta; o texto atual não regride o selo.
