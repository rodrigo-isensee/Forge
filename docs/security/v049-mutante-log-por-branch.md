---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-log-por-branch
commit: 60d440c9c031cba3e71abc4c1f37d3fc7394f8c9
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-06
---
# Review de segurança: v049 (MUTANTE-LOG-SOBRESCRITO-ENTRE-AGENTES, PR 1277, volta 1, E1.722)

Gatilhos: controle do Forge (a prova de mutação que o `forge-check entrega --mutantes` aceita, `bin/forge-mutante --log`).

- delta lido: `forge-check parecer delta` de b7627aab..60d440c9; no domínio só `bin/forge-mutante` (o `com_log` e o preâmbulo do `main`), lido inteiro; fora dele o teste, as specs e o fragmento do changelog.
- ci: `gh pr checks 1277` no head 60d440c9 (run 47604195852, conclusão success): suíte 10/10, instalação, bateria e catraca verdes; só `bateria (espera parecer)` pendente, à espera dos pareceres.
- rodado aqui: `tests.test_forge_mutante_log_branch` (10 testes, OK) e as sondas S1 e S2 abaixo, fora da árvore, com a ferramenta da branch e o `motivo_da_prova` do `bin/forge-check` da branch.
- afrouxa: não (A1 fechado: a rodada parcial volta a ser recusada).

## Estado dos achados da rodada anterior (f0ce5636, head b7627aab)
- A1 (bloqueante): resolvido. `escolher` roda sob `redirect_stdout` do `Eco` para o preâmbulo (bin/forge-mutante:1495-1499) e o preâmbulo vai ao log logo depois de `head=` e `branch=` (:1529, :1045). S1 de novo: o log traz `só os ids: <o que morre>` na 3.ª linha e a entrega recusa (`rodada parcial`). Teste: `test_ids_com_log_deixa_a_rodada_parcial_no_log_e_a_entrega_recusa`.
- A2 (recomendado): resolvido no que pedia (visibilidade). `dirigir` sob o mesmo eco (:1517); `base= mb= rev=` e `fora do diff:` ficam no log (S2). Teste: `test_base_com_log_deixa_a_rodada_dirigida_no_log`. A aceitação da rodada dirigida pela entrega continua: ver o cartão abaixo.
- A3 (recomendado, não explorável): resolvido. `com_log` abre com `O_RDWR | O_CREAT | O_NOFOLLOW`, sem `O_TRUNC` (:1033), reconfere a 2.ª linha no fd (:1040) e só então trunca (:1044). Teste: `test_gravar_o_log_reconfere_a_branch_e_nao_trunca_o_log_de_outra_criado_depois_da_conferencia`.

## Sondas rodadas de novo (evidência, nenhuma prova bloqueante)
- S1 · spec de sonda com um mutante que morre (em `lib.py`) e um que sobrevive (em `lib2.py`); `forge-mutante <spec> --ids <o que morre> --log`, depois `motivo_da_prova(log, head, "mutantes", specs)` · espera: recusa · obtido: rc=0, log com `só os ids: <o que morre>`, motivo "rodada parcial (`só os ids:`): a prova é a spec inteira". A rodada inteira dá rc=1.
- S2 · a mesma spec, já num commit anterior; `forge-mutante <spec> --base <commit intermediário da branch> --log` com só `lib.py` mudado desde ele · espera: recusa · obtido: rc=0, log com `base=` e `fora do diff: <o sobrevivente> · lib2.py`, motivo None (aceito).

## O que sobra (resposta ao brief)
- **Rodada dirigida por uma base escolhida (S2), cartão fora do delta.** O `--base` é livre e o `forge-check entrega --mutantes` não confere o `base=` contra o Base-sha nem recusa `fora do diff:` (`motivo_da_mutacao`, bin/forge-check:4342-4352). Quem roda `--base` num commit da própria branch depois da spec deixa o sobrevivente fora e o log passa como a spec inteira. A lacuna é anterior a este PR (o `base=` sempre saiu na saída redirecionada à mão) e está em `bin/forge-check`, que o delta não toca: cartão, não achado. Correção mínima: em `motivo_da_mutacao`, recusar o log com `(?m)^fora do diff: ` como a `RODADA_PARCIAL` (ou exigir `base=` igual ao Base-sha). Esforço P. Dono: o dono do `forge-check entrega` (tech-lead). Severidade: média (o mesmo contorno do controle que o A1 tinha).
- **Log de outra branch:** não passa. O `head=` da 1.ª linha e o `rev=` da linha do `forge-mutante` amarram o log ao head entregue; o `branch=` só protege a gravação (recusa e log alheio intacto, testes da branch).
- **Rodada interrompida:** o log fica sem `rc=` na última linha e a entrega recusa.
- **Janela residual do A3:** dois processos de branches com o mesmo nome sanitizado que criam o log vazio no mesmo instante passam ambos pela reconferência (texto vazio, :1040) e gravam no mesmo inode; o efeito é o do A3 (log misturado, recusado pelo `head=`/`rev=`), sem forjar prova. Não explorável; um `flock` no fd fecharia a janela, sem necessidade agora.
- **Log escrito à mão:** limite conhecido da prova por log, fora do delta.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Varredura de segredo, SAST e de workflow fora do PATH (lacuna registrada; o delta não toca workflow nem dependência). Revisão estática de b7627aab..60d440c9 no domínio e releitura de `motivo_da_prova` e `motivo_da_mutacao` em `bin/forge-check`.
