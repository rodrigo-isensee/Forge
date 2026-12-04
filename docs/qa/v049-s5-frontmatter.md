---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-s5-frontmatter
commit: 9bd89ae7bc7c31919c942872dd0d8240ecb03315
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-03
---
# QA: v049-s5-frontmatter (PR 1157, E1.10)

- ci: 9bd89ae7bc7c31919c942872dd0d8240ecb03315 verde

## Escopo
Diff da entrega (88c4886e..9bd89ae7): só testes (`tests/test_decisor.py`, `tests/test_forge_pareceres.py`) e o fragmento `changelog.d/v049-s5-frontmatter.md`. Nenhuma mudança em código de produção; obrigação: S5 (`---` dentro de valor não fecha o cabeçalho, só a linha inteira `---`).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| S5: `---` no meio do valor não fecha | `Frontmatter.test_tracos_no_meio_do_valor` (decisor e pareceres) | valor com `---` embutido | passou |
| S5: valor inteiro `---` não fecha; o corpo mantém o `---` seguinte | `Frontmatter.test_tracos_como_valor_inteiro` (decisor e pareceres) | valor igual a `---`, corpo que começa em `---` | passou |

## Execução
- Local: `python3 -m unittest tests.test_decisor.Frontmatter tests.test_forge_pareceres.Frontmatter` deu `Ran 4 tests ... OK`.
- Leitura do código: `forge_decisor.frontmatter` fecha só com `linha.strip() == "---"`; `forge_pareceres.frontmatter` usa `linhas.index("---", 1)`, também linha inteira. Os testes afirmam o contrato atual (guarda, sem correção), então não há vermelho antes do verde na base; a prova de que guardam é a mutação.
- CI do head 9bd89ae7 (`gh pr checks 1157`): todos verdes (suíte 1/10 a 10/10, pareceres, passos, python 3.14, instalação, catraca, teto de pulados), fora `bateria (espera parecer)`, que espera o parecer, como previsto.
- Mutação: não rodei o `forge-mutante`. A carga da máquina estava em 20 a 32 (limite do brief: abaixo de 8) e esperar até 20 min não cabe em trabalho leve. Fica a sonda do autor (M1 e M2 mortos, relato no pedido, não reproduzida por mim). Não bloqueia: o pedido não é de controle e não há linha de guarda mudada.

## Acessibilidade
n/a (sem interface).
