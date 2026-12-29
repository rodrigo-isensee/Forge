---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-tira-tmp-pack
commit: d58c0d88dc86777c9f9dbc4b74f29af9692e11e3
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-27
---
# QA: v049, o varrer --apagar tira o tmp_pack velho (E1.4115, PR 1834)

Veredito: aprovado. A limpeza tira só a sobra velha do git no que foi exercitado, e não mudou o destino de cópia nenhuma. O apagar só rodou em pasta descartável.

- ci: d58c0d88dc86777c9f9dbc4b74f29af9692e11e3 verde

`gh pr checks 1834`: suíte nas 10 partes, mutação (2 specs), catraca, instalação e bateria (passos, verificações longas, pareceres) concluídos e verdes; pendente só `bateria (espera parecer)`.

## Achados

- A1 (recomendado) bin/forge-copia:2072 · um processo que nega /proc/<pid>/fd segura tudo; com usuário comum é o esperado (processos de root), e a meta não fecha. Não medido aqui: a contagem fora do sandbox, pedida antes da junção, segue em aberto.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 sobra com mais de 1 dia sai no principal e nas cópias | CT-1 | 25 h | passou |
| CA-2 sobra com menos de 1 dia fica | CT-1 e teste do limite exato de 24 h | 23 h, 24 h, data no futuro | passou |
| CA-3 sobra de um fetch vivo fica | CT-2 | data de 3 dias com o arquivo aberto | passou |
| CA-4 sobra de cópia protegida fica | CT-3 | `base`, `dono-x` | passou |
| CA-5 git fsck passa depois | CT-1 | 6 repositórios | passou |
| CA-6 o --seco diz e não apaga | CT-4 | árvore igual antes e depois | passou |
| CA-7 nada além da sobra velha sai | CT-5 | nome, tipo, links, link simbólico, troca | passou |
| CA-8 nenhuma cópia muda de destino | CT-6 | entrada por entrada | passou |
| CA-9 no sandbox não apaga | teste do PR no módulo novo | variável presente, mesmo vazia | passou |

## Cenários e resultado real

### CT-1 a CT-4: git de verdade em pasta descartável
Arnês: o dos testes do PR (HOME, estado e cópias temporários; `SANDBOX_RUNTIME` retirado só ali; o programa vê só os processos do próprio teste). Cada sobra veio de um `git fetch` real parado no meio do pack e morto com SIGKILL; só a idade foi ajustada por `utime`. O fetch vivo ficou parado, com 6 processos, e foi solto depois da limpeza.

```
velho 25h+ principal: saiu
velho 25h+ c1: saiu
velho 25h+ c2: saiu
velho 25h+ base: ficou
velho 25h+ dono-x: ficou
velho 25h+ outro-repo: saiu
novo 23h principal: ficou
novo 23h c1: ficou
fetch vivo (c2, mtime 3 dias): ficou
fetch vivo terminou com rc 0
fsck principal, c1, c2, base, dono-x, outro-repo: rc=0
```

- `--seco`: rc 0, árvore idêntica; disse `tiraria o tmp_pack velho '<caminho>' (<tamanho> MB)` para os mesmos arquivos que o `--apagar` depois tirou.
- Fetch vivo: `aviso: tmp_pack velho: fica '<caminho>' (0.3 MB): aberto pelo processo <pid>`.
- `outro-repo` (outro origin, dentro da pasta das cópias): a entrada fica, a sobra velha dela sai. É sobra de git, mas numa entrada que o varrer não apaga.

### CT-5: nada além da sobra velha
`python3 -m unittest tests.test_forge_copia_tmp_pack tests.test_testes_tocados`: 275 testes, OK, 1 pulado (`/proc` de outro namespace de pid, em teste que o diff não toca).

`bin/forge-testes --vermelho 1c7699cd --modulos test_forge_copia_tmp_pack`:

```
vermelho: base=1c7699cd73fa head=d58c0d88dc86 módulos=test_forge_copia_tmp_pack (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v049-copia-tira-tmp-pack.md
contagem: prova (API ausente)=12; prova (asserção)=8
```

Os 20 testes saíram `H=ok` e `prova`.

Mutação: a do CI, por ordem do brief (sem rodada local). `bin/forge-mutante --cobertura --base 1c7699cd` local: toda condição mudada tem mutante declarado. Jobs `mutação (specs do diff)` (`tests/mutantes/v049-copia-tira-tmp-pack.json` e `-2.json`), `base=1c7699cd73fa94f088446daae6a2cf85a75e50e8`, `rev=c5fe773927a4` (o merge do PR): 26 de 26 morreram, nenhum sobrevivente nem sem veredito. Quatro morreram por erro do teste com o controle verde (guardas em `bin/forge-copia` 2084, 2112, 2121 e 2103).

### CT-6: --seco da develop e do head, em cópias reais
`varrer --seco` de cada versão (`git archive`), rodado de `/workspaces/Forge`, na ordem develop, head, head, develop.

| Rodada | Versão | Tempo | Resumo |
|---|---|---|---|
| 1 | develop 1c7699cd | 117,36 s | 36 sairiam, 86 ficam |
| 2 | head d58c0d88 | 119,96 s | 37 sairiam, 85 ficam |
| 3 | head d58c0d88 | 119,91 s | 37 sairiam, 85 ficam |
| 4 | develop 1c7699cd | 118,33 s | 37 sairiam, 85 ficam |

- Rodadas 3 e 4: idênticas, linha por linha.
- Única diferença entre 1 e 2: uma cópia deixou o `uso recente (menos de 60 min)` com o passar do tempo; a develop deu o mesmo na rodada 4.
- Nenhuma linha de tmp_pack: 0 arquivos com esse nome nos packs do principal e das cópias.
- Carga (`cpu.stat`, `usage_usec`): 220166909662 no início e 220888493326 no fim; `cpu.pressure` não existe aqui.
- O sandbox negou um destino de rede (`cafe.github.com:443`) durante as rodadas; não foi liberado.

### Respostas
- **Algo que não é sobra velha do git pode ser apagado?** Não, no que foi exercitado. Só sai nome exato, arquivo comum, um link, mais de 24 h e sem processo com ele aberto, em pasta aberta sem seguir link. Limites que o PR já declara: um arquivo posto à mão com esse nome e velho sairia; processo que o `/proc` não mostra só é protegido pela idade; resta o instante entre a conferência e o unlink.
- **Alguma cópia muda de destino?** Não. A etapa não devolve veredito, o `uso_recente` (`bin/forge-copia:1756`) não lê a pasta de pack, a falha só avisa (teste do módulo novo) e o CT-6 bateu.

## Não verificado
- O apagar em repositório real.
- Quantos processos negam `/proc/<pid>/fd` fora do sandbox (A1).
- A base de objetos compartilhada, fora deste diff.

## Fora do diff
No ensaio do CT-1, uma cópia limpa e de item encerrado, com um `git fetch` vivo dentro dela, saiu como `apagada` no `--apagar`. O diff não toca esse caminho.
