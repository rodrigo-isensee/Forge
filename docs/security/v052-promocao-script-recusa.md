---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-promocao-script-recusa
commit: 89a9c6e99a129e98d9add664c5d5c898ec8ffbd4
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-26
---
# Review de segurança: v052, E900.510 (PR 1827)

Aprovado, sem achado. A promessa do texto agora cabe na guarda, e o PR só acrescenta recusa.

Gatilhos: controle do Forge (`scripts/promover-homolog.py`).

- ci: 89a9c6e99a129e98d9add664c5d5c898ec8ffbd4 verde

## O que foi lido
O diff inteiro contra a develop e, com mais atenção, o que mudou sobre o PR 1807, já revisado em `236018f77`: a leitura do caminho do alternate (`sem_aspas` e `core.quotePath=true`), a docstring e o changelog. No script, nada mais difere daquele commit.

## Achado anterior
A1 do parecer do PR 1807 (recomendado, o texto prometia mais que a guarda): fechado. A docstring do módulo, a de `conferir_sem_substituicao` e o changelog dizem que são só quatro formas e que objeto adulterado à mão no clone não é detectado.

## As quatro formas, no script sozinho
Repositório de brinquedo, release com o parecer desatualizado, `--conferir-ref` e `--dry-run`:

| Estado local | Resultado nos dois modos |
|---|---|
| nenhum, parecer em dia (controle) | `rc=0` |
| nenhum, parecer desatualizado (controle) | `rc=1`, pelo `forge-check pr` |
| `git replace` | `rc=1`, pela guarda |
| pai enxertado | `rc=1`, pela guarda |
| história rasa | `rc=1`, pela guarda |
| commit-graph que não confere, na cópia e no alternate | `rc=1`, pela guarda |

Branch ou tag local de nome curto `origin/main`, ou branch `main` movida, não toma o lugar da remota: `rc=1`, pelo `forge-check pr`.

## O caminho do alternate
Nove formas: com acento, tabulação, quebra de linha, barra invertida, byte fora do UTF-8, caracteres de controle, espaço com dois pontos, relativo e alternate de alternate. Em todas, nos dois modos, o grafo íntegro passa (`rc=0`) e o que não confere é recusado pela guarda (`rc=1`): a correção do falso positivo não abriu desvio. `ast.literal_eval` só lê literal, não executa nada, e a entrada é a saída do próprio git.

## Há afrouxamento real de controle?
**afrouxamento real: não.** A única recusa que deixa de existir, em relação ao PR 1807, é a do alternate íntegro com caminho entre aspas, que era falso positivo e nunca chegou à develop.

## Provas
- `RefsPeloNomeInteiro`: 13 testes, `OK`, na cópia de revisão.
- Suíte, instalação e mutação das três specs do diff: verdes no CI do commit revisado. `bateria` espera o parecer.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, sondas só em repositório de brinquedo, com remoto local e `gh` falso, e os testes do diff. O `gh` real não foi exercitado.
