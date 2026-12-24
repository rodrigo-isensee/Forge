---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-arquivar-em-lote
commit: 710a937dc4041ea791b110fe97d42df7796db9e1
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v052, etapas conferidas lidas em lote (E900.74, PR 1745)

## Achados
- A1 (bloqueante) tests/mutantes/v0432-integracao-2.json:9 · a mutação do CI sai 2 nesta spec: editada, ela roda inteira, e 12 dos 15 mutantes declaram 7 módulos inteiros, cujo controle não fica verde na cópia. Troque pelos testes estreitos da tabela do parecer, sem mudar nem apagar mutante.
- A2 (bloqueante) tests/test_entrega_git_falha.py:236 · por leitura, nenhum teste confere o passo do git nomeado na falha do `delta`; o mutante que troca `diff --numstat` por `diff -U0` (spec, linha 22) sobreviveria e o job seguiria vermelho. Confira o nome do passo nos dois casos.
- A3 (recomendado) tests/mutantes/v052-arquivar-em-lote-2.json:81 · o equivalente é falso: com ciclo por `git replace`, o laço sem a subtração não acaba (reproduzido). Troque por um teste com ciclo que falhe por asserção em prazo curto; se ele só travar, a mutação sai 2 de novo.
- A4 (recomendado) bin/forge-check:9948 · o lote que falha volta à leitura uma a uma sem aviso: a resposta é a certa, mas uma branch quebrada citada num brief desfaz o ganho de tempo sem ninguém saber. Um aviso no stderr com o passo que falhou basta.

## Sondas

## Parecer
**Reprovado** só pelas specs e por um teste. Não achei defeito no código de `bin/forge-check`. Afrouxamento real: **não**.

### A leitura em lote e a volta ao caminho antigo
- `alcance_em_lote` é clara: um `for-each-ref`, um `rev-list --parents` e uma caminhada por branch. A branch local vence a da `origin` pelo nome completo da ref, todos os pais entram, e o sha que só aparece como pai não conta.
- A ordem do histórico se mantém: cada entrega guarda quantos selos havia acima dela, e o conjunto lido no lote (o da última entrega) contém o das anteriores.
- A volta não esconde resposta errada: código de erro em qualquer dos dois comandos descarta o lote inteiro, mesmo com saída bem formada, e a branch cujo head não foi listado é lida pelo código de antes. O tempo esgotado sobe. O que ela não faz é avisar que o lote falhou (A4).
- Única diferença de resposta: `Branch:` com expressão do git no lugar do nome deixa de ser resolvida, e a etapa fica aberta. É mais estrito, e o PR declara.

### As duas specs antigas
- As trocas reancoradas provam o mesmo que antes: a linha que não é entrega conferida não entrega a etapa, e o commit fora da branch do brief não a entrega. O que falha é a execução da `v0432-integracao-2.json` (A1).
- `v047-proximo-por-etapa.json` está verde no CI. O teste novo do mutante do head ausente é o certo: com o lote, só a volta uma a uma alcança aquela linha.
- A isenta podia sair: o trecho que ela isentava não existe na base (`git grep` em d744a265 sem resultado), então ela não cobria nada.

### A causa da mutação vermelha
O log não foi lido. A causa sai do código da ferramenta, da spec e de um registro anterior.
- Não é âncora nem forma: `--conferir` dá tudo no lugar, e a spec tem 15 mutantes (o limite é 16).
- O CI roda todos os mutantes de uma spec editada, não só os dois mudados. O job da mutação é de 14/12, e a edição anterior desta spec, de 07/12: não achei rodada dela no CI antes desta.
- `docs/qa/v049-proximo-entregue-palavra.md:38` já registrou `controle vermelho` neste mesmo grupo de 7 módulos, também com prazo de 900 s, por 6 testes de `tests.test_forge` que dependem do ambiente e caem na cópia da ferramenta. Com o controle vermelho, os 12 mutantes ficam sem prova.
- O tempo combina: a rodada acabou em 16 min e, no head seguinte (só um parecer a mais), em 12. Com o controle verde ela não caberia nos 20 min do job, porque os 7 módulos somam 554 s em `tests/pesos-d4.json`. Por isso consertar os 6 testes não bastaria.

### Correção mínima (A1 e A2)
Só o campo `testes` muda. Os dois mutantes do placar ficam como estão.

| Mutante | Teste |
|---|---|
| o da linha 6 da spec | `tests.test_entrega_git_falha.DeltaGitFalha.test_git_saudavel_nao_muda_o_delta` |
| o da linha 22 (com A2) e o do `parecer delta` com falha do git | `tests.test_entrega_git_falha.DeltaGitFalha.test_cada_passo_do_git_que_falha_da_rc_2` |
| o da base fora da lista | `tests.test_entrega_git_falha.DeltaGitFalha.test_ref_ruim_e_base_fora_da_lista_dao_rc_2` |
| o do escopo | `tests.test_volta_por_delta.DeltaAposMergeBase.test_so_o_arquivo_proprio_com_a_linha_de_escopo` |
| os cinco do `proximo` (selo, `Cobre:`, entrega conferida, branch, estado) | `tests.test_proximo.Proximo.test_entrega_conferida_do_brief_selado_entrega_a_etapa_do_cobre` |
| o da etapa de parecer em paralelo | `tests.test_etapa_do_brief.GerarComCobre.test_brief_de_parecer_roda_em_paralelo_na_branch_e_o_de_codigo_nao` |
| os dois do `forge-upgrade` | `tests.test_forge.UpgradeBranchMesclada.test_mesclada_sem_opcao_recusa_e_sugere_o_comando` |

Os testes da tabela passam sem mutante. Que cada um mata o seu, conferi só por leitura; a prova é a mutação do CI na volta.

### Guardas do diff, à mão
- Cada condição nova tem mutante e teste do ramo de falha: os dois códigos de erro, local antes da `origin`, head fora do grafo, branch sem ref, sha só como pai, a caminhada e a lista vazia de branches. As duas specs novas estão verdes no CI.
- O mutante declarado equivalente não é (A3). Num repositório de brinquedo com ciclo por `git replace`, o código do head acaba com os 3 commits, e o laço sem a subtração seguia rodando depois de 1.000 voltas. A subtração é guarda de término, não só economia; o código do head está certo.

### Provas
- CI do commit revisado: suíte em 10 partes, instalação e verificações longas verdes; vermelha só a mutação de A1, e por ela a `bateria`. Sem linha de CI verde, porque o CI não está verde.
- Local: 15 testes do lote e do `proximo` passam, e mais 7 que incluem os da tabela.
- `forge-mutante`: três tentativas, todas recusadas pela carga da máquina; nenhum mutante rodou aqui.
