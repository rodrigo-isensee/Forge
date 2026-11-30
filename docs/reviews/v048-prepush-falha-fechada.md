---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-prepush-falha-fechada
commit: d6794da161b4f127ab70e5539c6e26490e88433a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (E14.642, PR 1039, 1ª rodada)

Diff revisado: `89c8f592..d6794da1` (PREPUSH-MODELO-FALHA-ABERTA, E14.595 e E14.630). Não havia parecer anterior deste revisor na branch; esta é a rodada inteira.

- ci: d6794da161b4f127ab70e5539c6e26490e88433a verde

## O que foi lido
- `docs/devops/prepush-falha-fechada.md`: proposta com o diff para o dono aplicar em `templates/projeto/.githooks/pre-push:274`. O conserto troca `$(dirname "$0")` por expansão do bash (`${0%/*}`, `.` sem barra), sem depender do PATH. O hunk aplica limpo no modelo atual (o próprio teste o aplica com `git apply`). O arquivo do gancho não muda neste PR, como o pedido diz.
- `tests/test_pre_push_trava.py` (`ModeloFalhaFechada`): roda o gancho num repositório descartável, com `dirname` falso (exit 127) no PATH e um `pre-push.local` que barra. Espera rc 1 e que o local tenha rodado. Enquanto a linha antiga existir, aplica o diff da proposta a uma cópia; depois do patch do dono, roda no arquivo real. Se a linha mudar de outro jeito, o teste continua vermelho, porque roda no modelo sem conserto (falha fechada). Mutantes no próprio teste: "volta ao dirname" e "pasta vazia com barra". HOME, XDG_RUNTIME_DIR e TMPDIR ficam em pasta temporária, e o ambiente de base é o `AMBIENTE` do arquivo, sem `GIT_*`.
- `bin/forge-testes`: duas entradas no `MAPA` (o modelo do pre-push e a proposta passam a acionar `test_pre_push_trava`), no padrão das entradas vizinhas (`k152`, `pp1`). São dados, sem guarda nova.
- `changelog.d/v048-prepush-falha-fechada.md`: fragmento em `### Corrigido`, dizendo que é proposta a aplicar pelo dono.

## Verificação local (ordem do dono de 29/11: catraca, custo e os testes do arquivo mudado)
- `python3 -m unittest tests.test_pre_push_trava`: 55 testes OK (4 pulados, nenhum da classe nova); `ModeloFalhaFechada`: 2 testes OK.
- `tests.test_catraca` + `tests.test_afetados_catraca_custo`: 488 testes OK; `tests.test_forge_testes`: 11 testes OK.
- O CI do head está todo verde: suíte 1/5 a 5/5, instalação, catraca (conferência), passos, verificações longas, teto de pulados.

## Parecer
Aprovado. Faz o que o cartão pede, nem mais nem menos: proposta com diff aplicável, teste de comportamento do ramo de falha que reproduz o defeito pelo mutante e passa com o conserto, e o mapa dos testes afetados atualizado. Respeita `R-CONFORMIDADE`, porque o gancho é do dono e não foi editado, e `R-NEUTRO`. Sem achados.
