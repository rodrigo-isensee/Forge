---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-testes-conformidade-verde-rapidos
commit: 07b1af9773d3b56a5a0288939f6a1c8252947d36
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2027-01-02
---
# QA: v052, testes de conformidade mais rápidos (PR 2099)

Aprovado. Afrouxamento real: não. O diff muda só o lançador do processo filho em `tests/test_conformidade_verde.py` (usado por `CloneDoForge` e derivadas) e acrescenta um fragmento de changelog. Nenhum teste, asserção ou código de produção muda.

- ci: 07b1af9773d3b56a5a0288939f6a1c8252947d36 verde

Lido no `gh pr checks 2099` com o head no PR: pendentes só `bateria (espera parecer)` e `pareceres`.

## Achados
- A1 (recomendado) hooks/conformidade.py:3254 · dívida anterior a este PR: 6 mutantes de tests/mutantes/v0451-k6.json (guardas nas linhas 2914, 3254, 5900 e 5901) não são derrubados pela classe `CarimboK6`, que o diff não toca; revisar testes ou spec num cartão

## Plano e critério → teste → resultado
Plano: mudança só de teste, sem especificação nem tela; as obrigações vêm do pedido. Permissões e erros seguem nos casos do próprio módulo; acessibilidade não se aplica.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Mesmos testes antes e depois, nenhum pulado a mais | CT-01: módulo inteiro na base e no head, `-v`, resultado comparado linha a linha | contagem e pulos | passou: 49 e 49, todos `ok`, nenhum pulado, listas iguais nas 4 rodadas |
| O filho lê o código mudado, não um compilado velho | CT-02: hook alterado na cópia de QA, com o compilado já em disco | troca do mesmo tamanho | passou: o teste caiu |
| Ganho de tempo | CT-03: medida alternada base, head, head, base | n/a | passou pelo processador; no relógio ficou abaixo dos 42% |
| Nenhum mutante que morria passa a sobreviver | CT-04: registros do CI por amostra e leitura do código | n/a | passou |

## Cenários e resultado real

### CT-02
Teste: `AtualizacaoAtrasDoBusybox.test_applet_que_roda_programa_nao_esconde_a_atualizacao`. Antes: OK. Com uma letra trocada na mensagem de recusa em `hooks/conformidade.py:4939` (mesmo tamanho de arquivo): `AssertionError: Regex didn't match: 'troca o plugin' not found in ...`, `FAILED (failures=1)`, e o `.pyc` do hook foi regravado. Restaurado: OK, árvore limpa.

### CT-03
`python3 -m unittest -v tests.test_conformidade_verde`, Python 3.14.4, só o arquivo de teste trocado entre base (`c5ed6a384`) e head.

| Rodada | Lado | Relógio | Processador | Núcleos usados no cgroup | Tempo estrangulado no cgroup |
|---|---|---|---|---|---|
| 1 | base | 101,3 s | 94,7 s | 3,4 | 21 s |
| 2 | head | 66,4 s | 61,8 s | 2,6 | 16 s |
| 3 | head | 62,5 s | 60,4 s | 2,6 | 3 s |
| 4 | base | 102,8 s | 92,1 s | 3,4 | 45 s |

Carga: 4 processadores, sem `cpu.pressure`; números do `cpu.stat` no início e no fim de cada rodada, com outras medições na máquina. Média de processador 93,4 s para 61,1 s (35% a menos), dentro dos 34% a 37% declarados. Relógio 102,0 s para 64,5 s (37%; por par, 34% e 39%), abaixo dos 42% declarados. As rodadas da base pegaram mais carga, por isso o relógio não decide.

### CT-04
Registros da rodada 53245236415 do CI (merge de teste `c406cfba4`, head de prova `66d35d423`), 5 das 18 specs do módulo: `v0451-k6` 10 mortos e 6 vivos; `s8-verde-protegido` 5 de 5; `fix-037-uniao-seg` 7 mortos e 1 equivalente declarado; `v048-brief-d2-corpo-literal` 6 de 6; `v049-g2-c1-autoria` 7 de 7. Batem com a conta do autor. As outras 13 specs não foram relidas.

Os 6 vivos: o raciocínio de que vivem também na develop fecha pelo código. Os testes que eles declaram são todos de `CarimboK6`, que herda `ComProjeto.rodar` e executa `hooks/conformidade.py` como script, sem passar pelo lançador mudado; o diff não toca essa classe nem `hooks/`, e entre a base e a develop do merge de teste (`300d911c7`) nada mudou em `hooks/` nem neste módulo. Com os mesmos bytes nos dois lados, o resultado sob cada mutante é o mesmo. Nenhuma rodada do CI os mostrou vivos na develop: a conclusão é por leitura.

Compilado na mutação: `gravar` em `bin/forge-mutante` dá uma data única a cada escrita do mutante e da restauração, então o filho `-I` não relê compilado de outra versão.

## Não executado
Nenhuma suíte nem mutação nesta máquina (só o módulo acima). Sem teste novo, não há vermelho antes do verde; sem linha de guarda mudada, não há mutante novo a declarar. A suíte inteira é a do CI no head.
