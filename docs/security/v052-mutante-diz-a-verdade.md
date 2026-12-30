---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-mutante-diz-a-verdade
commit: 9dcd55cc68f4a3d9b69c2a6c3125de6f9c0542a7
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, E900.1041 (PR 1989, volta 3)

Aprovado, sem achado aberto. O A5 está fechado: a conferência em cópia limpa agora roda depois do veredito de todos os mutantes de todos os pedidos da chamada, e só se todos foram aceitos. Na mesma chamada, não achei caso em que o head aceite o que a develop recusava.

Gatilhos: controle do Forge (ferramenta de mutação e catraca), CI/CD (a mutação do diff usa `--base`).

- ci: 9dcd55cc68f4a3d9b69c2a6c3125de6f9c0542a7 verde

afrouxamento real: não. Os vereditos da chamada saem antes da conferência, pela mesma decisão da develop, e a conferência só pode trocar um aceite por recusa.

## Detalhe dos achados
**A5 fechado, no 9dcd55cc6.** `bin/forge-mutante:1876` calcula o código de todas as rodadas como a develop; a conferência vem depois (`bin/forge-mutante:1877` a `bin/forge-mutante:1881`) e só com esse código em 0. As sondas da volta anterior voltaram a sair com 2, também com os mutantes em pedidos diferentes, na ordem trocada e com dois processos. Testes: `test_a_conferencia_so_roda_depois_do_veredito_de_todos_os_mutantes` e `test_a_conferencia_so_roda_depois_das_rodadas_de_todos_os_pedidos`; as guardas têm mutante em `tests/mutantes/v052-mutante-diz-a-verdade-3.json`.

**A3 e A4 seguem fechados:** as sondas deles saem com 2, como na develop.

## O que foi conferido
Delta lido: a48734ea3..9dcd55cc6 em `bin/forge-mutante`, testes e specs; e a decisão inteira contra a base 2f3d3289c, cuja ferramenta é igual à da develop de hoje.

- Simulação da chamada inteira, com um a três pedidos e testes que deixam estado dentro e fora da cópia: 30.000 chamadas sorteadas, nenhuma com código menor no head. A mesma simulação acha 127 no código anterior, o que mostra que ela enxerga o defeito.
- Sondas reais em repositórios descartáveis, na base, no código anterior e no head: nove specs do A3, do A4 e de casos legítimos, e sete formas de chamada do A5. Nenhuma saiu com código menor que a develop na mesma chamada, e os legítimos seguem em 0.
- De uma chamada para a outra, na mesma máquina: o estado que um teste deixa fora da cópia já passava na develop, pela rodada da spec inteira. O head também executa esses testes na chamada com `--base`, na conferência; é uma ocasião a mais do mesmo efeito, não um efeito novo. Não alcança o CI, que roda uma spec por máquina (`.github/workflows/ci.yml:879`), nem a prova de entrega, que recusa rodada dirigida (`bin/forge-check:4829`). Fica como nota, sem pedido de mudança.
- Specs editadas no delta: mudam a âncora do trecho ou levam a guarda para o código novo; nenhuma guarda que segue no código perdeu o mutante.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usados: leitura do diff, `tests/test_mutante_diz_a_verdade.py` (34 testes, verdes), a simulação e as sondas acima. A suíte e a mutação são as do CI. O `gitleaks` não foi usado: lacuna registrada; na leitura do diff não há segredo.
