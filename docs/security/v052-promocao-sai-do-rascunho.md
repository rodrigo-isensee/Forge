---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-promocao-sai-do-rascunho
commit: 236018f7746e8be7140027854922fc24bd15afa4
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-26
---
# Review de segurança: v052, E900.495 (PR 1807, volta E900.474)

Aprovado, com um recomendado. O bloqueante A1 está fechado nas formas em que foi reproduzido, e a volta só acrescenta recusa.

Gatilhos: controles do Forge (`hooks/parecer.py`, `scripts/promover-homolog.py`).

- ci: 236018f7746e8be7140027854922fc24bd15afa4 verde

## Achados
- A1 (recomendado) scripts/promover-homolog.py:231 · o texto promete mais que a guarda: um arquivo de objeto adulterado à mão no clone ainda passa (reproduzido no brinquedo, rc 0). Correção: dizer no changelog e na docstring que a guarda cobre só as quatro formas, ou conferir também os objetos lidos.

## Achados anteriores
Delta lido: `ad6989405..236018f77`, por `forge-check parecer delta`, mais os testes, as specs e o changelog.

| Achado de `e591f7022` | Estado | Prova |
|---|---|---|
| A1, sonda S1 (`gh pr ready` pelo hook) | fechado | `Recusadas.test_estado_local_nao_salva_o_parecer_desatualizado`: `rc=2` com pai enxertado, história rasa, commit-graph da cópia e do alternate. |
| A1, sondas S2 (`--conferir-ref`) e S3 (`--dry-run`) | fechado | `RefsPeloNomeInteiro`, teste de mesmo nome: recusa nos dois modos, nas mesmas quatro formas; mutantes M75 a M79, M83 e M84. |

Os demais achados já estavam fechados ou sem objeto naquele parecer, e o delta não os reabre.

Sondas novas, com o parecer da release desatualizado:

| Estado local | Script, dois modos | Hook |
|---|---|---|
| nenhum (controle) | `rc=1` | `rc=2` |
| commit-graph em cadeia, adulterado | `rc=1`, pela guarda | `rc=2` |
| objeto da ponta da main adulterado | `rc=1` | `rc=2` |
| filtro de caminhos do commit-graph adulterado | `rc=1`, pelo parecer desatualizado; a guarda não o vê | `rc=2` |
| outro objeto adulterado | `rc=0` (A1) | `rc=0` (A1) |

## Detalhe dos achados
**A1.** Severidade baixa, esforço P, dono: o autor. Quem: um agente que já escreve no `.git` da cópia e regrava à mão o conteúdo de um objeto. Ganha só o fim do rascunho: nada entra na homolog por esse comando, e os checks do servidor não leem este clone. Não bloqueia porque isso é corrupção do armazenamento, e não um recurso do git, como são a substituição, o enxerto e a história rasa; o `forge-check` já confia nos objetos do clone em toda leitura, fora deste PR. O que está errado aqui é a promessa do changelog ("os objetos lidos").

## Há afrouxamento real de controle?
**afrouxamento real: sim, só o mandado.** Sobre a develop, o hook passa a aceitar do agente um único comando que recusava: `gh pr ready promocao/<versão>`, na forma exata e com a conferência aprovada. É a ordem do dono de 25/12, 22:14, e o título do PR declara. A junção da promoção segue pedindo parecer (`JuncaoRecusada`). Não achei outra coisa liberada: o prazo de 40 s vale só para essa linha e, vencido, recusa. O delta não aceita nada novo: o script deixa de herdar as variáveis `GIT_*` nas leituras (M80), e só o `fetch` as mantém, como antes (M81).

## Provas
- `RefsPeloNomeInteiro` e `tests.test_hook_promocao_sai_do_rascunho`: 43 testes, `OK`, na cópia de revisão.
- Falso positivo: o commit-graph íntegro passa (`test_commit_graph_integro_nao_recusa`). No clone principal, a conferência do grafo levou 0,4 s com carga 27 em 4 núcleos e saiu limpa; não há enxerto nem história rasa nele.
- Suíte, instalação e mutação das sete specs do diff: verdes no CI do commit revisado. `bateria` espera o parecer.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, sondas só em repositório de brinquedo, com remoto local e `gh` falso, e os testes do diff. O `gh` real não foi exercitado nesse comando.
