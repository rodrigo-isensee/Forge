---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-testes-heredocs-rapidos
commit: 74606d1279b2bfa49918c9ea6a9c8eb8b7211c89
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2027-01-02
---
# QA: v052, oráculo dos heredocs mais rápido (PR 2117, E900.1938)

Aprovado. O diff tem um teste mudado (`tests/test_hooks.py`, o `montar` do oráculo) e um fragmento de changelog; nada em `bin/`, `hooks/` ou `.githooks/`. Nos conjuntos conferidos o oráculo novo lê igual ao antigo, e o teste ficou cerca de 82% mais barato em CPU.

- ci: 74606d1279b2bfa49918c9ea6a9c8eb8b7211c89 verde

`afrouxamento real: não`. A asserção, as entradas e as linhas comparadas são as mesmas. O que o oráculo passa a guardar é a linha escrita de uma lista de palavras, com o conteúdo inteiro da lista como chave; a linha depende só dele e de constantes. O guardado fica no objeto do texto, em atributo que o código de produção não lê.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Mesma conferência, base e head (E900.1929) | `test_donos_dos_heredocs_iguais_aos_da_base` instrumentado | 4431 textos, mesmo resumo, `assertGreater` e `assertEqual` | passou: idêntico nos dois lados, zero diferentes, zero pulados |
| Oráculo novo igual ao antigo | conjunto próprio, CT-1 | palavra opaca, aspas, pipeline, substituição, subshell, 400 heredocs, linha ilegível | passou: zero diferentes |
| O teste ainda derruba quebra de produção | CT-2 | cinco quebras próprias em `hooks/_comum.py` | passou: base e head caem iguais |
| A chave do guardado novo importa | CT-3 | chave errada no próprio oráculo | passou: o teste cai |
| Custo menor | CT-4 | CPU do teste | passou |

## Cenários e resultado real
- CT-1: 6006 textos gerados com semente fixa e casos de borda, 17694 donos, 1867 textos ilegíveis nos dois, 2369 com dois ou mais donos. Comparados o retorno do oráculo antigo (arquivo de teste da base) e o do novo (head), mais o atributo `partes` de cada dono: zero diferentes.
- CT-2, textos em que o teste cai (base / head), de 4431:

| Quebra | Base | Head |
|---|---|---|
| linha citada sem trocar a palavra opaca | 4 | 4 |
| linha citada sem aspas | 1230 | 1230 |
| segmento perde o primeiro item | 2335 | 2335 |
| linha repetida some do texto montado | 416 | 416 |
| segmentos em ordem invertida | 1737 | 1737 |

- CT-3, só no head: a chave do guardado do oráculo trocada pelo número de palavras dá 214 diferentes.
- CT-4, uma rodada em par (base e head ao mesmo tempo): base 87,61 s de CPU (89,52 s de parede), head 15,58 s de CPU (15,78 s de parede).
- Carga do par, lida em `cpu.stat` (sem `cpu.pressure`; cota de 4 CPUs): na janela da base, `usage` +320,4 s e `nr_throttled` +249; na do head, +38,4 s e +12. Havia outra carga na máquina; a diferença medida é muito maior que essa variação.

## O que foi e o que não foi rodado
- Rodado aqui: só o teste do item, em cópias descartáveis da base (`a58aeac44e1ec42e23e999532f338f9726ae12a3`) e do head. Sem suíte, sem o módulo inteiro e sem specs de mutação.
- Lido do CI do PR, no head: as dez partes da suíte, `teto de pulados`, `bateria (suíte verde, falta parecer)`, `catraca` e `catraca (conferência)` verdes (run 53277064080 e 53277064100). Pendente só o status que espera parecer.
- Vermelho antes do verde: não se aplica, o PR não traz teste novo nem correção.
- Mutantes declarados: nenhuma linha de guarda mudou.
- `tests/mutantes/heredoc-comentario.json` usa este teste; não rodei a spec. A equivalência do oráculo se apoia no CT-1 e no CT-2.
- Acessibilidade e permissões: não se aplicam.
