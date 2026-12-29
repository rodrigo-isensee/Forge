---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-brief-prova-possivel
commit: 2bb3c00365b42b927343b3d7c636a3ac6e58f857
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, o brief só pede a prova que dá para cumprir (E900.808, PR 1962)

## Achados
- A1 (recomendado) bin/forge-check:6317 · no Forge, a prova da volta passou a depender do CI verde do PR, e o brief da volta só diz "no head enviado"; o de código diz isso na prova `(pr)`. Quem a roda logo após o envio recebe `pendente`. Dizer na linha que ela espera o CI.

## Sondas

## Parecer
**Aprovado.** O diff muda só o texto que o `brief gerar` escreve e a escolha de qual texto sai. O brief gerado deixou de se contradizer nos três pontos do pedido. O achado é de clareza e não bloqueia: a recusa da ferramenta já diz o que falta.

afrouxamento real: não. Nenhuma função que confere, aceita ou recusa mudou: as mudanças estão em `gerar_volta`, `montar_brief`, `linha_do_ci_do_parecer`, em constantes de texto e numa função nova que só monta texto. As duas mudanças de prova pedida, abaixo, não tiram controle que barrasse a integração.

- ci: 2bb3c00365b42b927343b3d7c636a3ac6e58f857 verde

Lido no `gh pr checks 1962`: as 10 partes da suíte, a instalação, as verificações longas e a mutação da spec do diff verdes; pendentes só os status que esperam o parecer e o rótulo.

### As duas mudanças de prova pedida
1. **Logs do autor, no Forge.** O brief deixa de pedir os logs de mutação e de pronto. A conferência que grava a entrega (`entrega --pedido`) já não os lia: ela exige o CI do PR verde no head, com a suíte e a mutação. Resta uma diferença, que o PR declara: o log pedia a spec inteira, e o CI roda a spec dirigida ao diff.
2. **Prova do parecer, de `(push)` para `(sha)`.** As funções são as mesmas, mas a resposta para o brief novo é outra: `(push)` reprovava o commit ainda não enviado, e `(sha)` sem sha40 fica com o relatório. É o pedido, porque o revisor para no commit. Sem `--so-leitura`, `recusa_da_gravacao` segue exigindo o head na ponta do `origin`.

### Os critérios do pedido
| Critério | Resultado |
|---|---|
| Nenhuma conferência muda de resultado | Confere, por leitura do diff inteiro de `bin/forge-check` |
| Prova do parecer e linha de envio não se contradizem | Confere no brief de review gerado: as duas mandam parar no commit, e o remoto só é prova se o envio foi do revisor |
| O dito sobre o log de mutação bate com o `bin/forge-mutante` | Confere: `--log` grava `forge-mutantes-<branch>.log` na pasta temporária, nome diferente do que o brief pede |
| Fora do Forge, os logs seguem pedidos | Confere no brief de código e no da volta: `--mutantes` e `--pronto` continuam, com a receita igual à dos `pronto.md` |
| "Diff só de teste ou de documento não precisa dos logs" | Confere: `provas_da_entrega` só os cobra com código no escopo |
| Status de espera citados | Confere: são os dois que `FORA_DA_ENTREGA` já não contava |

### O que foi executado
- `tests/test_brief_prova_possivel.py` (10 testes) e `tests/test_repo_codigo_brief.py` (8 testes) no head: verdes.
- A forma nova da entrega nesta branch, com `--so-leitura`: rc=0, porque o head já estava conferido. Não relê o CI nesse caso.
- Briefs gerados com o pedido de teste da suíte: código e volta, dentro e fora do Forge, e review.
- Briefs de fora do Forge, com e sem a linha da receita, por `conferir_pq` e `travas_dos_evals`: resposta igual. O `git rev-parse HEAD` da receita não dispara a trava do `commit:` do parecer.

### Testes alterados
As trocas em `tests/test_pq_entrega_do_head.py` e `tests/test_pre_envio_brief.py` acompanham o texto novo. O caso da pasta temporária passou a rodar fora do Forge, único lugar em que o brief ainda cita os logs, e continua a provar o mesmo. Nenhum caso saiu.

### Limites
- A mutação é a do CI; não a rodei aqui.
- A forma nova não foi vista fechar lendo o CI; `prova_do_ci` foi lida, não executada.
- O item foi feito por outra sessão do mesmo papel que assina este parecer; QA e segurança têm parecer próprio.
