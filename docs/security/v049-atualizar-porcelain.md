---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-atualizar-porcelain
commit: 72f319c287ffd548588e91eefe35f78e119c746d
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-06
---
# Review de segurança: v049 E1.738 (PR 1280, revalidação da volta 1)

Escopo: só o delta `ca81313d..72f319c2` lido por `forge-check parecer delta`. No domínio está só `bin/forge-atualizar:49-58` (`mudancas_nao_salvas`). Os testes novos, a spec de mutantes e o changelog ficam fora do domínio. A rodada anterior (aprovada em ca81313d) fica no git.

## Gatilhos
Gatilhos: guarda que analisa entrada (lista de mudanças não salvas antes de a atualização mexer na árvore do projeto).

## Estado dos achados anteriores
- A1 (recomendado, desta revisão): corrigido. `bin/forge-atualizar:54` passa `-unormal`, que vence o `status.showUntrackedFiles=no`. Sondas: com a config global em `no` e `novo.txt`, a saída é `['novo.txt']`; com a config local em `no`, a mesma; uma pasta nova dá `['dd/']`. Teste: `NaoSalvas.test_arquivo_novo_sai_mesmo_com_showuntrackedfiles_no_na_config`.
- A2 (recomendado, desta revisão): corrigido. Em `bin/forge-atualizar:55-57`, rc != 0 sai por `SystemExit` com o stderr e "Não mudei nada." (falha fechada). Sondas: o índice corrompido e o `GIT_DIR` inexistente, ambos com `base.txt` alterado, dão `SystemExit` e não lista vazia. A chamada fica em `main` (linha 311), antes de qualquer passo que mude algo. Teste: `NaoSalvas.test_git_status_que_falha_para_sem_mexer`.
- A1 do review (nome não UTF-8 depois do `-z`): corrigido. `bin/forge-atualizar:54,58` lê bytes e decodifica com `backslashreplace`. Sondas: `n\xff.txt` dá `['n\\xff.txt']`; o renomeado para `r\xe9\n-> z.txt` dá o nome novo escapado; uma origem não UTF-8 num R consome a entrada seguinte e dá `['dest.txt']`. O escape só muda a exibição. A lista nunca fica vazia quando há mudança, e a decodificação não afeta a coluna de status (ASCII) nem o separador NUL. Teste: `NaoSalvas.test_nome_que_nao_e_utf8_sai_na_lista_escapado`.

As sondas da rodada anterior, repetidas no head, deram todas o nome exato na lista: quebra de linha, seta, aspas, espaço inicial e renomeado para `R  ok` com a origem recriada. A árvore limpa dá `[]`. No domínio do delta não sobra caminho que esconda uma mudança da guarda. `bin/forge-upgrade:147` tem a mesma forma e está fora do delta; segue como cartão da rodada anterior.

Testes rodados no head: `FORGE_SUITE_PROCS=1 python3 -m unittest tests.test_atualizar_tropecos.NaoSalvas` (6 testes, OK) e as sondas, num script fora da árvore que carrega `bin/forge-atualizar`. A suíte inteira vale pelo CI do head 72f319c2: em `gh pr checks 1280` todos os checks estão em pass (suíte 10/10, instalação, bateria, catraca). A exceção é `bateria (espera parecer)`, pendente por desenho até este parecer.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: `forge-check parecer delta`, sondas locais em repositório temporário e o git local. A varredura de segredos não se aplica: o delta não tem configuração nem credencial.
