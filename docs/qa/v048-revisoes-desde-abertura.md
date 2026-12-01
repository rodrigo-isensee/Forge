---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-revisoes-desde-abertura
commit: 1e4638c8d268927b7e7972b67c05d2c08a88be77
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 revisões desde a abertura (PR 1090, E14.972)

- ci: 1e4638c8d268927b7e7972b67c05d2c08a88be77 verde

Escopo: só o diff contra a develop (`skills/fluxo-do-pedido/SKILL.md`, `tests/config.json`, fragmento do changelog). `gh pr checks 1090` no head: tudo `pass`; só `bateria (espera parecer)` pendente (espera este parecer; fora da lista do G3).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O invariante prende a frase nova | `invariantes` de `tests/config.json`: 25 padrões conferidos por regex no arquivo, 0 faltando; removida a frase, o padrão novo (e só ele) falha | frase ausente | passou |
| Mutantes e diretrizes que citam a skill seguem casando | `tests/mutantes/v0479-modelo-pedido-brief-2.json` (único que cita a skill): M9 e M10 morreram; `test_forge`, `test_jarvis_nucleo`, `test_comando_pronto`, `test_modelos_projeto`: 747 testes OK | texto ancorado | passou |
| Nenhuma regra sumiu | diff lido linha a linha: saem só "movido inteiro e sem mudar palavra", "Movido inteiro da skill `falar-com-o-dono`", "Demanda com" (tabela do ux-designer) e "com 20 itens" do título da Versão; a regra de 20 itens segue no corpo e em `diretrizes-do-dono.json`; outros usos dos trechos removidos: só `docs/reviews/v047-folga-jarvis.md` (histórico) | regra de versão, diretriz 25 | passou |

## Cenários e resultado real
- Invariante novo: a prova do vermelho foi remover a frase da cópia, em memória, e aplicar os 25 regex; falhou só o padrão novo. É config, não módulo: `forge-testes --vermelho` não se aplica.
- Não é pedido de controle de código (só texto e config): mutantes próprios não se aplicam.
- O título "Versão (diretriz 34)" perdeu "com 20 itens"; o invariante de `ritmo-e-corte.md` (outro arquivo) não é afetado.
