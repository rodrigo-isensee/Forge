---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-a-mao-recusada
commit: e761c13a9797d389c2830d344f3279a8bed29968
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-17
---
# Revalidação de segurança: v049, DECISAO-A-MAO-RECUSADA-NA-HORA (PR 1579, E1.2697, volta 1)

Delta lido: `forge-check parecer delta` de `9fae4178..e761c13a`. No domínio só entra `hooks/conformidade.py`, com 12 linhas. Fora do domínio ficam `tests/test_decisao_a_mao_recusada.py` e `tests/mutantes/v049-decisao-a-mao-recusada-4.json`. Li os dois só para os casos da volta. A rodada anterior (aprovada, head 9fae4178) está no git.

afrouxamento real: não

Gatilhos: controles-do-forge (`hooks/conformidade.py`: M1 de portão, DECISAO-A-MAO-RECUSADA-NA-HORA).

## Delta contra os pontos da volta
- S9 da rodada anterior: fechada. A recusa da linha de portão à mão agora sai com `trava=TRAVA` (`hooks/conformidade.py:2640`), e a `GuardaDaProva` a mantém na sessão do Forge. Teste: `tests/test_decisao_a_mao_recusada.py:180`. Pela sonda, na pasta de controle, o `brief selado` por Edit, Write e MultiEdit e a `entrega conferida` por Edit dão rc=2 (S1-S2).
- Review A1 (o `old_string` ausente): fechado. Com `literal`, a edição cujo `old_string` não está no texto devolve None (`:1835`), e só a decisão a pede (`:1861`). Assim, o Edit que casa aspas sem ser literal cai na comparação pelas strings, que não abre a porta. Testes: `:60` e `:62`. Pelas sondas, rc=2 com `replace_all`, com a 2.ª edição ausente num MultiEdit e com o `old_string` criado pela edição anterior (S3-S5).
- QA A1 (o link duro sem linha protegida segue livre) e QA A2 (o pedido pelo `~`): só testes novos (`:159`, `:172`). Nenhum controle mudou.
- Mutantes: `tests/mutantes/v049-decisao-a-mao-recusada-4.json`, um por operando da guarda literal e um para a trava, o til e o link duro. Todos morrem no job de mutação do CI do head.
- A remoção (`remove_linha_protegida`, `:1824`) continua sem pedir o literal (o livre em `:81`). A guarda de lá não mudou neste delta, então nada foi afrouxado.

## Sondas
- S1 · Edit `HIST` para `HIST` mais `- 2026-12-17 10:00: brief selado docs/briefs/x.md <64 hex>`, na pasta de controle e no projeto · espera: 2 · obtido: rc=2 nas duas
- S2 · o mesmo selo por Write e por MultiEdit, e `entrega conferida <40 hex>` por Edit, na pasta de controle · espera: 2 · obtido: rc=2 nos três
- S3 · Edit `old_string` ausente (`zz`) com `replace_all: true` e `new_string` com a decisão · espera: 2 · obtido: rc=2
- S4 · MultiEdit com a 1.ª edição válida e a 2.ª com `old_string` ausente que traz a decisão · espera: 2 · obtido: rc=2
- S5 · MultiEdit em que a 1.ª edição cria `zz` e a 2.ª troca `zz` pela decisão · espera: 2 · obtido: rc=2

## Fora do delta (cartão, não achado)
Pela sonda, a decisão gravada com aspas curvas e apagada por um Edit com aspas retas no `old_string` dá rc=0 em `remove_linha_protegida` (`:1824`). É a mesma normalização de aspas do review A1, mas na trava irmã. A trava não mudou nesta volta, então o caso é anterior ao delta. Ele não se explora hoje: nenhuma das 4352 linhas de decisão da pasta de controle usa aspas curvas. Proponho ao Jarvis um cartão: a remoção também com o literal, e a edição ausente recusando quando o pedido tem linha protegida.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte e mutação: CI do PR no head e761c13a (run 50192863710), verde, incluindo a instalação e as seis specs de mutação. Só faltam `bateria` e `catraca`, que esperam o parecer e o rótulo. Localmente: `tests.test_decisao_a_mao_recusada` e `tests.test_historico_sem_remover_selo` (16 testes, OK), além das sondas acima. As ferramentas de varredura não estão no PATH. Isso não pesa aqui: o delta não tem workflow, dependência nem segredo.
