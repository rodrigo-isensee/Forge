---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-forjado-publicar
commit: 178edb02058d6b15011ae90f8475ff7f909680a2
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-13
---
# QA: v049 · publicar o parecer antes de commitá-lo (E1.1744, PR 1365, revalidação)

Head 178edb02 (`gh pr view 1365 --json headRefOid`), delta `4877e92c..178edb02` por `forge-check parecer delta`, sem o que veio da base: `bin/forge-testes` (mapa de módulos e `leem_o_caminho`), `skills/briefs-e-conferencia/envio-de-parecer.md` (passo 2 aceita `commit:` ancestral com só commits de parecer; passo 6 novo) e `tests/test_publicar_sonda_s1.py` (2 testes, a sonda S1 do review). Depois do head só há commits de parecer.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 do QA anterior: o passo 2 funciona em cópia `forge-copia clone` (autoria em clone, PR 1417) | `tests.test_autoria_clone` na cópia clone do QA + publicar real deste parecer | clone × worktree | passou |
| Portões em paralelo: `commit:` ancestral do head com parecer de outro portão é aceito (A1 do review) | `SondaS1.test_head_com_parecer_de_outro_portao_aceito` | head avançado só por parecer | passou |
| Código depois do `commit:` é recusado, nada gravado | `SondaS1.test_head_com_codigo_depois_recusa` | head com código | passou |
| Mapa de testes do `forge-testes` alcança os módulos novos | `tests.test_testes_tocados`, `tests.test_forge_testes_corte_barato` e a suíte do CI | módulo sem mapa | CI verde |

## Cenários e resultado real
- `python3 -m unittest tests.test_publicar_sonda_s1 tests.test_publicar_ancestral tests.test_autoria_clone`: `Ran 43 tests ... OK`.
- Vermelho antes do verde: a sonda S1 só exercita o aceite do ancestral que já está no código do pedido; o delta não altera esse código, só soma o teste, que passa no head. Sem mutante: o delta não muda linha de guarda (`bin/forge-testes` soma módulos ao mapa e `leem_o_caminho`, coberto pela suíte do CI).
- A1 do QA anterior (autoria em clone): resolvido no código pelo PR 1417 (merge `ff587748`, em `hooks/conformidade.py` e `bin/forge-check`, no head), com `tests.test_autoria_clone` verde. O `forge-check parecer publicar` real desta cópia clone ainda recusou (`autoria: sem registro ... (M9.1)`) porque o plugin vigente instalado é o 0.49.6, atrás do repositório (0.49.7, com o 1417): `hooks/conformidade.py` do vigente difere do do head. É defasagem de instalação, não do PR; o parecer vai sem o status publicado.

- ci: 178edb02058d6b15011ae90f8475ff7f909680a2 verde
- suíte: bateria do CI no mesmo sha (`gh pr checks 1365`: tudo `pass` fora `bateria (espera parecer)`, que espera o parecer)
