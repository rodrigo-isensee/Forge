---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-hook-arquivar-historico
commit: 26d868bc1d62a9c2e5e48557bdbb59840d320fed
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, E900.909 (PR 1979)

## Parecer
**Aprovado.** O diff faz o que a etapa pede: o `forge-check arquivar-historico` entra na lista das gravações que o hook `conformidade` confere, e o jarvis segue podendo arquivar. É uma linha de código, um comportamento só, sem achados.

- ci: 26d868bc1d62a9c2e5e48557bdbb59840d320fed verde

### A entrada segue a forma das outras?
Sim. Em `FORGE_CHECK_ESCRITAS` (`hooks/conformidade.py:1376`), a chave é o subcomando e o valor é a pasta de destino, como no `anotar`. O `forge_check_grava` a consome sem ramo novo: monta o destino nas duas raízes e aplica a política de caminhos, que dá `docs/pedidos/` só ao jarvis. A pasta `docs/pedidos/arquivo/`, onde a ferramenta também grava, fica debaixo da mesma entrada da política.

### O `docs/hooks.md` diz o que o código faz?
Sim. A linha põe o `arquivar-historico` no mesmo destino do `anotar` e diz que só o jarvis o roda. O fragmento do changelog diz o mesmo. A recusa do `--help` aos outros papéis está declarada no PR e é igual à do `anotar`.

### Atrapalha o corte 2 do arquivamento?
Não. O corte 2 previa esta mesma entrada na lista, que agora já está feita e não se repete nele. O resto do corte 2 mexe em outros trechos do arquivo.

### Há afrouxamento real?
afrouxamento real: não. O código só acrescenta uma chave à lista: o que muda de resultado é o `arquivar-historico` de quem não é o jarvis, e muda de livre para recusado. Nenhuma entrada, política, asserção ou teste saiu.

### Provas
- CI do commit revisado, lido por `gh pr checks 1979`: suíte nas 10 partes, `bateria (python 3.14)`, verificações longas, instalação e a conferência da catraca verdes; pendentes só os dois que esperam o parecer e o rótulo.
- Mutação: a spec `tests/mutantes/v052-hook-arquivar-historico.json` rodou nesse CI, verde. Ela cobre a retirada da entrada e a troca do destino por uma pasta livre.
- `python3 -m unittest -v tests.test_hook_arquivar_historico` na cópia de revisão: 4 testes, `OK`.

### Regras de leitura
Nomes, tamanho e duplicação: sem desvio; o teste reusa a montagem do `tests/test_hooks.py`. Regras com ID e ADRs: sem desvio. Segurança: parecer próprio (`R-SEGURANCA`).
