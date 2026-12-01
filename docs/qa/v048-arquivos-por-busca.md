---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-arquivos-por-busca
commit: a34b6b4d4e13863b1a0472d87cdfc6f5d937cb0d
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 arquivos da tarefa por busca (E14.959, PR 1088)

- ci: a34b6b4d4e13863b1a0472d87cdfc6f5d937cb0d verde

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Item 3 do tech-lead traz "A lista de arquivos da tarefa sai de busca no código (grep e glob), não de memória." (E14.848) | `ArquivosDaTarefaPorBusca.test_o_corte_do_item_lista_os_arquivos_por_busca` | frase exata, na linha do "Tamanho por item", após "corte antes de começar." | passou |

## Cenários e resultado real
- Escopo: diff contra a base 8ed2ca2afb63 (`agents/tech-lead.md`, `tests/test_jarvis_nucleo.py`, `changelog.d/`). Só texto; as demais linhas do tech-lead.md só foram reescritas, sem mudar regra nem ID.
- Vermelho antes do verde, rodado por mim: `bin/forge-testes --vermelho 8ed2ca2afb63c0611727d28ab539a8709751161b --modulos test_jarvis_nucleo` saiu 0:
  `vermelho: base=8ed2ca2afb63 head=a34b6b4d4e13 módulos=test_jarvis_nucleo (restrito por --modulos)`
  `tests.test_jarvis_nucleo.ArquivosDaTarefaPorBusca.test_o_corte_do_item_lista_os_arquivos_por_busca · H=ok · B=falha · prova (asserção)`
  `contagem: não prova (passa na base)=46; prova (asserção)=1`
- O teste falha sem a frase (base) e passa com ela (head). Prende a frase inteira e a linha certa (busca pelo marcador "**Tamanho por item").
- Suíte inteira: CI do PR no mesmo sha (`gh pr checks 1088`), suíte partes 1 a 5, python 3.14, instalação, pareceres e catraca verdes; não rerrodei.
- Mutação: sem código de controle no diff; n/a.
