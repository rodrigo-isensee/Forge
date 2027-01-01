---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-conformidade-destino-pasta
commit: fc2776d9fc0eaa197ea6446a70d4c63f1a32f424
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-01
---
# Review de segurança: v052, nome que chega à pasta de configuração (E900.1571, PR 2067, rodada 4)

Aprovado: o A2 e o A3 da rodada 3 estão fechados, cada um com teste e mutante próprios, e a leitura do delta não achou defeito novo.

- ci: fc2776d9fc0eaa197ea6446a70d4c63f1a32f424 verde

## Gatilhos
Gatilhos: arquivo de `hooks/` (controle que analisa comando).

## Achados

## Sondas

## Detalhe dos achados
- **A1** fechado na rodada 3; o delta não desfaz o conserto.
- **A2** fechado (`hooks/conformidade.py:585`, `:589` e `:593`): as opções que mudam com a versão saíram das duas listas certas, também na forma abreviada, e a palavra seguinte conta das duas formas. Prova: `test_opcao_que_muda_com_a_versao_do_programa_conta_das_duas_formas` e os mutantes DP40, DP41 e DP42.
- **A3** fechado (`hooks/conformidade.py:1497` a `:1499`): as letras que só levam valor num dos programas deixam de valer para os outros três, na leitura do valor e na do destino. Prova: `test_letra_que_so_leva_valor_no_install` e os mutantes DP43 a DP46.

## O que foi conferido
- **Delta lido:** de f2c41e58dce16ba536d52a39442d79286628fe12 a fc2776d9fc0eaa197ea6446a70d4c63f1a32f424, o hook, o teste, as specs de mutação e a documentação.
- **Ajuda das versões instaladas:** as opções do delta foram comparadas com a ajuda de duas versões de `cp` e `mv` e de uma versão de `install` e `ln`; a leitura nova cobre as diferenças vistas. A ajuda do `rsync` não foi relida nesta rodada.
- **Lado do erro:** a opção que virou dúvida só acrescenta uma leitura, e por isso só pode recusar mais. Os casos legítimos do teste seguem livres.
- **Caso de teste trocado:** um caso que fixava a leitura antiga mudou para a nova; é a mudança prevista na rodada 3, e a exigência aumentou.
- **Contra a develop (0bb79246dde1bdb4f91f96953813b2657bd59e2f):** o hook ganha 77 linhas e não perde nenhuma.
- **Teste do PR:** os 22 testes de `tests/test_conformidade_destino_pasta.py` passaram aqui. A suíte e a mutação das três specs estão verdes no CI.

afrouxamento real: não. Nenhuma regra, papel, teste ou teto da develop perdeu exigência.

## Limites
- O leitor de referência da rodada 3 não foi repetido neste head: a comparação automática desta rodada foi recusada pelo hook da sessão e não foi refeita. O fechamento se apoia na leitura, nos testes, nos mutantes e na rodada 3, que mediu em cópia descartável a correção proposta, de mesmo desenho, com zero perda.
- Duas dúvidas fora do delta, sobre versões de programa, não foram provadas e foram entregues ao jarvis.
- A conferência é pelo texto da linha e não substitui o sandbox.

## Rodada anterior
Rodada 3, no head f2c41e58dce16ba536d52a39442d79286628fe12: reprovado, com o A2 (bloqueante, severidade baixa) e o A3 (recomendado, severidade baixa), os dois sobre opção lida de um jeito só quando muda com o programa ou com a versão. O commit daquele parecer era local e não foi enviado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do código, ajuda dos programas instalados, teste do PR e o CI; nenhuma varredura adicional foi rodada.
