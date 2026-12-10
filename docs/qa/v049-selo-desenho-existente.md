---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-selo-desenho-existente
commit: e9e604612bc8d7ded65545d7682cc6e09c34b301
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-10
---
# QA: v049 selo reconhece desenho existente (E1.1325)

- ci: e9e604612bc8d7ded65545d7682cc6e09c34b301 verde

Escopo: diff do head contra a develop (`bin/forge-check`, `bin/forge-testes`, três specs de mutantes, `tests/test_selo_desenho_existente.py`, fragmento do changelog). Sem suíte nem mutação rodadas aqui: o CI do head está verde (suíte 1 a 10, teto de pulados, instalação, passos, verificações longas), fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam este parecer e o rótulo. A mutação oficial (19 de 19, mutante-1315.log) é a citada no brief.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Brief que escreve desenho novo para cartão que já tem desenho reprova | `test_t1`, `FimAFim.test_desenho_novo_reprova` | n/a | passou |
| Citar o desenho no `## Ler` ou `## Entregar` dispensa; só no `## Fora do escopo` não dispensa | `test_t2`, `test_t8`, `FimAFim.test_desenho_citado_no_entregar_sela` | seção da citação | passou |
| Regravar o próprio desenho não reprova nem o lê | `test_t3` (dois) | o próprio caminho | passou |
| Brief sem desenho no Entregar não é tocado | `test_t4` | n/a | passou |
| Cartão só do quadro, por palavra inteira, vindo do pedido e não do brief | `test_t5`, `test_id_fora_do_quadro_nao_conta`, `test_id_so_no_brief_nao_conta` | família de ID (EXT-10, EXT-1-B) | passou |
| Link e FIFO não são lidos nem travam o selo | `test_t6`, `FimAFim.test_fifo_na_pasta_de_desenho_nao_trava` | arquivo não regular | passou |
| Desenho só em raiz de brief reprova | `test_t7` | raiz extra | passou |
| Tetos: 10 cartões e 400 desenhos por pasta avisam sem reprovar | `test_mais_de_10_cartoes...`, `test_pasta_alem_do_teto...` | máximo e logo acima | passou |

## Cenários e resultado real
Vermelho antes do verde (`forge-testes --vermelho origin/develop --modulos test_selo_desenho_existente`, rc=0):

```
vermelho: base=6fd94d030629 head=e9e604612bc8 módulos=test_selo_desenho_existente (restrito por --modulos)
revertidos à base: bin/forge-check, bin/forge-testes, changelog.d/v049-selo-desenho-existente.md
contagem: não prova (passa na base)=1; prova (asserção)=15
```

O único que passa na base é `FimAFim.test_desenho_citado_no_entregar_sela`, teste negativo (o selo continua selando), esperado. Os 15 restantes provam a regra.
