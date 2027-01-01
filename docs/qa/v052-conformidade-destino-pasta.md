---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-conformidade-destino-pasta
commit: fc2776d9fc0eaa197ea6446a70d4c63f1a32f424
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2027-01-01
---
# QA: v052, etapa E900.1570 (PR 2067), revalidação

Delta conferido: de `bc9343d9e35d6c0700c197e3b0cdc18b1f67112e` (reprovado por este papel) a `f2c41e58dce16ba536d52a39442d79286628fe12`.

- ci: f2c41e58dce16ba536d52a39442d79286628fe12 verde

Lido pelo `gh pr checks` no head: as 10 partes da suíte, instalação, conferência da catraca e as 3 specs de mutação do pedido passaram. Os demais itens não verdes são os de parecer e o de rótulo.

## Achados da rodada do head f2c41e58
- A3 (recomendado) hooks/conformidade.py:1515 · limite declarado no PR: opção fora da lista, abreviada ou oculta, logo antes do destino e com duas origens de dentro da configuração, ainda recusa cópia para fora. Nenhum comando do dia a dia caiu; as opções ocultas do rsync podem entrar na lista.

## Achados anteriores
- A1: segue fechado. Cada opção longa e curta dos cinco programas, tirada da ajuda de cada um, foi combinada com a origem protegida antes e depois do destino: 2826 linhas. As 2 que ficaram livres não gravam na pasta de configuração.
- A2: fechado. As linhas da sonda anterior voltaram a ser lidas como na base, e nenhuma das 12120 linhas do dia a dia traz recusa nova.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Cópia comum entre pastas comuns segue livre | sonda na base e no head | pasta comum, opções antes e depois | passou: nenhuma recusa nova em 2856 linhas |
| Nome não protegido entra na pasta de configuração | sonda na base e no head | nome fora da lista | passou: nenhuma recusa nova em 2895 linhas |
| Cópia da configuração para fora segue livre | sonda na base e no head; `test_duas_opcoes_antes_da_origem_seguem_livres_para_fora` | uma e duas opções, com opção fora da lista | passou: nenhuma recusa nova em 6369 linhas; limite no A3 |
| Formas de destino por pasta são recusadas | sonda por opção; `test_conformidade_destino_pasta` | origem antes e depois do destino, fim das opções | passou |
| Linha longa é decidida no prazo do hook | sonda de tempo na base e no head | muitas opções fora da lista | passou: acima do prazo, o head recusa |
| Custo do hook | suíte do CI | n/a | passou |
| Controle não fica mais fraco | sonda na base e no head; leitura do diff | n/a | passou |
| Acessibilidade e permissão de usuário | n/a | n/a | o PR não tem tela |

## Cenários e resultado real
- As linhas foram só lidas pelo hook, pelas classes de teste do projeto, nunca executadas.
- Sonda do dia a dia, completa: 12120 linhas lidas pelos dois hooks, base `0bb79246dde1bdb4f91f96953813b2657bd59e2f` (cópia conferida por resumo do arquivo) e head. Nenhuma recusa nova e nenhum aceite novo.
- Limite declarado no PR: só aparece com duas ou mais origens, a última delas dentro da configuração, e a opção entre ela e o destino. Não é forma de uso comum. Nas opções da ajuda dos cinco programas desta máquina, só uma, rara, do `rsync` fica fora da lista.
- Linha longa: com muitas opções fora da lista, o tempo da leitura cresce mais que a linha. O head recusa pelo prazo interno do hook em vez de deixar passar. Não é forma de uso comum; com muitos arquivos e sem essas opções, o tempo não muda de ordem.
- Vermelho antes do verde (`bin/forge-testes --vermelho`, só o módulo do pedido), sem teste que caia no head:

```
vermelho: base=0bb79246dde1 head=f2c41e58dce1 módulos=test_conformidade_destino_pasta (restrito por --modulos)
revertidos à base: changelog.d/v052-conformidade-destino-pasta.md, docs/hooks.md, hooks/conformidade.py
contagem: não prova (passa na base)=5; prova (API ausente)=4; prova (asserção)=11

vermelho: base=bc9343d9e35d head=f2c41e58dce1 módulos=test_conformidade_destino_pasta (restrito por --modulos)
revertidos à base: changelog.d/v052-conformidade-destino-pasta.md, docs/hooks.md, hooks/conformidade.py
contagem: não prova (passa na base)=17; prova (asserção)=3
```

- Contra o head reprovado, um dos 3 que caem é o teste do A2.
- Mutação: lida no log do CI, nos 3 checks do mesmo head. 39 mutantes declarados (16, 15 e 8), nenhum equivalente: 39 mortos, 0 vivos, 0 sem veredito.

```
forge-mutante: pedido=v052-conformidade-destino-pasta rev=33320ffc95fa spec=f027db12d07f7eab816def30bfe7b692ecf3ad362aa2600bb7b8ab5bfd1d158e
forge-mutante: pedido=v052-conformidade-destino-pasta-2 rev=33320ffc95fa spec=7f77a5b7306c2fbb3e05b18ec150e4f518eb697407cbc12d9015cce6f5fa0cc3
forge-mutante: pedido=v052-conformidade-destino-pasta-3 rev=33320ffc95fa spec=819bf7452e1074594cdc1c8bc5c733e9cb3dd44820352971154a142607a5611e
```

- Cobertura dos mutantes (`bin/forge-mutante --cobertura` na base do brief): saída 0.
- Afrouxamento real: nenhum em relação à base; o diff do PR só soma conferência.

