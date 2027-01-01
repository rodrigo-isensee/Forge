---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-testes-copia-rapidos
commit: 2386efb52e1191e713ae65f0b44da9dea6718e33
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2027-01-01
---
# QA: v052 E900.1528 (PR 2060, testes do forge-copia mais rápidos)

- ci: 2386efb52e1191e713ae65f0b44da9dea6718e33 verde
<!-- gh pr checks 2060: 25 pass, 5 skipping; pendentes só os que esperam este parecer -->

afrouxamento real: não. Nomes, totais e asserções são os da base. O preparo por classe roda o `clone --instalar` uma vez por classe em vez de uma por teste; a árvore devolvida conferiu com a preparada. Chamadas diretas de `python3 -I <script>` seguem no módulo de dependências.

## Achados
- A1 (recomendado) tests/apoio_forge_copia_rapido.py:29 · nenhum teste protege a conferência de bytes: com `if True:` o script alterado roda o bytecode velho (S2) e nenhum teste dos dois módulos altera a cópia, então nada cairia. Hoje o código está certo.

## Sondas
- S1 · lançador contra `python3 -I` com `--help`, `nada` e sem argumento · espera: mesmo código e saída · obtido: iguais
- S2 · cópia alterada com o mesmo tamanho e a mesma data · espera: recompila · obtido: recompilou; com `if True:` plantado, rodou o velho
- S3 · cópia com erro de sintaxe · espera: falha · obtido: rc=1, SyntaxError; com `if True:` plantado, rc=0
- S4 · árvore devolvida contra a preparada, 8 classes · espera: mesmos caminhos, modos, conteúdo, datas e atributos · obtido: iguais; 26 objetos git perdem o hardlink, sem efeito nos testes

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Mesmos nomes e totais, sem pulado novo | CT-1: dois módulos na base 2bb6872 e no head | 174 (deps) e 140 (varrer) | passou: ids iguais, 314 ok, 0 pulado, 0 falha nos dois lados |
| Preparo por classe não vaza | CT-2: ordem invertida dentro da classe | primeiro teste da classe | passou: 314 ok |
| Preparo por classe não vaza | CT-3: cada teste duas vezes seguidas | reuso | passou: 628 execuções ok |
| Preparo por classe não vaza | CT-4: primeiro e último teste das 8 classes, sozinhos | preparo sem reuso | passou: 16 de 16 |
| Bytecode velho não vale | CT-5: mutantes da spec (bin/forge-copia alterado em cópia) | 16 guardas | passou no CI: 16 de 16 morreram; ver abaixo |

## Cenários e resultado real
O plano e o parecer são este arquivo. Sem teste novo, não há vermelho antes do verde a mostrar.

Comandos: `unittest` sobre `test_forge_copia_deps` e `test_forge_copia_varrer`, com um executor no scratchpad que só muda a ordem dentro da classe. Base extraída por `git archive`.

Tempos locais, só indicativos (rodadas concorrentes e CPU estrangulada; não são critério deste parecer): soma por módulo na ordem normal, base e head, deps 294 s e 165 s, varrer 441 s e 365 s. Janela do cgroup (`cpu.max` 400000 100000): `usage_usec` 3758534009 no início e 13168979699 no fim; no fim, `nr_throttled` 30487 e `throttled_usec` 6805189411 (acumulados; o valor inicial deles não foi lido).

### Mutantes
`bin/forge-mutante tests/mutantes/v052-testes-copia-rapidos.json` local: não cumprido. Todas as tentativas saíram com rc diferente de zero, sem executar: "o semáforo da máquina saiu 3 e a máquina está acima do teto: CPU estrangulada no cgroup. Nada foi executado". Não houve contorno.

Evidência usada: check `mutação (specs do diff)` do head, job 164263484464 (base 6b14f75d, rev do merge ba70e978):

```
forge-mutante: pedido=v052 rev=ba70e978ee44 spec=63af4e55b5757cc8c3a0a3af7af50a257a86b8ef4e929b915f78aafbc0a6c28d
M1 a M16: morreu (M7, M10 e M11 por erro do teste declarado sob o mutante, com o controle passando)
```

A spec muta `bin/forge-copia`, que o diff não muda; o diff não tem linha de guarda em `bin/`, `hooks/`, `.githooks/` nem `tests/catraca.py`.
