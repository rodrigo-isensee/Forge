---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-changelog-contagens
commit: d5d67dd97b11bca48fc8c2eda9dbc45aa5d6e5ab
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-09
---
# QA: v049 contagens no release do changelog (E1.1151, PR 1358)

- ci: d5d67dd97b11bca48fc8c2eda9dbc45aa5d6e5ab verde

## Escopo e leitura do diff
Delta contra a base 9d7aca27: uma linha em `release` de `bin/forge-changelog` (entradas = linhas `- ` antigas de `[Não publicado]` mais as linhas dos fragmentos já agrupadas), a frase da saída com o sufixo novo, `tests/test_changelog_contagens.py` (5 testes, reusa `Base` sem editar `tests/test_changelog.py`), `tests/mutantes/v049-changelog-contagens.json` (2 mutantes) e o fragmento. Nenhuma regra afrouxada: só muda texto impresso; o CHANGELOG gravado e `--anexar` ficam como estavam.

## Vermelho antes do verde (rodado por mim)
`bin/forge-testes --vermelho 9d7aca27 --modulos test_changelog_contagens`:
- base=9d7aca27a648 head=d5d67dd97b11; revertidos à base: `bin/forge-changelog`, o fragmento.
- prova (asserção) na base: os testes 1 (dois fragmentos, três entradas), 2 (linha antiga) e 3 (continuação). Confirma o que o autor disse: caem 1, 2 e 3.
- passam na base, por desenho: 4 (frase antiga e CHANGELOG byte a byte) e 5 (`--anexar`); são guardas de não regressão da promessa "não muda", não testes de correção.
- contagem: não prova=2; prova=3.

## Mutantes (rodados por mim; a 1ª tentativa recusou por carga, repeti depois)
`bin/forge-mutante tests/mutantes/v049-changelog-contagens.json`: `CHG-1 · morreu · bin/forge-changelog:245` e `CHG-2 · morreu · bin/forge-changelog:245`, rc=0. A única linha de lógica mudada (245) tem os dois mutantes; a linha 246 só imprime.

## Testes rodados (um por vez, FORGE_SUITE_PROCS=1)
- `python3 -m unittest tests.test_changelog_contagens`: 5 testes, OK.
- `python3 -m unittest tests.test_changelog`: 102 testes, OK.

## Bordas que provei à mão numa cópia descartável
- Entrada vazia (`-` ou `- ` sozinho) num fragmento: recusada por `ler_fragmento` (formato inválido, rc=1), nada gravado; a contagem não é alcançada.
- Hífen dentro de bloco de código no fragmento: a linha `  - dentro` é indentada, vira continuação da entrada anterior e não conta (f1, f2, f3 = 3 entradas).
- Continuação indentada de linha antiga e sub-item `  - sub`: não contam (começam com espaço).
- Várias seções (`### Adicionado` e `### Corrigido`) em antigas e em fragmento: contam só as linhas `- `; a saída deu `6 entrada(s)` para 3 antigas mais 3 de fragmento, e o CHANGELOG gravado trouxe as linhas na ordem esperada.
- Observação sem bloqueio: uma linha antiga que é só `- ` (sem texto) em `[Não publicado]` conta como entrada, porque a contagem olha o prefixo; esse texto já seria lixo de antes e a release grava a linha como está.
- Frase antiga: o prefixo `[X]: N fragmento(s) juntado(s) e apagado(s)` segue igual, e o teste 4 o afirma; quem lê a frase por prefixo não quebra. Release `--anexar` imprime a linha de hoje sem `entrada(s)` (teste 5).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Saída conta fragmentos e entradas | test_dois_fragmentos_com_tres_entradas_contam_as_duas_coisas | fragmentos diferentes de entradas | passou (vermelho na base) |
| Linhas antigas entram | test_linha_antiga_de_nao_publicado_conta_como_entrada | `[Não publicado]` não vazio | passou (vermelho na base) |
| Continuação agrupada | test_linha_de_continuacao_conta_com_a_entrada_anterior | linha indentada | passou (vermelho na base) |
| Frase antiga e CHANGELOG iguais | test_frase_antiga_fica_e_o_changelog_gravado_nao_muda | bytes gravados | passou |
| `--anexar` inalterado | test_anexar_fica_com_a_saida_de_hoje | outro caminho de saída | passou |

## Log de mutantes do autor
Conferi o log do autor contra a rodada acima: a linha rc=0 final que ele acrescentou à mão bate com a minha saída (2 mortos, rc=0).

## Veredito
Aprovado no head d5d67dd9. CI do head concluído e verde fora `bateria`, que espera o parecer. O commit 36cd1023 depois dele só acrescenta `docs/security/`.
