---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-copia-criacao-desfaz
commit: c8f3ae82c112a1e9c0d1db3ff873cdadc7b56852
parecer: reprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 0
data: 2026-12-30
---
# QA: v052, a criação de cópia parada no meio (E900.1212, PR 2010, volta 2)

Reprovado por um achado novo do delta (A5). A2 e A3 do parecer anterior (sobre d3215c50f) fecharam e a matriz de parada não regrediu. A criação comum deixou de ser igual: o hook `post-checkout` do repositório passa a receber outros argumentos e outro ambiente em `forge-copia worktree`.

- ci: c8f3ae82c112a1e9c0d1db3ff873cdadc7b56852 verde
<!-- gh pr checks 2010: pass ou skipping no head, com as 10 partes da suíte e as specs de mutantes do diff; só `bateria (espera parecer)` pendente. -->
afrouxamento real: não. Nenhuma recusa nem conferência existente fica mais fraca. As três guardas de mutante que saíram protegiam o código apagado (o filtro dos registros), e entraram seis no lugar. O A5 é defeito de comportamento, não controle do Forge afrouxado.

## Achados
- A5 (bloqueante) bin/forge-copia:553 · na criação comum pela worktree, o post-checkout do repositório recebe o HEAD anterior igual ao novo, não o ref nulo, e herda GIT_DIR e GIT_WORK_TREE. Hook que prepara a cópia nova pelo ref nulo deixa de rodar, sem aviso.

## A5: passos, esperado e obtido
Severidade: média (há contorno: rodar o preparo à mão). Dono: `tech-lead`.

Passos, em repositório e HOME descartáveis:

1. no repositório, o hook `post-checkout`: `[ "$1" = 0000000000000000000000000000000000000000 ] && : > preparado-pelo-hook`, seguido de `exit 0`;
2. `forge-copia worktree <caso>/home/.forge-contrib/wt/n1 --branch melhoria/a`;
3. veja se o arquivo nasceu na cópia nova.

Esperado (CA-4, e o contrato do git para `git worktree add`, em githooks): o primeiro argumento é o ref nulo e o preparo roda.

Obtido:

```
== develop (bb8a7215): rc=0 preparo do hook na cópia nova: rodou
== d3215c50f: rc=0 preparo do hook na cópia nova: rodou
== c8f3ae82c: rc=0 preparo do hook na cópia nova: NAO rodou
```

O que o hook recebe, lado a lado:

```
== develop: args: 0000000000000000000000000000000000000000 <sha> 1   (sem GIT_DIR nem GIT_WORK_TREE)
== c8f3ae82c: args: <sha> <sha> 1
   GIT_DIR=<caso>/origem/.git/worktrees/n1
   GIT_WORK_TREE=.
```

Causa: a gravação dos arquivos passou do `git worktree add` para um `git switch` para a branch em que o `HEAD` já está, com `--git-dir` e `--work-tree`. O `switch` também acrescenta `Already on '<branch>'` à saída de erro e não imprime mais `HEAD is now at`. O clone não muda.

## A2, A3 e A4 do parecer anterior
- **A2: fechado.** Ctrl-C em terminal durante a gravação dos arquivos, 3000 arquivos, 40 rodadas: as 40 desfizeram, e repetir saiu 0 em todas (antes, 20 de 40 sobravam).
- **A3: fechado.** Com o git segurado no registro sem `HEAD`, 8 combinações (Ctrl-C em terminal, SIGTERM só na ferramenta, SIGTERM e SIGHUP no grupo; destino ausente e vazio): no head, as 8 sem registro nem branch e repetir rc=0; em d3215c50f, as 8 sobram e repetir rc=2. SIGTERM sorteado entre 0 e 200 ms, 160 rodadas: 35 paradas tratadas, todas limpas com repetição rc=0; 125 terminaram a cópia inteira antes do tratamento.
- **A4:** não reproduz mais. A gravação dos arquivos não atualiza a ref da branch, e o ponto de parada antigo não é alcançado.

No Ctrl-C em terminal com o destino que já existia vazio, um hook que o próprio sinal derruba faz o git falhar e remover a pasta. A develop faz o mesmo; repetir sai 0. Não é achado.

## Critério → teste → resultado
Os critérios vêm da etapa E900.1029 e do brief; não há especificação com `CA-n`.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: parados por Ctrl-C ou SIGTERM, criar e clonar não deixam nada pela metade, e repetir funciona | CT-01, CT-05, CT-06 | momento do sinal | passou |
| CA-2: o que já existia fica | testes `SoODesta` | destino não vazio | passou |
| CA-3: duas criações no mesmo destino, só sai o que a própria chamada criou | CT-03 e o teste da outra na mesma branch | concorrência | passou |
| CA-4: a criação comum segue igual | CT-07, CT-08 | hook e sparse do repositório | falhou (A5) |
| CA-5: os testes novos provam o conserto | CT-04 | base sem o conserto | passou |

## Cenários e resultado real
- CT-01, `worktree` e `clone` com `--instalar`; paradas no meio dos arquivos, depois do git, no `npm` e, na worktree, logo depois do `git worktree add --no-checkout`; destino ausente e vazio; Ctrl-C e SIGTERM: 28 combinações, todas iguais ao estado de antes, repetir rc=0.
- CT-03, corrida no mesmo destino (B segura no `update-ref`, A termina, B segue ou leva SIGTERM): no head o registro e a cópia de A ficam, `status` rc=0.
- CT-07, `sparse-checkout` no principal: develop, d3215c50f e head entregam os mesmos arquivos, `status` limpo.
- CT-08, o roteiro do A5.
- CT-04, o `bin/forge-copia` de d3215c50f com os testes do head, numa cópia descartável:

```
FAIL: test_ctrl_c_no_terminal_com_os_arquivos_pela_metade (vez=1)
  'apaguei o que ela criou' not found in "... tem algo que não provo ser desta chamada, e não apaguei nada dela ..."
FAIL: test_com_o_registro_ainda_sem_head (em_grupo=False)
  'apaguei o que ela criou' not found in "... tem algo que não provo ser desta chamada, e não apaguei nada dela ..."
```

O `forge-testes --vermelho d3215c50f --modulos test_copia_criacao_desfaz` não terminou no teto de 168 s do comando, pela carga; a prova acima é a manual, teste a teste.

No head: `python3 -m unittest -q tests.test_copia_criacao_desfaz`, `Ran 40 tests`, `OK`. Nenhum deles olha o que o hook recebe na criação comum.

Mutantes: a rodada é a do CI, verde no head; não rodei localmente, por carga. `bin/forge-mutante --cobertura --base d3215c50fef5415bbdcff381852c8278fc06a691` dá as linhas 406, 409, 551 e 553 de `bin/forge-copia` como cobertas por mutante declarado.

Carga alta na rodada (loadavg perto de 20 em 4 processadores): as proporções dos sorteios são indicativas; as provas com hook são determinísticas. Acessibilidade fora do escopo (não há tela). A suíte inteira é a do CI.
