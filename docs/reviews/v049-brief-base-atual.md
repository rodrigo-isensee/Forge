---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-brief-base-atual
commit: fc43e68e74c4c7f3f1e6b1e3ecc256ee897a5217
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-19
---
# Review: v049-brief-base-atual (E1.2981, PR 1602)

Cartão BRIEF-BASE-ATUAL-CONFERIDO (lote L5). Diff contra a base 02bf98c0: 19 linhas em `bin/forge-check`, 35 em `tests/test_forge.py`, duas specs em `tests/mutantes/` e o fragmento em `changelog.d/`. Um comportamento, dentro do teto H1.

## Achados
- A1 (recomendado) bin/forge-check:11604 · com a base apagada no remoto, a recusa manda `git fetch origin <base>`, que falha (ref remota ausente) e deixa o `origin/<base>` local; a recusa se repete. Sugestão: nesse caso, sugerir `git fetch --prune origin` ou dizer que a base sumiu.
- A2 (recomendado) bin/forge-check:12180 · a conferência roda dentro do laço por destino (e de novo após o arquivamento): N destinos fazem N `ls-remote` para a mesma base. Sugestão: conferir uma vez antes do laço em `brief gerar`; o critério de reversão (10 s) cobre o risco.

## Sondas

## Parecer
Aprovado.

1. **Faz o que o cartão pede.** Com `--branch`, `base_local_atrasada` compara o `origin/<base>` local com o remoto pelo `remoto_da_branch` já existente (sem mecanismo duplicado; casa o nome exato da ref) e o `montar_brief` devolve rc 1 com a mensagem, sem imprimir o `Base-sha:`; o chamador em `brief gerar` já trata `(None, 1, mensagens)`.
2. **Sem rede não trava.** O `ls-remote` com falha ou `TimeoutExpired` vira `conferido=False`: só o aviso no stderr e o Base-sha do último fetch (teste `test_sem_rede_avisa_e_grava_o_do_ultimo_fetch`, origin apontado para caminho inexistente, rc 0).
3. **Repositório de código fora não trava.** Sem `origin`, o `prefixo_da_base` devolve `refs/heads/` e a função sai com None antes do `ls-remote` (teste `test_base_por_refs_heads_nao_compara_com_o_remoto`); com `origin`, confere o remoto dele, que é o certo. Sem a ref local, segue o PREENCHER de antes (teste existente `test_sem_origin_vira_preencher`, guardado pela spec).
4. **Branch já existente também precisa da conferência:** depois de a branch mesclar a base, o merge-base com um `origin/<base>` velho é o velho, então a recusa não é falso positivo para briefs de review ou QA.
5. **Guardas e mutantes:** cada linha de guarda mudada (a chamada no `montar_brief`, o `return` da recusa, o `da_base`/`local`, o `conferido`, o `remoto != local`) tem mutante declarado em `tests/mutantes/v049-brief-base-atual.json`, e a mensagem do remoto ausente em `tests/mutantes/v049-brief-base-atual-2.json`; o ramo de falha de cada guarda tem teste de comportamento por subprocesso (`rodar_fc`), não leitura da fonte. Os dois jobs de mutação das specs passaram no CI do head.
6. **Afrouxamento real: não.** A mudança só acrescenta uma recusa ao `brief gerar` e um aviso; nenhum caminho que recusava passa a aceitar. `bin/forge-check` é controle protegido (classe C), daí a marca R-CONFORMIDADE no título, sem rótulo `afrouxa-regra`.
7. **Commit e PR:** um commit em Conventional Commits em português com o ID do cartão; PR com critério de reversão e medida (diretriz R-DECISAO); fragmento de changelog presente, versão intocada. Item do Entregar (E1.2974) coberto pelo commit fc43e68e.

Testes à mão: `python3 -m unittest tests.test_forge.BaseShaDoBrief` rc 0 (10 testes) na cópia de revisão no fc43e68e. A suíte inteira e as specs de mutação: CI do PR.

- ci: fc43e68e74c4c7f3f1e6b1e3ecc256ee897a5217 verde
