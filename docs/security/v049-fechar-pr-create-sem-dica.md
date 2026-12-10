---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-pr-create-sem-dica
commit: dcf9530b760e48b85bc96aa30ec985c33c762999
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-09
---
# Review de segurança: v049 GH-DICA-EVENT-LISTEN, parte do forge-fechar (PR 1354, E1.1128)

- ci: b278dce4c884eb744b71f8af7910ca553d55df35 verde
- detalhe: `gh pr checks 1354` no head b278dce4 (a árvore de código é a do dcf9530b; o b278dce4 só traz o parecer de review): suíte 10/10, bateria, instalação, catraca e teto de pulados verdes; só `bateria (espera parecer)` pendente, que espera este parecer.

Escopo: diff `7f062093..dcf9530b`: função nova `criar_pr` em `bin/forge-fechar:374`, os quatro `gh pr create` (P5 `:1878`, V3 `:2062`, V5 `:2094`, passo 3 `:2439`) passam por ela; `bin/forge-testes` ganha o módulo no mapa; teste e mutantes novos; fragmento de changelog.

## Gatilhos
Gatilhos: script de fechamento e promoção (abre os PRs para a develop, a homolog e a main).

## Veredito
Afrouxa: não. Nenhuma guarda, regra com ID, invariante ou checagem foi removida; só o destino do stderr do `gh pr create` com rc 0 mudou.

- URL não se perde: em `bin/forge-fechar:376`, o `3>&1` aponta o fd 3 para o stdout da função (a captura de quem chama), o `1>&3` manda o stdout do gh para lá e o `3>&-` fecha o fd 3 no gh. Sonda local com um gh falso (aviso no stderr, URL no stdout, conferência de `/proc/self/fd/3`): rc 0 dá `url=[https://.../pull/7]` e nada na tela; rc 1 imprime o stderr inteiro e a URL segue capturada antes do `die` (igual ao antes). O fd 3 não chega aberto ao gh.
- Aviso escondido em rc 0: o que o gh imprime no stderr com sucesso é informativo (a dica do `gh event listen`, que se reproduz aqui em `gh pr view`; mensagens de progresso). Base e head vão explícitos nos quatro creates, e o efeito é conferido depois pelo próprio script: a URL é validada por regex de linha única (`:1880`, `:2442`), o P6 exige MERGED, head igual ao sha da marca e base homolog (`:1899`), e o passo 3 reusa o PR só com head igual ao conferido (`:2436`). O rótulo `afrouxa-regra` não passa pelo create (o dono o aplica; `rotulo_da_promocao` à parte). Recusa do gh (PR já existe, base errada, permissão) vem com rc diferente de 0 e sai inteira.
- `set -e` dentro da função: a atribuição está do lado esquerdo de `||`, então o rc do gh é guardado e devolvido; o `|| die` de cada chamada continua valendo (a guarda que troca a leitura do rc por um true está em `tests/mutantes/v049-fechar-pr-create-sem-dica.json`, coberta por `test_erro_do_gh_sai_inteiro_e_para`).

Teste rodado nesta cópia, sozinho (`FORGE_SUITE_PROCS=1`): `tests/test_fechar_pr_create_sem_dica.py`, 6 testes, OK. A suíte inteira vale pelo CI acima.

## Achados

## Sondas

## Detalhe dos achados
Sem achado. Fica a observação, sem caminho de ataque: o stderr de rc 0 não vai mais ao log do `registrar`, então um aviso futuro do gh nessa chamada não deixa rastro; as conferências pós-create acima cobrem o que importa ao fluxo (head, base, estado).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão estática e sonda local com executável falso na área temporária; sem rede além do `gh` de leitura do PR. Nenhuma ferramenta de varredura necessária para um diff de descritores em shell.
