---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-patchid
commit: de9c7003a8d1c7b11907dec2e270d795046676db
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, E900.923 (PR 1981)

Aprovado, sem achados. O fechamento passa a exigir a revalidação dos pareceres quando a base muda só espaço ou recuo no contexto do patch, e a falha do comando que calcula o patch-id para o fechamento.

Gatilhos: nenhum da lista fixa; revisão pedida porque a comparação decide se os pareceres valem para o head novo (`bin/forge-fechar`).

- ci: de9c7003a8d1c7b11907dec2e270d795046676db verde

## Achados

## Sondas

## Respostas às perguntas
1. **Algum patch diferente passa por igual depois da mudança?** Nenhum que antes fosse recusado. A opção nova calcula o id sobre o texto do diff sem tirar os espaços; o que já diferia sem eles continua diferente. Número de linha segue fora da comparação, como antes e como o comentário diz (`bin/forge-fechar:1850-1856`).
2. **A falha do comando pode virar igualdade?** Não. O `pipefail` leva o código de erro do `git patch-id` à saída de `patch_de`, e as duas chamadas param o passo 2b antes de criar o commit de merge ou enviar algo (`bin/forge-fechar:1829-1830`). O git sem a opção cai nesse caso.
3. **O id vazio conta como patch igual?** O vazio por falha, não: para antes da comparação. Vazio de um lado só difere, e para. Vazio dos dois lados, sem falha, só acontece quando a branch não tem diferença líquida contra a base, antes e depois do merge; esse caso segue igual, como já era antes deste PR. Não há caminho de ataque: a árvore do merge é a da própria base, e nada não revisado entra.

## Há afrouxamento real de controle?
**afrouxamento real: não.** A comparação só ficou mais estrita. Nenhuma recusa saiu, nenhuma asserção de teste foi retirada e a exigência de git mais novo falha fechada.

## Provas
- `patch_de` do PR comparada com a versão anterior em repositório descartável, em 12 pares de ramo e base. Mudam de igual para diferente os cinco de espaço no contexto: recuo com espaços, recuo com tabulação, espaço no fim, espaço interno e CR no fim da linha. Os outros sete dão o mesmo resultado nas duas versões, e nenhum passou de diferente para igual.
- `git patch-id` simulado com saída 1, 129 e 137, e `git diff-tree` com objeto inexistente: `patch_de` sai com erro nos quatro casos.
- `tests.test_fechar_2b_head_rotulo`: 10 testes, `OK`, na cópia de revisão.
- Suíte e mutação da spec `tests/mutantes/v052-fechar-patchid.json`: verdes no CI do commit revisado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, a comparação acima e os testes do diff. Suíte e mutação só no CI.
