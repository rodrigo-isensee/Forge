---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-h10-regra-do-corte
commit: c6e1e310c3b4aa8fff8589f21a1f4c87c6b963a0
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-11
---
# QA: v049-h10-regra-do-corte (E1.1589, PR 1400)

- ci: c6e1e310c3b4aa8fff8589f21a1f4c87c6b963a0 verde

Diff `34899e71..c6e1e310`: subseção "Entrega grande em partes (H10)" em `skills/trabalho-em-paralelo/ritmo-e-corte.md`, 5 trechos novos em `invariantes` de `tests/config.json` (commit `0d7ed25d`, antes do texto `2b6beae4`), fragmento de changelog. Os checks do PR (head atual `9f80ba7f`, que só soma docs/reviews e docs/security sobre o `c6e1e310`) estão verdes: 21 pass, 5 skipping (jobs de push na `develop`), 1 pending, o `bateria (espera parecer)`, que espera este parecer. Suíte inteira não rerrodada.

## Critério → teste → resultado
| Critério (decisão do dono 10/12 18:45, H10) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Grande até 2 h, alvo 1 h | leitura do texto ("até 2 h, alvo 1 h"); o invariante cobre o título e as regras, não o prazo | n/a | confere |
| Corte em 4 a 6 partes sem arquivo em comum | invariante `de 4 a 6 partes sem arquivo em comum` | número de partes | passou; cai sem o trecho |
| Base comum primeiro e desligada | invariante `base comum entra primeiro e desligada` | ordem de entrada | passou; cai sem o trecho |
| Uma parte por agente | invariante `uma parte por agente` | paralelismo | passou; cai sem o trecho |
| Entrada em lote | invariante `as partes entram pelo fechamento em lote, o forge-fechar com --lote` | limite do lote | passou |
| Não contradiz F5, 150 linhas, diretriz 33 | leitura cruzada (abaixo) | n/a | sem contradição |

## Cenários e resultado real
- Baseline: `python3 -m unittest tests.test_forge.RegrasInviolaveis.test_trechos_obrigatorios` no head: `Ran 1 test ... OK` (o piso `minimo` de 410 trechos segue valendo).
- Mutação à mão no texto (cópia minha, desfeita com `git checkout`): trocar `uma parte por agente` por `uma parte por agent` faz o mesmo teste falhar (`Regex didn't match: 'uma parte por agente' not found`, FAILED failures=1); apagar a subseção inteira também falha (10 linhas de `AssertionError`). O invariante protege o texto.
- Texto contra a decisão: meta de 2 h e alvo de 1 h, 4 a 6 partes sem arquivo em comum, base comum primeiro e desligada, uma parte por agente em paralelo; confere com o E1.1540 do pedido (meta de 16/11 reaberta em 10/12 18:45).
- Sem contradição: (a) 150 linhas, a subseção cita `tamanho-por-item.md`, onde a decisão do dono é "até 150 linhas de código por item"; (b) diretriz 33, "sem arquivo em comum" e a linha `arquivos:` por brief seguem o corte por arquivo (`forge-check sobreposicao` existe em `bin/forge-check`); (c) lote: `bin/forge-fechar` aceita `--lote` com 2 ou 3 itens e o texto diz "até 3 por lote", então 4 a 6 partes saem em mais de um lote; (d) o arquivo não cita o F5, nada a contradizer; o parecer de review já registra a junção com o F5 como ideia.
- `forge-fechar` aparece fora de crase no texto, como pedido; o invariante usa crase só em `--lote`, que existe no texto.
- Vermelho antes do verde: não há código novo; o teste é o invariante, visto falhando pelas duas mutações acima. Sem mutante declarado (pedido não é de controle). Janela de carga: não se aplica.
