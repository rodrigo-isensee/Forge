---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-fechar-destino-cartao
commit: 2938e116ed272f022547e76bd611fe3cbed556b2
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: v048 (PR #1080, E14.896), 1ª rodada

Diff lido: `e83f6403...2938e116` (commits `c62f902c` e `2938e116`): `bin/forge-fechar` (+14/-11), o fragmento do changelog, a spec de mutantes nova, o ajuste do C3 em `tests/mutantes/v046-fechar-lote.json` e 8 testes novos em `tests/test_fechar_move_cartao.py`.

Gatilhos: controle do Forge que lê argumento de linha de comando e escreve no KANBAN.md por ferramenta depois do merge.

## O que aperta, o que é neutro e o que afrouxa
- **Aperta / fecha a entrada nova:** o `--cartao-para` passa por lista fechada (`Pronto` ou `Aguardando sua validação`) antes do passo 1 (`bin/forge-fechar:243`); qualquer outro valor, vazio ou ausente para com código 1 sem chamar nada (`test_cartao_para_fora_da_lista_para_antes_do_passo_1`, `test_cartao_para_sem_valor_para_antes_do_passo_1`). A variável nasce com `Pronto` (`bin/forge-fechar:135`) e não herda o ambiente.
- **Neutro:** o destino chega ao `forge-check movimento` como argumento entre aspas (`bin/forge-fechar:1083`), sem `eval`; o `para_q` (`bin/forge-fechar:244`) só escapa espaços, o que basta porque o valor vem da lista fechada (sem `$`, aspas nem controle). O texto impresso no aviso e no `--dry-run` é só texto, não é executado.
- **Afrouxa: nada.** O cartão já em `Pronto` continua sem gravar (`bin/forge-fechar:1082`), e o novo destino não devolve cartão de `Pronto`; o movimento segue só depois do merge provado, e a falha continua virando pendência (código 3).

## Detalhe
Teste: `python3 -m unittest tests.test_fechar_move_cartao` no head rodou 28 testes, OK. `bin/forge-mutante tests/mutantes/v048-fechar-destino-cartao.json` em `2938e116ed27`: M1 a M5 mortos (linhas 150, 243, 1082, 1083). A suíte inteira vale pelo CI do head (linha abaixo).

## Parecer
- ci: 2938e116ed272f022547e76bd611fe3cbed556b2 verde (`gh pr checks 1080`: suíte partes 1 a 5, bateria (verificações longas), instalação, catraca, teto de pulados e árvore provada em pass; `bateria (espera parecer)` pendente só pela falta dos pareceres)

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, o teste do módulo tocado, `forge-mutante` da spec nova e check-runs pelo `gh`. Varredura de segredos não se aplica: o diff não traz credencial nem configuração.