## Não verificado
- Execução real das linhas e a configuração de verdade da máquina, por decisão do brief.
- Mutação local e o número do custo em passos: vale o check do CI.

---

# Revalidação no head fc2776d9

Delta conferido: de `f2c41e58dce16ba536d52a39442d79286628fe12` (aprovado por este papel) a `fc2776d9fc0eaa197ea6446a70d4c63f1a32f424`, um commit (E900.1606).

- ci: fc2776d9fc0eaa197ea6446a70d4c63f1a32f424 verde

Lido pelo `gh pr checks` no head: as 10 partes da suíte, instalação, conferência da catraca e as 3 specs de mutação do pedido passaram. Os itens não verdes são os de parecer e o de rótulo.

## Achados
- A3 (recomendado) hooks/conformidade.py:1518 · segue aberto: opção lida das duas formas antes do destino, com duas origens de dentro da configuração, recusa cópia para fora. O delta inclui na classe `--context` e o `--no-p` do rsync. Nenhum comando do dia a dia caiu.

## Achados das rodadas anteriores
- A1 e A2: seguem fechados. Nos dois heads aprovados, as linhas que deixaram de recusar são só as de letra ou opção que o programa da linha não tem.
- Defeito novo trazido pelo conserto: nenhum bloqueante.

## Sondas
- S1 · `cp -g` e `-m` e `-o` com arquivo protegido para a pasta de configuração · espera: recusa · obtido: recusa
- S2 · `cp --context` e `cp --no-preserve mode` da configuração para fora · espera: livre · obtido: livre
- S3 · `rsync -a --no-perms` da configuração para fora · espera: livre · obtido: livre
- S4 · `install` com dono, grupo e modo, arquivo comum para a configuração · espera: livre · obtido: livre
- S5 · linha com 2000 opções lidas das duas formas · espera: recusa no prazo · obtido: recusa pelo prazo do hook

## Critério → teste → resultado no head fc2776d9
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Opção que muda com a versão conta das duas formas | `test_opcao_que_muda_com_a_versao_do_programa_conta_das_duas_formas`; sonda nos dois heads | opção antes e depois do destino, abreviada | passou |
| Letra que só leva valor no `install` | `test_letra_que_so_leva_valor_no_install`; sonda nos dois heads | `cp`, `mv`, `ln` e `install` | passou |
| Cópia da configuração para fora segue livre | sonda nos dois heads | uma e duas origens de dentro | passou com uma origem; limite de duas no A3 |
| Linha longa não passa sem decisão | sonda de tempo pelo hook | 100, 500 e 2000 opções | passou: 0,6 s, 2,1 s e recusa pelo prazo |
| Controle não fica mais fraco | sonda nos dois heads; leitura do diff | n/a | passou |
| Acessibilidade e permissão de usuário | n/a | n/a | o PR não tem tela |

## Cenários e resultado no head fc2776d9
- Nenhuma linha de cópia foi executada: as opções saíram da ajuda de cada programa, e as linhas foram só lidas.
- Leitura das opções comparada entre os dois heads, com cada opção e cada prefixo: 58860 linhas de `cp`, 30420 de `mv`, 33660 de `install`, 28440 de `ln` e 188280 de `rsync`.
- Recusa nova para fora da configuração: só com duas origens de dentro dela (A3). As linhas com `-gt`, `-mt` e `-ot` apontam o destino para a configuração e são recusa correta.
- Linha longa: `--context` repetido agora é lido das duas formas e custa mais; acima do prazo interno, o hook recusa. Não é forma de uso comum.
- Vermelho antes do verde, sem teste que caia no head:

```
vermelho: base=f2c41e58dce1 head=fc2776d9fc0e módulos=test_conformidade_destino_pasta (restrito por --modulos)
revertidos à base: changelog.d/v052-conformidade-destino-pasta.md, docs/hooks.md, hooks/conformidade.py
mantidos no HEAD: tests/mutantes/v052-conformidade-destino-pasta-3.json, tests/mutantes/v052-conformidade-destino-pasta.json, tests/test_conformidade_destino_pasta.py
contagem: não prova (passa na base)=19; prova (asserção)=3
```

- Mutação: lida no log do CI do mesmo head. 46 mutantes declarados (16, 15 e 15), nenhum equivalente: 46 mortos (um por erro do teste sob o mutante), 0 vivos, 0 sem veredito. As linhas de guarda mudadas no delta têm mutante.

```
forge-mutante: pedido=v052-conformidade-destino-pasta rev=e8d3c33c97e3 spec=4c1fab6d8bb39b4f3d9384d500f90acda0dcdb9b65c2676a8cb002d997ce7cf1
forge-mutante: pedido=v052-conformidade-destino-pasta-2 rev=e8d3c33c97e3 spec=7f77a5b7306c2fbb3e05b18ec150e4f518eb697407cbc12d9015cce6f5fa0cc3
forge-mutante: pedido=v052-conformidade-destino-pasta-3 rev=e8d3c33c97e3 spec=d523d8f2eddba1a0d19ed5849f370a99c0288e77e5f8d999ca375ce35d8a333e
```

- Cobertura dos mutantes (`bin/forge-mutante --cobertura` na base do brief): saída 0.
- `afrouxamento real:` nenhum. Em relação à base, o diff do PR só soma conferência; em relação ao head aprovado, a leitura só deixa de recusar linha de letra ou opção que o programa não tem.

## Não verificado no head fc2776d9
- Execução real das linhas, versões antigas dos programas e a configuração de verdade da máquina.
- Mutação local: vale o check do CI.
