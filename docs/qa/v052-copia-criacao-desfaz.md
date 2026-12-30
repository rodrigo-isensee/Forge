---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-copia-criacao-desfaz
commit: 0463cbc284cde191867a02c1a6d3468ca0a8158e
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-30
---
# QA: v052, a criação de cópia parada no meio (E900.1240, PR 2010, volta 3)

Aprovado. O A5 fechou: o `post-checkout` da criação por worktree recebe o mesmo que o `git worktree add` puro. A2 e A3 seguem fechados. Sobra um caso estreito, igual no head anterior, como recomendado (A6). Delta revisto: `7e038abfc..0463cbc28`.

- ci: 0463cbc284cde191867a02c1a6d3468ca0a8158e verde
<!-- gh pr checks 2010: as 10 partes da suíte e as specs de mutantes do diff em pass. Fora os `bateria`, em aberto só os estados de parecer (`pareceres` e `parecer-seguranca`, este ainda com o veredito da volta anterior). -->
afrouxamento real: não. Nenhuma recusa nem conferência existente fica mais fraca. O delta troca o passo que grava os arquivos e chama o hook do repositório como o git o chamaria.

## Achados
- A6 (recomendado) bin/forge-copia:368 · com terminal, SIGTERM só na ferramenta mata o filho direto e não o neto: hook que deixa um processo a gravar pelo caminho inteiro recria o destino depois do desfazer, e repetir recusa. Igual em c8f3ae82c.

## A5: fechado (CT-08)
Repositório e HOME descartáveis; o hook grava argumentos, `$0`, pasta, arquivos, entrada, umask, sinais, descritores, `GIT_*`, `PATH` e `PWD`. Três implementações: `git worktree add` puro, develop (bb8a7215) e head.

Cenários (13): `core.hooksPath` relativo chamado da raiz, de subpasta, de worktree ligada e de subpasta dela; hooks padrão da raiz e de subpasta; `core.hooksPath` absoluto e com `~`; hook sem shebang, sem permissão de executar e que sai com erro; `GIT_*` de quem chama; `GIT_EXEC_PATH` já no ambiente.

- Head igual ao puro nos 13 quanto a qual hook roda, argumentos (ref nulo, sha, 1), pasta e ambiente `GIT_*` e `PATH`; `GIT_DIR` e `GIT_WORK_TREE` postos pelo git não chegam ao hook.
- A única diferença vista é `OLDPWD`, que o `sh` intermediário preenche com a pasta de quem chamou. Não é achado.
- Sem permissão de executar, o hook não roda em nenhuma das três; o head não imprime a dica do git. Cosmético, não é achado.
- Hook que sai com erro: o puro sai 7 e deixa tudo; a develop sai 1, apaga a branch e deixa pasta e registro; o head sai 1 e não deixa nada. A diferença para a develop é anterior a este delta e segue a regra de não deixar nada pela metade.

## A2 e A3: seguem fechados
80 rodadas, destino ausente e vazio alternados; cada parada conferiu pasta, branch e registro, e repetiu a criação.

| Parada | Ctrl-C em terminal | SIGTERM na ferramenta | SIGTERM no grupo | SIGTERM na ferramenta, com terminal |
|---|---|---|---|---|
| na gravação (`read-tree`, 3000 arquivos) | 16 | 12 | 12 | - |
| dentro do hook | 6 | 6 | 6 | 6 |
| dentro do hook que abre um neto | 4 | 4 | 4 | 4 |

As 80 sem sobra e com repetição rc=0. Na última coluna a ferramenta era a líder da sessão do terminal, e a saída dela encerra o neto; o A6 é o caso em que não é.

## A6: passos, esperado e obtido
Severidade: baixa. Dono: `tech-lead`. Destino: E900.1030. Não bloqueia: pede terminal, sinal enviado só ao pid da ferramenta e um hook com processo próprio que grava pelo caminho inteiro do destino.

1. `post-checkout`: `sh -c 'while :; do mkdir -p <destino>/neto/x; sleep 0.05; done'`;
2. num terminal com um shell à frente (a ferramenta não é a líder da sessão), criar a worktree e mandar SIGTERM ao pid da ferramenta.

Esperado: a pasta não volta. Obtido: a ferramenta diz `apaguei o que ela criou`, o neto recria o destino e repetir sai 2 (`o destino já existe`). No head, 2 sobras em 4 (destino ausente e vazio); em c8f3ae82c, o mesmo, 2 em 4. Sem o neto, 4 em 4 limpas. A função `filho` não mudou no delta.

## Critério → teste → resultado
Os critérios vêm das etapas E900.1029 e E900.1240; não há especificação com `CA-n`.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: parados por Ctrl-C ou SIGTERM, criar e clonar não deixam nada pela metade, e repetir funciona | rodadas de parada acima e o módulo | momento do sinal | passou (A6 recomendado) |
| CA-2: o que já existia fica | testes `SoODesta` | destino não vazio | passou |
| CA-3: duas criações no mesmo destino, só sai o que a própria chamada criou | testes `DuasNoMesmoDestino` | concorrência | passou |
| CA-4: a criação comum segue igual | CT-08 | qual hook, argumentos e ambiente | passou (A5 fechado) |
| CA-5: os testes novos provam o conserto | vermelho abaixo | base sem o conserto | passou |

## Testes e mutação
`python3 -m unittest -q tests.test_copia_criacao_desfaz` no head: `Ran 45 tests`, `OK`.

Vermelho, manual, numa cópia descartável do head com o `bin/forge-copia` de c8f3ae82c, classe `HookDaCriacao`: `Ran 5 tests`, `FAILED (failures=7)`, os cinco testes caem.

```
FAIL: test_a_parada_no_meio_do_hook_desfaz_tudo (em_grupo=False e True)
FAIL: test_o_git_dir_de_quem_chamou_nao_chega_ao_hook
FAIL: test_o_hook_sem_permissao_de_executar_nao_roda_nem_barra
FAIL: test_recebe_o_mesmo_que_o_git_worktree_add_da (pasta='origem' e 'sub')
FAIL: test_sem_saber_qual_e_o_hook_a_criacao_falha_e_se_desfaz
```

Mutantes: a rodada é a do CI, verde no head. `bin/forge-mutante --cobertura --base 7e038abfc` dá `bin/forge-copia:557` como coberta por mutante declarado.

Carga alta na rodada (loadavg entre 14 e 20): as contagens de sorteio são indicativas. Acessibilidade fora do escopo (não há tela).
