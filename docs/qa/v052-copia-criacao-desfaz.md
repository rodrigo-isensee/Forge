---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-copia-criacao-desfaz
commit: f92448a1b3702a8e2f3b6e230c7290e0af70d17c
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-30
---
# QA: v052, a criação de cópia parada no meio (E900.1136, PR 2010)

Reprovado por um defeito: a segunda criação de worktree no mesmo destino apaga o registro da worktree que a primeira já entregou. Na develop isso não acontece. A parada por sinal, no resto da matriz, desfaz como o pedido descreve.

- ci: f92448a1b3702a8e2f3b6e230c7290e0af70d17c verde
<!-- gh pr checks 2010: tudo pass ou skipping no head, com as 10 partes da suíte e as specs de mutantes do diff. -->
afrouxamento real: não. Nenhuma recusa sai e uma entra (destino que outra criação ocupa); as specs de mutantes antigas só foram reapontadas para as linhas novas, e a lista de ids repetidos tolerados encolhe. O defeito abaixo é erro do código novo, não controle afrouxado.

## Achados
- A1 (bloqueante) bin/forge-copia:415 · o desfazer apaga registro de worktree sem ter a pasta: a 2a criação no mesmo destino, recusada ou parada por sinal, apaga o registro da 1a, já pronta, e o git nela sai 128. Na develop fica intacta. Falta teste com o registro da outra.

## A1: passos, esperado e obtido
Severidade: alta. Os arquivos ficam no disco, mas a worktree deixa de ser um repositório e o índice dela (o que estava em `git add`) se perde. Dono: `tech-lead`.

Passos, em repositório e HOME descartáveis (`<caso>`), com um `git` falso no PATH que só segura a criação B:

1. o falso repassa tudo ao git real; no `update-ref -m "forge-copia: worktree" refs/heads/melhoria/b` de B, roda o git real, cria um arquivo de marca e espera um arquivo de soltura;
2. dispare B: `forge-copia worktree <caso>/home/.forge-contrib/wt/n1 --branch melhoria/b`;
3. com B parada, rode A inteira: o mesmo comando com `--branch melhoria/a` (sai 0, `git status` em `n1` sai 0);
4. solte B e rode `git -C <caso>/home/.forge-contrib/wt/n1 status`.

Esperado: B é recusada e `n1` segue a worktree de A.

Obtido (caminhos encurtados para `<caso>`):

```
== develop: A rc=0 destino=8 itens registros=1 branches=['melhoria/a', 'melhoria/b']
   B rc=1
   saida de B: fatal: '<caso>/home/.forge-contrib/wt/n1' already exists / forge-copia: a worktree falhou; apaguei a branch melhoria/b que criei para ela
   depois de B: destino=8 itens registros=1 branches=['melhoria/a']
   git -C <destino de A> status rc=0
== head: A rc=0 destino=8 itens registros=1 branches=['melhoria/a', 'melhoria/b']
   B rc=1
   saida de B: forge-copia: recusado: outro processo ocupou <caso>/home/.forge-contrib/wt/n1 ou cria uma cópia ali agora / forge-copia: a worktree falhou; apaguei a branch melhoria/b que criei para ela
   depois de B: destino=8 itens registros=0 branches=['melhoria/a']
   git -C <destino de A> status rc=128 fatal: not a git repository: <caso>/origem/.git/worktrees/n1
```

A mesma ordem, com SIGTERM em B no lugar de deixá-la seguir:

```
develop: A rc=0 B rc=-15 destino=8 itens registros=1 | status de A rc=0
head:    A rc=0 B rc=-15 destino=8 itens registros=0 | status de A rc=128
saida de B no head: forge-copia: parei no meio da criação: apaguei o que ela criou
```

Sem falso nenhum, duas criações disparadas juntas (atraso de 0 a 116 ms), 60 rodadas por lado:

```
develop worktree rodadas=60 {'uma criou, inteira': 60}
head    worktree rodadas=60 {'uma criou, inteira': 59, 'nenhuma criou (registro sumiu sob a vencedora: index.lock No such file / not a git repository)': 1}
develop clone    rodadas=60 {'uma criou, inteira': 60}
head    clone    rodadas=60 {'uma criou, inteira': 60}
```

Causa, pela leitura do diff: `Criacao.desfazer` chama `self.registros()` e `tirar_administracao` mesmo com `self.fd` vazio, isto é, sem a pasta ser desta chamada. A `foto` é tirada antes de `abrir`, então o registro que outra criação grava entre as duas passa por "desta chamada". O teste `test_duas_criacoes_no_mesmo_destino_a_segunda_recusa_e_nao_apaga` (linha 338) usa `Criacao` sem `comum`, e não enxerga registro. O conserto pede um teste com o registro de outra criação e o mutante da guarda nova.

## Critério → teste → resultado
Os critérios vêm da etapa E900.1029 e do brief; não há especificação com `CA-n`. Plano e sonda escritos no QA, com o código já pronto.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: criar, clonar e abrir worktree parados por Ctrl-C ou SIGTERM não deixam nada pela metade, e repetir funciona | CT-01 | destino ausente e vazio | passou |
| CA-2: o que já existia fica | CT-02 | destino não vazio | passou |
| CA-3: duas criações no mesmo destino, só sai o que a própria chamada criou | CT-03 | concorrência | falhou (A1) |
| CA-4: a criação que termina fica inteira | `test_a_criacao_que_termina_fica_inteira`; rodadas de CT-03 | n/a | passou |
| CA-5: os testes novos provam o conserto | CT-04 | base sem o conserto | passou |

## Cenários e resultado real
CT-01, develop e head lado a lado. Ctrl-C é o byte enviado a um terminal de verdade; SIGTERM vai só à ferramenta. Pontos de parada: depois do `git clone` ou do `git worktree add`, no meio do checkout e no meio do `npm`. Cada um com destino ausente e vazio, nos dois modos.

- head, as 24 combinações: o sinal saiu pelo próprio código (-2 ou -15), o destino voltou ao que era (ausente ou vazio), sem registro nem branch, e a repetição saiu 0;
- develop, as mesmas 24: em todas sobrou pasta, registro ou branch, e a repetição foi recusada (1 ou 2).

CT-02: destino com arquivo de outro, nos dois modos: develop e head recusam com 2 e o arquivo fica.

CT-03: descrito em A1.

CT-04: `bin/forge-testes --vermelho bb8a7215926e2070d6f4b3370e4ad6e80c72cf51 --modulos test_copia_criacao_desfaz`, rodado como root (a ferramenta avisa que falha de permissão não aparece assim):

```
vermelho: base=bb8a7215926e head=f92448a1b370 módulos=test_copia_criacao_desfaz (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v052-copia-criacao-desfaz.md
contagem: não prova (passa na base)=2; prova (API ausente)=10; prova (asserção)=14; prova (exceção)=1
```

Os 27 testes no head: `python3 -m unittest -q tests.test_copia_criacao_desfaz`, `Ran 27 tests`, `OK`.

Mutantes: a rodada é a do CI, verde no head (`mutação (specs do diff)`); não rodei localmente, por carga. `bin/forge-mutante --cobertura --base bb8a7215926e2070d6f4b3370e4ad6e80c72cf51` sai 0: nenhuma condição Python mudada sem mutante declarado ou isenção.

Fora do escopo desta rodada: acessibilidade (não há tela). A suíte inteira é a do CI.
