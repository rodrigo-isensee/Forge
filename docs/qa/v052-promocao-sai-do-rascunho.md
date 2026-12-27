---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-promocao-sai-do-rascunho
commit: 04c9b2531d8c46974f0981aec908be8860b4ff2a
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-27
---
# QA: v052, promoção sai do rascunho (PR 1807, já só com o hook, E900.516)

Aprovado. O hook é o mesmo de `0bafab7ab488`, o script é o da develop, e o único comando que muda de resposta é o `gh pr ready promocao/<versão>` que a conferência aprova.

- ci: 04c9b2531d8c46974f0981aec908be8860b4ff2a verde
  (`gh pr checks 1807` com o head nesse commit: as 10 partes da suíte, o teto de pulados, as 4 specs de mutação, a instalação e a `catraca` passaram; só `bateria` e `bateria (pareceres)` falhavam, à espera dos pareceres.)

## O que mudou contra `0bafab7ab488`

| Item | Conferência | Resultado |
|---|---|---|
| `hooks/` (`parecer.py`, `_comum.py`, `hooks.json`), `docs/hooks.md`, os testes do hook | `git diff 0bafab7ab488 04c9b253` | iguais |
| `scripts/promover-homolog.py` | blob do head contra o da develop `0b8d1cae409e` | igual; saiu do diff do PR |
| Fragmento do changelog e specs de mutantes | mesmo diff | saiu o que é do script; dois mutantes do hook mudaram de arquivo |
| Merge da develop (`04c9b253`) | `git merge-tree --write-tree` dos dois pais contra a árvore do commit | iguais, sem edição à mão |

O achado baixo do parecer anterior (cópia com acento no caminho, recusada a mais) está fechado pelo script da develop: `test_alternate_com_acento_e_aspas_no_caminho_nao_recusa` passa, e pelo hook o mesmo caso sai com rc 0.

## O agente ganha algo além disso?

**Não.** Há um afrouxamento, o já declarado: tirar do rascunho o PR `promocao/<versão>` para a homolog que a conferência aprova.

Repositório de brinquedo, remoto local, `gh` falso; o hook de `0b8d1cae409e` e o do head recebem o mesmo comando no mesmo estado.

| Comando (PR de promoção aprovado) | rc na develop / no head |
|---|---|
| `gh pr ready promocao/0.2.0`, sozinho ou depois de `cd` | 2 / **0** |
| `gh pr merge` da promoção, simples, com `--auto` ou `--admin` | 2 / 2 |
| `gh pr merge` da `homolog` (base main), de outra branch sem parecer, por número, por URL ou por `gh api` | 2 / 2 |
| `gh pr ready` de outra branch sem parecer, de `release/`, por número ou por URL | 2 / 2 |
| o `ready` da promoção com outra opção, aspas, lançador, `bash -c` ou junto de outro comando | 2 / 2 |
| `gh pr ready` de `main`, `develop` e `homolog` ou sem alvo, `--undo`, `gh pr merge develop`, `gh pr edit` | 0 / 0 |

O envio para a main e para as outras branches não entrou nessa sonda: o diff de `hooks/` só toca o prazo e o `gh pr ready` (`hooks/parecer.py`, `hooks/_comum.py`, `timeout` do `parecer.py` em `hooks.json`).

## Recusas do `ready` da promoção (rc 2 no head)

Toda mensagem começa por `R-FLUXO:`.

| Situação | Mensagem |
|---|---|
| comando fora da forma aceita | `rode sozinho (só cd antes): gh pr ready promocao/0.2.0` |
| `origin` de outro repositório | `promoção: o origin desta cópia não é o repositório do Forge` |
| remoto ilegível | `promoção: não li o remoto: <erro do git>` |
| branch fora do remoto | `promoção: falta no remoto: refs/heads/promocao/0.2.0` |
| homolog ou main local diferente | `promoção: origin/<homolog\|main> local difere do remoto; rode git fetch origin` |
| branch local diferente | `promoção: o commit local de promocao/0.2.0 difere do remoto` |
| commit fora da develop | `promoção: o commit de promocao/0.2.0 não está na develop (ou falta git fetch origin)` |
| nome de outra versão, ou versão já na homolog | `promoção: promocao/<v> não é a marca da versão <v> ainda fora da homolog` |
| `gh` falha, ou resposta que não é JSON | `promoção: não li o PR: <saída do gh>` / `promoção: não li o PR; tente de novo` |
| PR com base main ou develop, outro head, fechado, mesclado ou de fork | `PR de promocao/0.2.0: tem de estar aberto, deste repositório, com base homolog e head <sha12>` |
| sem parecer, parecer reprovado ou desatualizado | `promoção: marca não promovível; o que falta: <problemas da conferência>` |
| estado local da cópia que a conferência não aceita (5 casos) | a mesma, com o motivo e o que fazer |

## Critério → teste → resultado

| Critério | Teste (`tests/test_hook_promocao_sai_do_rascunho.py`) | Fronteira protegida | Resultado |
|---|---|---|---|
| Promoção aprovada sai do rascunho | `Aprovada` | com e sem a branch local; variável do git herdada | passou |
| O merge dela segue pedindo parecer | `JuncaoRecusada` | com e sem a branch local | passou |
| Fora das condições, recusa e diz o que falta | `Recusadas` | origin, remoto, versão, PR, parecer, estado local | passou |
| Só a forma exata | `Forma` | opção, variável, comando junto | passou |
| Prazo longo só para essa linha, vencido recusa | `Prazo` | 40 s, máquina carregada, `timeout` do hook | passou |
| O script que o hook chama | `tests/test_promover_homolog.py` | o da develop | passou |

Rodados aqui: 31 testes do hook e 90 do script, todos passando. A suíte é a do CI.

## Vermelho antes do verde

`bin/forge-testes --vermelho 0b8d1cae409ec16841be28c06cdb54acc0e1edfe --modulos test_hook_promocao_sai_do_rascunho`

```
vermelho: base=0b8d1cae409e head=04c9b2531d8c módulos=test_hook_promocao_sai_do_rascunho (restrito por --modulos)
revertidos à base: changelog.d/v052-promocao-sai-do-rascunho.md, docs/hooks.md, docs/qa/v052-promocao-sai-do-rascunho.md, docs/reviews/v052-promocao-sai-do-rascunho.md, docs/security/v052-promocao-sai-do-rascunho.md, hooks/_comum.py, hooks/hooks.json, hooks/parecer.py
contagem: não prova (passa na base)=7; prova (API ausente)=2; prova (asserção)=21; prova (exceção)=1
```

Nenhum teste cai no head. Os 7 que passam na base guardam o que não muda (merge, projeto, nome parecido, forma recusada).

## Mutantes

`bin/forge-mutante --cobertura --base 0b8d1cae409ec16841be28c06cdb54acc0e1edfe`: toda linha de guarda mudada sai `coberta`. A rodada é a do CI deste commit (`mutação (specs do diff)` passou nas 4 specs); não rodei mutantes aqui, pela carga da máquina.

## Não verificado

- Sem GitHub real: nenhum PR real saiu do rascunho.
- A duração da conferência no clone real não foi medida de novo.
