---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-copia-criacao-desfaz
commit: d3215c50fef5415bbdcff381852c8278fc06a691
parecer: reprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 1
bugs_baixos: 1
data: 2026-12-30
---
# QA: v052, a criação de cópia parada no meio (E900.1170, PR 2010, volta 1)

Reprovado. O A1 do parecer anterior (sobre f92448a1b) está resolvido: o registro da outra criação fica. O conserto trouxe outro defeito: a worktree parada por Ctrl-C ou SIGTERM enquanto o git ainda cria passa a sobrar pela metade, e repetir no mesmo destino é recusado.

- ci: d3215c50fef5415bbdcff381852c8278fc06a691 verde
<!-- gh pr checks 2010: pass ou skipping no head, com as 10 partes da suíte e as specs de mutantes do diff; só `bateria (espera parecer)` pendente. -->
afrouxamento real: não. Nenhuma recusa sai, o desfazer passou a apagar menos, e os testes das specs de mutantes só foram reapontados ou ampliados. Os achados abaixo são erro de código, não controle afrouxado.

## Achados
- A2 (bloqueante) bin/forge-copia:417 · Ctrl-C no terminal durante o checkout da worktree: o git tira o próprio registro, o desfazer não acha prova e deixa arquivos e branch; repetir sai 2. 20 de 40 rodadas; em f92448a1b repetir saiu 0 nas 20.
- A3 (bloqueante) bin/forge-copia:414 · SIGTERM antes de o git gravar o HEAD da worktree nova: o registro não passa no filtro por branch; ficam destino com .git, registro e branch, e repetir sai 2. Em f92448a1b desfazia tudo.
- A4 (recomendado) bin/forge-copia:425 · git morto na parada com a trava da branch aberta deixa o <branch>.lock: a branch não se apaga e repetir sai 1. Já era assim em f92448a1b (fora do delta): vira cartão.

## A2: passos, esperado e obtido
Severidade: alta. É a parada mais comum, sem filtro, hook ou segunda criação. Sobram a branch e uma pasta que a própria ferramenta não deixa reusar; a saída é apagar à mão. Dono: `tech-lead`.

Passos, em repositório e HOME descartáveis (`<caso>`):

1. repositório com 3000 arquivos pequenos, com `origin/develop`;
2. num terminal de verdade (`pty`), `forge-copia worktree <caso>/home/.forge-contrib/wt/n1 --branch melhoria/a`;
3. quando o checkout já gravou parte dos arquivos, envie o byte do Ctrl-C;
4. repita o mesmo comando.

Esperado (CA-1): nada fica e a repetição sai 0.

Obtido no head, em duas rodadas de 20 (9 e 11 recusas na repetição):

```
destino=46 itens registros=[] branches=['develop', 'melhoria/a']
^Cforge-copia: parei no meio da criação: <caso>/home/.forge-contrib/wt/n1 tem algo que não provo ser desta chamada, e não apaguei nada dela; a branch refs/heads/melhoria/a fica
repetir: forge-copia: recusado: o destino já existe e não está vazio; nunca reuse a cópia de outro agente: use o nome único <caso>/home/.forge-contrib/wt/a
```

Também saiu `destino=60 itens registros=['n1']` com a mesma mensagem.

Lado a lado, o mesmo roteiro:

| Lado | Rodadas | Sobrou algo | Repetir recusado |
|---|---|---|---|
| head d3215c50f | 40 | 20 | 20 (rc 2) |
| f92448a1b | 20 | 2 (registro, sem pasta nem branch) | 0 |
| develop bb8a7215 | 20 | 20 (branch, às vezes a pasta) | 20 (rc 1 ou 2) |

Frente à develop não é piora; frente ao que o PR promete e ao head anterior, é.

## A3: passos, esperado e obtido
Severidade: média (janela curta; a saída é apagar à mão). Passos:

1. no repositório descartável, um hook `reference-transaction` que espera quando vê, em `prepared`, `ref:refs/heads/melhoria/a HEAD` (o registro e o `.git` do destino já existem; o `HEAD` ainda não);
2. `forge-copia worktree <destino> --branch melhoria/a`, e SIGTERM na ferramenta durante a espera;
3. repita o comando.

```
== f92448a1b: rc=-15 destino=ausente registros=[] branches=['develop']   | repetir: rc=0
== head:      rc=-15 destino=1 itens registros=['n1'] branches=['develop', 'melhoria/a']
   saida: forge-copia: parei no meio da criação: <caso>/home/.forge-contrib/wt/n1 tem algo que não provo ser desta chamada, e não apaguei nada dela; a branch refs/heads/melhoria/a fica
   repetir: rc=2 forge-copia: recusado: o destino já existe e não está vazio
== develop:   rc=-15 destino=6 itens registros=['n1'] branches=['develop', 'melhoria/a']   | repetir: rc=2
```

