---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-mapa-forge-check-calculado
commit: 89802ac358bf71b01e7ef78ff572f4d8ad93b83e
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v052, o módulo novo que usa o forge-check entra sozinho no plano (E900.63, PR 1741)

## Gatilhos
Gatilhos: controles do Forge (`bin/forge-testes`, sensível da catraca).

## Achados

- A1 (recomendado) bin/forge-testes:217 · não explorável: o cálculo lê todo caminho que casa com o nome; aceitar só arquivo comum e recusar o resto com o nome dele, como `oraculos()` já faz no mesmo script.
- A2 (recomendado) bin/forge-testes:209 · não explorável: o `^\s*` atravessa linhas e o custo cresce com o quadrado das linhas em branco seguidas (20 mil: 10,7 s, reproduzido); usar só espaço e tabulação no começo da linha.

## Sondas

## Parecer
Aprovado, sem bloqueante.

afrouxamento real: não. O cálculo só soma módulos à lista escrita, que segue inteira; nenhum teste, regra do mapa ou guarda sai.

**Algum teste que hoje roda no plano local deixa de rodar?** Não. Comparei o script da base com o do head na mesma árvore: a lista é igual, com 195 módulos na mesma ordem, e o mapa também. O plano, os afetados e o corte local são iguais para seis caminhos: `bin/forge-check`, dois módulos de `bin/`, um hook, uma regra e a catraca. O cálculo sozinho, sem a lista escrita, acha os mesmos 195.

**Arquivo ilegível, link solto ou nome estranho esvazia o plano?** Não.
- O ilegível, o link solto e a pasta com nome de teste param o script com o nome do arquivo e sem plano na saída.
- Com sete nomes de arquivo (um comum e seis fora do padrão, com espaço, vírgula, ponto, quebra de linha, maiúscula e sinais do shell), nenhum módulo legítimo saiu do plano, dos afetados nem do corte. O nome com ponto leva à suíte completa.

**Quem chama trata a falha pelo lado seguro?** Sim, por leitura. O `pre-push` com o plano ligado roda a suíte inteira, o `bin/forge-mutante` roda os testes declarados inteiros e o `scripts/conferir-reversao.py` não classifica nada.

**O texto ou o nome vira comando?** Não. O cálculo só lê o texto e aplica duas expressões; não importa nem executa o arquivo. O nome segue como argumento de lista, sem shell, e o `scripts/suite-partes.py` recusa o que foge do padrão de módulo.

**Lê fora do repositório?** O conteúdo lido nunca aparece na saída nem na mensagem de erro (reproduzido). Hoje não há link em `tests/`. O A1 fecha o caso.

**Por que A1 e A2 não bloqueiam:** nenhum dos dois encolhe o plano, dá verde falso ou expõe conteúdo. Convém corrigi-los no passo que apagar a lista escrita, quando o cálculo passa a ser a única fonte.

**Testes rodados aqui:** `tests.test_mapa_calculado` e as classes `MapaDoForgeCheck` e `Oraculos` de `tests.test_testes_tocados`: 15 testes, OK. Suíte e mutação (3 specs) lidas do CI.

- ci: 89802ac358bf71b01e7ef78ff572f4d8ad93b83e verde

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do código e sondas locais em pasta de brinquedo; nenhuma varredura externa.
