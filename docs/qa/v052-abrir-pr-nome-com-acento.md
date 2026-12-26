---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-abrir-pr-nome-com-acento
commit: 6111e0e76d87d68a5ebc7244515773965a4e15da
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 2
data: 2026-12-25
---
# QA: v052 E900.285 (PR 1777, nomes do diff lidos por NUL na abertura do PR)

Afrouxamento real em relação à develop: **não**. Passa a abrir o nome que o brief declara e que a develop recusava só porque o git o mostrava entre aspas (acento, aspas, barra invertida). Nome fora do brief segue recusado, e nome com caractere oculto passa a ser falta mesmo em pasta declarada.

- ci: 6111e0e76d87d68a5ebc7244515773965a4e15da verde

## Achados
- A1 (recomendado) bin/forge-abrir-pr:114 · Sem --brief, nome fora do UTF-8 só gera "não li um nome ou arquivo do diff fora do UTF-8": não diz qual arquivo nem o que fazer. Reproduzido na sonda; com --brief a falta diz o nome e manda renomear.
- A2 (recomendado) bin/forge-abrir-pr:191 · A falta e o fragmento do changelog não citam caractere de formato: emoji com ZWJ ou hífen suave no nome é recusado como "controle, separador Unicode ou byte fora do UTF-8". A docstring e o corpo do PR citam formato.

## Critério → teste → resultado
Os critérios são as quatro perguntas do pedido de parecer e os casos do estudo `docs/kanban/ataques-abrir-pr-nomes.md`. `NomesDoDiff` fica em `tests/test_forge_abrir_pr.py`.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| 1. Arquivo acentuado, com aspas ou barra invertida, abre PR | `test_b1_*`, `test_d1_*`; sonda | nome declarado | passou |
| 2. A recusa diz o nome e o que fazer | `test_b6_b7_*`, `test_b8_*`; sonda | oculto, byte fora do UTF-8 | passou com --brief; A1 sem ele |
| 3. Nome comum dá o mesmo resultado | sonda na base e no head | espaço no meio, arquivo oculto (ponto), fora do brief | passou |
| 4. O fragmento diz só o entregue | leitura contra o diff e a sonda | n/a | passou; A2 (diz menos) |
| Parte declarada não libera o nome | `test_b2_*`, `test_b3_*`, `test_b4_b5_*`, `test_d2_d3_*` | ponta, separador, NFC e NFD | passou |
| Corpo do PR sem linha nova nem crase crua | `test_c1_a_c4_*` | escape | passou |
| git que não lista o diff | `test_g1_*` | falha fechada | passou |

## Cenários e resultado real
Os dois achados são baixos e viram cartão. Não há arquivo em `docs/qa/bugs/`: o envio leva só o parecer.

Sonda em repositórios descartáveis, com `gh` falso, nenhum PR aberto:

| Caso | develop (base) | head |
|---|---|---|
| Nomes comuns, com um fora do brief | rc 1, `fora.py` fora da linha | saída idêntica |
| Nomes comuns, todos declarados | rc 0, abre | saída e itens do corpo idênticos |
| `ação.py` declarado e nome acentuado em `bin/` | rc 1, nomes entre aspas e com escapes | rc 0, abre, nomes como são |
| Nome acentuado fora do brief | não rodado | rc 1, nome legível |
| Byte fora do UTF-8, com --brief | rc 1, traceback `UnicodeDecodeError` | rc 1, falta com o nome e "renomeie o arquivo" |
| Byte fora do UTF-8, sem --brief | não rodado | rc 1, só as faltas da catraca (A1) |
| ZWJ em emoji; hífen suave | não rodado | rc 1, falta com escape (A2) |
| Dois nomes ocultos e um fora do brief | não rodado | rc 1, três faltas, uma por nome |

Acessibilidade e E2E de navegador: não se aplica (ferramenta de linha de comando). Não medidos: GitHub e `gh` reais e a exibição do corpo no site.

## Testes, vermelho antes do verde e mutação
- `python3 -B -m unittest tests.test_forge_abrir_pr`: 72 testes, OK (código igual ao do `commit:`).
- `bin/forge-testes --vermelho d4b561793e677a5b62a98bf779e0e8a43753b25c --modulos test_forge_abrir_pr`: saída 0. O cabeçalho ficou fora do corte da saída. Os 10 testes de `NomesDoDiff` falham por asserção na base e passam no head.

```
contagem: não prova (passa na base)=57; prova (API ausente)=5; prova (asserção)=10
```

- `bin/forge-mutante --cobertura --base d4b561793e677a5b62a98bf779e0e8a43753b25c`: nenhuma condição mudada sem mutante declarado. Conferi a lista contra o diff: as linhas de guarda mudadas têm mutante.
- Mutantes: não rodados aqui, por ordem. No CI do `commit:` (run 51838144187), os dois jobs `mutação (specs do diff)`, de `v052-abrir-pr-nome-com-acento.json` e `v048-abrir-pr-arquivos-2.json`, terminaram com sucesso.
- Suíte inteira: só no CI, mesmo run, partes 1 a 10 verdes.
- `forge-check pr --previo`: não cumprido, por ordem.
