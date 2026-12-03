---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-g2-c2-catraca
commit: cf9d92f79fc2a8c9deba7036a253126b151f00fb
parecer: aprovado
afrouxa: não
revisor: forge:security-engineer
data: 2026-12-03
---
# Review de segurança: v049 (E1.37, PR 1160, corte C2 do G2)

Gatilhos: workflow de CI em `PROTEGIDOS` (`.github/workflows/catraca.yml`), controle de junção (check exigido `catraca`).

- ci: cf9d92f79fc2a8c9deba7036a253126b151f00fb verde

Escopo lido: `git diff 88c4886e..cf9d92f7` (3 arquivos: `.github/workflows/catraca.yml:8`, `tests/test_ci_workflow.py:192-205`, `changelog.d/v049-g2-c2-catraca.md`). CI do head: run 47204235518 (`ci.yml`) e run 47204235153 (`catraca.yml`), os dois `success` com `head_sha` igual ao commit revisado; pendentes só "bateria (espera parecer)" e "catraca (espera rótulo)", que esperam este parecer e o rótulo.

## Pergunta do plano (quem pode fazer contar um status aprovado, e por qual caminho)
O gatilho novo não abre caminho. `ready_for_review` é só mais uma ação do evento `pull_request` (nunca o de contexto da base), com as mesmas permissões: a conferência só lê (`catraca.yml:34-38`) e o agregador não tem token (`catraca.yml:116`). Nenhum job grava status, check nem comentário. O script segue o da base (`catraca.yml:52-58`, `:70`), não o da branch. Em PR de fork o token segue só de leitura e sem segredos.
Quem pode tirar o PR do rascunho já pode editar o PR (ação `edited`, já na lista), que dispara a mesma rodada com as mesmas entradas: a rodada nova não traz capacidade nova, só repete a conferência no mesmo head. O resultado depende do head, do título, do corpo, do rótulo e dos status publicados, não do estado de rascunho (`tests/catraca.py` não lê `draft` nem a ação do evento).
As guardas contra o verde velho continuam valendo para a rodada nova: a série por PR sem cancelamento (`catraca.yml:22-24`), a rodada mais nova do mesmo head decide, filtrada por `.event == "pull_request"`, ramo e repositório (`catraca.yml:83`), e a espera do rótulo fica vermelha se já houver `catraca` verde no head (`catraca.yml:63-64`). A dispensa `afrouxa: não` lida pela catraca (`parecer_publicado_nao_afrouxa`, `tests/catraca.py:1433`) continua exigindo o status `parecer-seguranca` íntegro da conta aceita (M1.4, M4.1, M5.1); a rodada no `ready_for_review` só a relê.
O `ci.yml` não ganhou o evento (`ci.yml:26`) nem o `obsoletas.yml` (`obsoletas.yml:10`): a bateria pesada não roda e o cancelamento por obsolescência não alcança a catraca.

## Afrouxa
`afrouxa: não`. O corte só acrescenta uma rodada do portão (aperta): nenhuma regra, teste, permissão ou condição sai. O rótulo segue pedido pela catraca porque o arquivo está em `PROTEGIDOS` e não em `DIA_A_DIA` (`tests/catraca.py:48`, `:1352`); a junção é decisão do dono.

## Teste
`test_p5_catraca_roda_no_ready_for_review` e `test_p5_ci_nao_roda_no_ready_for_review` rodados aqui (2 testes, OK). Mutação em memória do `tipos`: sem `ready_for_review` no `catraca.yml` o primeiro reprova; o `ci.yml` lido dá `['opened', 'synchronize', 'reopened']`, então o segundo não é vazio. Forma da lista mudada para várias linhas faz o `index` levantar: falha fechada.

## Riscos aceitos e ferramentas
Sem risco aceito. Ferramentas de workflow e de segredos da skill não estão no PATH desta máquina (lacuna registrada; a leitura foi manual sobre o diff e o arquivo inteiro). Suíte inteira não rodada aqui (ordem do dono): vale o CI do head acima.