Sem hook: SIGTERM sorteado entre 0 e 40 ms depois do início do `git worktree add`, 120 rodadas, caiu nessa janela 2 vezes no head e nenhuma em f92448a1b.

Causa de A2 e A3, pela leitura do delta: a prova de que o conteúdo é desta chamada passou a ser um registro com o `HEAD` na branch. Esse registro ainda não está completo no começo do `git worktree add`, e o próprio git o apaga quando recebe o Ctrl-C. Os testes de parada sinalizam só a ferramenta, ou o grupo com o git já terminado; falta o caso do sinal com o git ainda criando.

## A4: evidência
Hook `reference-transaction` parado em `prepared` na atualização de `refs/heads/melhoria/a` durante o checkout, e SIGTERM: no head e em f92448a1b, `travas: ['a.lock']`, `a branch refs/heads/melhoria/a fica`, repetir rc=1 (`a branch já existe (ou o git recusou criá-la)`). O parecer anterior não pegou este caso: os pontos de parada dele não caíam com a trava aberta.

## Critério → teste → resultado
Os critérios vêm da etapa E900.1029 e do brief; não há especificação com `CA-n`.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: parados por Ctrl-C ou SIGTERM, criar e clonar não deixam nada pela metade, e repetir funciona | CT-01, CT-05, CT-06 | momento do sinal | falhou (A2, A3; A4 fora do delta) |
| CA-2: o que já existia fica | testes `SoODesta` | destino não vazio | passou |
| CA-3: duas criações no mesmo destino, só sai o que a própria chamada criou | CT-03 (sonda de A1) | concorrência | passou |
| CA-4: a criação comum segue igual | CT-07 | destino ausente e vazio | passou |
| CA-5: os testes novos provam o conserto | CT-04 | base sem o conserto | passou |

## Cenários e resultado real
CT-03, a sonda do A1 refeita (B segura no `update-ref`, A termina, B segue ou leva SIGTERM):

```
== develop: depois de B (segue ou SIGTERM): registros=['n1'] | status de A rc=0
== f92448a1b: registros=[] | status de A rc=128 fatal: not a git repository
== head: registros=['n1'] | status de A rc=0 (B segue: rc=1, "outro processo ocupou"; B com SIGTERM: rc=-15)
```

CT-01 (`worktree` e `clone`; depois do git, no meio do checkout com filtro e no meio do `npm`; destino ausente e vazio; Ctrl-C em terminal e SIGTERM só na ferramenta):

```
== develop: 24 combinações, sobrou algo nas 24
== head: 24 combinações, 23 iguais ao estado de antes e repetir rc=0; 1 sobrou (worktree, checkout, vazio, Ctrl-C: é o A2)
```

CT-05 é o roteiro do A2; CT-06, os do A3 e do A4.

CT-07, criação comum com `--instalar`, `worktree` e `clone`, destino ausente e vazio: rc 0, e estado, `status`, branch, arquivos e saída de erro iguais entre develop e head; no `stdout` só muda o sha do commit de mentira.

CT-04, rodado como root (a ferramenta avisa que falha de permissão não aparece assim):

```
vermelho: base=f92448a1b370 head=d3215c50fef5 módulos=test_copia_criacao_desfaz (restrito por --modulos)
revertidos à base: bin/forge-copia, docs/qa/v052-copia-criacao-desfaz.md, docs/reviews/v052-copia-criacao-desfaz.md, docs/security/v052-copia-criacao-desfaz.md
mantidos no HEAD: tests/mutantes/v052-copia-criacao-desfaz-2.json, tests/mutantes/v052-copia-criacao-desfaz-3.json, tests/mutantes/v052-copia-criacao-desfaz.json, tests/test_copia_criacao_desfaz.py
contagem: não prova (passa na base)=28; prova (asserção)=8
```

Os 36 testes no head: `python3 -m unittest -q tests.test_copia_criacao_desfaz`, `Ran 36 tests`, `OK`.

Mutantes: a rodada é a do CI, verde no head (`mutação (specs do diff)`); não rodei localmente, por carga. `bin/forge-mutante --cobertura --base f92448a1b3702a8e2f3b6e230c7290e0af70d17c` lista as linhas 385 e 413 a 418 como cobertas por mutante declarado.

Os tempos das janelas (A2, A3) variam com a máquina: a carga na rodada era alta (loadavg perto de 20), então a proporção é indicativa; o A3 com hook é determinístico. Acessibilidade fora do escopo (não há tela). A suíte inteira é a do CI.
