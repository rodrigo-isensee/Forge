---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-quotepath-node-react
commit: 53755760a1ee83b5ec4b3783a91e7dcc1ac4da0a
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049-quotepath-node-react (PR 1172, I-151, E1.141)

- ci: 53755760a1ee83b5ec4b3783a91e7dcc1ac4da0a verde

## Achados
- A1 (recomendado) stacks/node-react/pronto.md:9 · A doc afirma que nome com aspa ou quebra de linha continua barrando o envio, mas nenhum teste guarda isso; reproduzi à mão (o git ainda os cita entre aspas, o eslint recebe nome inexistente). Vira cartão.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| nome acentuado .ts chega real ao eslint | `test_node_react_quotepath...test_nome_acentuado_chega_como_esta_ao_eslint_e_ao_prettier` (core.quotePath=true na config do projeto, o `-c` decide) | caractere não ASCII | passou; vermelho na base |
| nome acentuado .md chega real ao prettier | o mesmo teste (`./docs/método.md`) | caractere não ASCII | passou; vermelho na base |
| lista vazia não pula a conferência / falha fechado | `ProntoFalhaFechado` e `PrePushLocalSoMudadosNode` (6 testes, rodados à mão) + mutantes M3, M7, M8 do v048 | lista vazia, git diff que falha com `-c` antes do subcomando | passou |
| nome com aspa ou quebra de linha barra o envio | sem teste; verificação manual | aspa, quebra de linha | git cita o nome entre aspas com escape e a ferramenta barra; ver A1 |

## Cenários e resultado real
- Vermelho antes do verde: `bin/forge-testes --vermelho origin/develop --modulos test_node_react_quotepath` deu `vermelho: base=0f9229e81c65 head=53755760a1ee`; revertidos à base `changelog.d/v049-quotepath-node-react.md` e `stacks/node-react/pronto.md`; `H=ok · B=falha · prova (asserção)`; `contagem: prova (asserção)=1`.
- Mutantes `bin/forge-mutante tests/mutantes/v049-quotepath-node-react.json`: `M1 · morreu`, `M2 · morreu` (rc=0). Spec v048-pronto-falha-fechado (ajustada no diff): M1 a M8 `morreu`.
- Conferência da lista contra o diff: as trocas só mudam a leitura da lista dada à ferramenta (eslint M1, prettier M2); as outras ocorrências só testam vazio, sem efeito do quotePath. Sem linha de guarda sem mutante.
- Carga conferida antes de cada teste (`/proc/loadavg` abaixo de 8, rc=0); suíte inteira não rodada, vale o CI do head: todos os checks verdes (bateria, catraca, suíte 1 a 10 de 10, instalação, teto de pulados).
- Acessibilidade e permissões: não se aplicam (texto de comando de stack).
