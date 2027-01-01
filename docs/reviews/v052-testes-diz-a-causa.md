---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-testes-diz-a-causa
commit: 7db2cb1c834523c2b4f66ee956c6cc194b9781d2
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-01
---
# Review: v052, o plano não perde teste e a mensagem diz a causa (E900.1621, PR 2080)

## Achados
- A1 (recomendado) bin/forge-testes:1705 · Classe que falta só na base e cujo teste falha no HEAD: a linha `H=falha` some e fica só "não existe na base" (S1); a saída vai de 1 a 2, nunca verde. Dizer também a falha do HEAD quando a classe falta só na base.

## Sondas
- S1 · --vermelho com test_lib.Nova, classe definida só se lib.UM (produção do diff) e com self.fail · espera: a falha do HEAD dita, como na base do PR (H=falha, rc=1) · obtido: sem veredito (a classe Nova não existe na base), rc=2

## Parecer
**Aprovado.** Os cinco pontos corrigem o defeito descrito. O A1 é um canto raro e não pede commit neste PR.

- ci: 7db2cb1c834523c2b4f66ee956c6cc194b9781d2 verde

Run 53150682877: as 10 partes da suíte, a instalação, o teto de pulados e a mutação das 2 specs do diff verdes; catraca verde no run 53150695448.

### Os cinco pontos
| Ponto | Corrige? | Como foi conferido |
|---|---|---|
| T4 | sim | `scripts/arvore-testada.py` passa a levar `test_suite_partes`; o caminho com regra no mapa segue só com ela |
| T5 | sim, só a mensagem | segue sem veredito (saída 2), sem contar como prova |
| T6 | sim | a classe ausente é dita pelo nome e pela cópia em que falta; a saída vai de 1 a 2 |
| T9 | sim | os três motivos saem separados; as notas de `planejar_afetados` só têm os dois tipos que o texto supõe |
| T10 | sim | `ritmo-e-corte.md` pede `tests.test_pesos_teto` verde antes do commit dos pesos |

### O plano de testes
Planos da base e do head comparados, na mesma árvore, para os 129 arquivos de `bin/`, `hooks/`, `scripts/` e `.github/`: nenhum módulo saiu, entraram módulos em 8 arquivos, todos no plano sem opção, e o `--afetados` não mudou em nenhum. O resultado bate com o que o autor declarou no PR. Os 25 merges reais que ele comparou não foram refeitos.

### Cobertura de mutantes
`forge-mutante --cobertura --base 33ea0f8cb1b0aa77720dc792d18e4f0f9c83d8d9`: toda condição mudada tem mutante declarado, nenhuma descoberta. São 28 mutantes, com os dois operandos da condição do T4 cobertos (DC-M2 e DC-M3). A morte deles vale pelos dois jobs de mutação verdes no head; não rodei a mutação à mão. O `raise` de `executar` não tem mutante: por leitura, sem ele a função para logo adiante, em `suite` sem valor, e a cópia segue sem registro.

### Afrouxamento
afrouxamento real: não. Nenhum teste que rodava deixa de rodar e nenhum vermelho vira verde. Dois resultados do `--vermelho` passam da saída 1 para a 2, que também não vale como prova: a classe que não existe e o caso do A1, em que a linha da falha no HEAD deixa de aparecer. Já era assim quando o módulo inteiro não carrega na base.

### Testes
`tests.test_testes_diz_a_causa`: 20 testes, OK. A suíte inteira não foi rodada aqui; vale o CI.
