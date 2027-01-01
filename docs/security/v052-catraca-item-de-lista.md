---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-catraca-item-de-lista
commit: 4fd897516a4d40f7adb5314d16f216c547ce25a4
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-31
---
# Review de segurança: v052, E900.1533 (PR 2061)

O veredito que vale é o da revalidação, no fim deste arquivo, sobre `4fd8975`: aprovado, sem achado aberto. O texto daqui até ela é o da rodada anterior, sobre `6ba82e7`.

Aprovado, com três recomendações de severidade baixa, a corrigir antes do merge (`R-SEGURANCA`). A regra nova só acrescenta violações: nada que a catraca recusava passa a ser aceito.

Gatilhos: controles do Forge (`tests/catraca.py`).

- ci: 6ba82e795ab4d28273884b46fcaffe11757be608 verde

## Achados da rodada anterior
- A1 (recomendado) tests/catraca.py:931 · A exceção do arquivo apagado alcança mais do que o PR e a descrição da função dizem. Restringir a exceção ou acertar o texto.
- A2 (recomendado) tests/catraca.py:980 · A comparação com os módulos novos é menos exata do que o PR descreve. Acertar a conta, com teste.
- A3 (recomendado) tests/catraca.py:947 · A lista de limites do PR está incompleta. Completar o texto ou cobrir o caso.

## Detalhe dos achados
Os três são limites de uma conferência que não existia antes, não perda de uma que existia. Quem os alcança é só o autor de um PR, com o diff à vista dos três pareceres; os limites já declarados no PR dão o mesmo resultado, então nenhum deles acrescenta capacidade. Por isso não bloqueiam. O caso exato e a correção de cada um foram entregues a quem coordena, fora deste arquivo.

- **A1:** severidade baixa, esforço P, dono: o autor do PR. O arquivo renomeado com pouca ou nenhuma mudança e o só mudado não soltam o item (`tests/test_catraca_item_de_lista.py`, `test_arquivo_citado_so_renomeado_ou_mudado_nao_solta_o_item`).
- **A2:** severidade baixa, esforço P, dono: o autor do PR. O caso de um módulo só está coberto por teste (`test_modulo_movido_vale_pelos_itens_do_novo`).
- **A3:** severidade baixa, esforço P, dono: o autor do PR.

## Respostas às perguntas
1. **Só aperta?** Sim. Em `tests/catraca.py`, a única linha trocada é a soma das regras, que ganha uma parcela (`tests/catraca.py:1592`); nenhuma regra anterior mudou. A violação nova não é das que a dispensa do dia a dia retira, nem das que um PR já mesclado cobre: essas valem só para "mudança em arquivo". Falha do git na leitura dos apagados recusa (`test_git_que_falha_ao_listar_os_apagados_recusa`).
2. **A exceção do arquivo apagado tira cobertura sem aviso?** Nos casos que o PR descreve, não. Há um caso além do descrito: A1.
3. **Os limites estão ditos no PR?** Quase todos. Faltam os de A1, A2 e A3. São alcançáveis só pelo autor do PR e não enfraquecem controle existente.
4. **O rótulo dado a um item vale para outro?** Não nos casos testados: a mensagem leva um resumo do item, e item diferente conta como violação nova (`test_o_rotulo_de_um_item_nao_vale_para_outro`).
5. **O texto do item altera a mensagem ou a decisão?** Não na sonda feita: o item com texto da própria catraca, quebra de linha e marca de direção de texto saiu escapado e seguiu como violação.

## Há afrouxamento real de controle?
**afrouxamento real: não.** Nenhuma recusa saiu, nenhuma asserção de teste foi retirada e nenhuma exceção vale para regra anterior. A exceção do arquivo apagado só existe dentro da regra nova.

Efeito a conhecer, que é aperto, visto na leitura do código: o item retirado com rótulo num PR volta a contar na promoção que o contém, e o PR mesclado não a cobre, pela mesma condição das outras violações que não são "mudança em arquivo".

## Provas
- Leitura do diff de `tests/catraca.py` e do teste novo, e do fluxo do rótulo que recebe a violação.
- `tests.test_catraca_item_de_lista`: 17 testes, `OK`, na cópia de revisão.
- Sondas em repositórios temporários, com a catraca do commit revisado: caso de controle, arquivo renomeado, módulos movidos e texto hostil no item.
- Custo: a leitura dos itens de todos os módulos de `tests/` levou 4,7 s no total, e 0,14 s no pior módulo.
- Suíte e mutação das três specs do diff: verdes no CI do commit revisado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, as sondas acima e o teste do diff. Suíte e mutação só no CI. As specs de mutação não foram lidas linha a linha.

## Revalidação por delta (4fd8975)
Aprovado, sem achado aberto. Delta lido: `6ba82e7..4fd8975`, um commit, em `tests/catraca.py`, no teste da regra e no fragmento de `changelog.d/`; as três specs de mutação, só em parte. Também foi lido o corpo do PR.

Gatilhos: controles do Forge (`tests/catraca.py`).

- ci: 4fd897516a4d40f7adb5314d16f216c547ce25a4 verde

**Estado dos achados:**
- **A1 fechado.** A exceção do arquivo apagado saiu inteira de `regra_itens_de_lista` (`tests/catraca.py:996`), e o corpo do PR diz que esse item também pede o rótulo. Teste: `test_arquivo_citado_apagado_ou_renomeado_no_pr_nao_solta_o_item`.
- **A2 fechado.** O item do módulo novo é descontado quando cobre um item que saiu (`tests/catraca.py:979` e `tests/catraca.py:1012`), então não serve a dois módulos. Teste: `test_item_do_modulo_novo_cobre_um_modulo_so`.
- **A3 fechado.** O corpo do PR declara, em texto geral, o item pulado ou retirado sem sair do texto da lista, com nova atribuição e método entre os exemplos.

**Ainda só aperta?** Sim. Frente à base do PR, a única linha trocada em `tests/catraca.py` segue sendo a soma das regras, com uma parcela a mais (`tests/catraca.py:1624`). Frente ao head anterior, a regra passou a ler também a variável local, a lista dentro do caso e o caso inteiro quando o nome se repete.

**O conserto trouxe defeito novo?** Nenhum encontrado. A leitura do git que saiu servia só à exceção retirada; com ela saiu o teste da falha dessa leitura.

**afrouxamento real: não.** Nenhuma recusa da base saiu. Os testes retirados ou juntados neste delta nasceram nesta branch e cobriam a exceção que não existe mais.

**Provas da revalidação:**
- `tests.test_catraca_item_de_lista`: 20 testes, `OK`, na cópia de revisão.
- Sonda de comparação entre a regra do head anterior e a do novo, nas funções que leem e comparam os itens: 16.833 retiradas de um item, em amostra de até 40 por módulo de `tests/`. A anterior acusa 3.356 e a nova, 4.282; nenhuma retirada acusada pela anterior deixou de ser acusada pela nova.
- Na mesma sonda, módulo sem mudança não acusa nada.
- Custo: a leitura dos itens de todos os módulos de `tests/` levou 7,8 s no total, e 0,38 s no pior módulo; 5.000 itens editados de uma vez, 0,2 s.
- Suíte e mutação das três specs do diff: verdes no CI do commit revisado.

Nenhum risco aceito.
