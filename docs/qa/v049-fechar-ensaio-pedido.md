---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-ensaio-pedido
commit: 126f4b82d34b16ecd5db0294eefeb47a984258a0
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-28
---
# QA: PR 1906, o ensaio do fechamento confere o pedido (E1.4294)

- ci: 126f4b82d34b16ecd5db0294eefeb47a984258a0 verde
  `gh pr checks 1906` no head: suíte (10 partes), mutação (specs do diff), verificações longas, instalação e catraca verdes; só `bateria (espera parecer)` pendente, à espera do parecer.

afrouxamento real: não · o ensaio ganha uma recusa (sai com 1 onde saía com 0) e a rodada real não muda. A única troca em teste existente é o `forge-check` falso de `tests/test_fechar.py`, que passa a responder à leitura `criterios` sem anotá-la; nenhuma asserção saiu, as que barram `gh` e `forge-check pr` no ensaio seguem, e a leitura nova é provada em `tests/test_fechar_dryrun_pedido.py` com o `forge-check` real.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Pedido certo passa o ensaio | CT-01 | pedido com arquivo, com e sem critério provado; slug da branch com um pedido nos briefs | passou |
| Nome da branch é recusado | CT-02 | nome com barra | passou |
| Caminho de arquivo é recusado | CT-03 | caminho relativo, absoluto e nome terminado em `.md` | passou |
| Pedido inexistente é recusado | CT-04 | id que não existe, sem a branch local | passou |
| Teste novo falha na base | CT-05 | n/a | passou |
| Rodada real não muda | CT-06 | n/a | passou |
| Ensaio não recusa o que a rodada real aceita | CT-07 | slug sem brief e com dois pedidos nos briefs | passou |

## Cenários e resultado real
Ensaios só em repositório temporário (`gh` falso, `forge-check` real), fora da cópia do autor.

- **CT-01:** `real --ref melhoria/x --dry-run` sai com 0 e imprime os passos. No repositório temporário mudam só o log da execução e o estado do `promover-homolog` falso (o passo 1c, que só lê).
- **CT-02 a CT-04:** `melhoria/x`, `docs/pedidos/real.md`, um caminho absoluto, `real.md` e `reel` saem com 1, com `parou antes do passo 1 do --dry-run`, o motivo e o próximo passo (`rode de novo com o id do pedido ... --ref melhoria/x --dry-run; ... --raiz-pedidos <pasta>`). Comparados os arquivos do repositório, do `.git`, da origem e da pasta de pedidos antes e depois: o único arquivo novo é o log da execução, na pasta de logs, que o script já criava antes deste diff.
- **CT-05:** `bin/forge-testes --vermelho 8ba91a49d5efc642403cbed43390a9b51f69afd5 --modulos test_fechar_dryrun_pedido`. No head, `python3 -m unittest tests.test_fechar_dryrun_pedido`: `Ran 14 tests`, `OK`.

```
vermelho: base=8ba91a49d5ef head=126f4b82d34b módulos=test_fechar_dryrun_pedido (restrito por --modulos)
revertidos à base: bin/forge-fechar, bin/forge-testes, changelog.d/v049-fechar-ensaio-pedido.md, docs/fechamento-integrador.md
mantidos no HEAD: tests/mutantes/v049-fechar-ensaio-pedido.json, tests/test_fechar.py, tests/test_fechar_dryrun_pedido.py
contagem: não prova (passa na base)=5; prova (asserção)=9
```

  Os 9 que provam são os de recusa (nome da branch, caminho, inexistente, nome errado com brief, slug sem brief ou ambíguo, `forge-check` que quebra, três de `--raiz-pedidos`). Os 5 que passam na base guardam o que não podia mudar: aceitação do pedido certo (três), rodada real e `--limpar`.
- **CT-06:** em `bin/forge-fechar` o diff traz comentário, a função `conferir_pedido_do_ensaio` e uma chamada dela dentro do bloco do `--dry-run`; a função não tem outro chamador. O teste da rodada real com os nomes errados passa na base e no head.
- **CT-07:** com o slug e parecer `pedido: x`: um pedido nos briefs, ensaio 0 e rodada real 0; sem brief, ensaio 1 e rodada real 1 no passo 1; dois pedidos nos briefs, ensaio 1 e rodada real 1 no passo 1. O `forge-check criterios v049`, sobre o pedido real sem item `C-n`, cai na resposta que o ensaio aceita.

Mutação: a do CI (`mutação (specs do diff)`, verde no head, spec `tests/mutantes/v049-fechar-ensaio-pedido.json`), sem repetição local por ordem do brief. Conferida a lista contra o diff: cada linha de decisão nova da função tem mutante.
