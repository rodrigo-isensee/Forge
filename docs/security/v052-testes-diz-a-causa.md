---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-testes-diz-a-causa
commit: 7db2cb1c834523c2b4f66ee956c6cc194b9781d2
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-01
---
# Review de segurança: v052, o plano não perde teste e a mensagem diz a causa (E900.1621, PR 2080)

## Gatilhos
Gatilhos: nenhum (`bin/forge-testes` não está nos `PROTEGIDOS` da catraca); parecer pedido pela etapa E900.1656.

## Achados
- A1 (recomendado) bin/forge-testes:1514 · não explorável: a causa sai crua. Nome de arquivo com quebra de linha põe linhas falsas na saída, e com surrogate o `--vermelho` cai (1, não 2) sem imprimir os outros módulos. O código nunca é 0, e o nome do teste já fazia o mesmo na base. Correção: escapar `tipo` e `arquivo`.

## Sondas

## Parecer
**Aprovado.** Nenhum caminho de ataque novo.

afrouxamento real: não. Nenhum teste que rodava deixa de rodar e nenhum vermelho vira verde. Mudam códigos que já não valiam como prova: a classe que não existe passa de 1 a 2, e o surrogate do A1, de 2 a 1. Em dois cantos raros a linha de um vermelho some da saída, sem verde: o A1 do review e o A1 acima.

- ci: 7db2cb1c834523c2b4f66ee956c6cc194b9781d2 verde

### O que o brief pergunta
| Pergunta | Resposta | Prova |
|---|---|---|
| Nome ou texto vira comando? | não | o plano só devolve módulos achados em `tests/` (`bin/forge-testes:977`) e os comandos são listas, sem shell; o nome entra na regex escapado (`:781`); `--modulos` com `;id` ou `$(id)` é recusado, saída 2 |
| Texto malformado quebra o plano ou esconde teste? | não | 11 textos que citam o script (byte nulo, não UTF-8, aspas e parêntese abertos, recuo errado, CR, BOM, aninhamento de 5000 e outros): em todos o módulo entrou |
| Nome de arquivo estranho encolhe o plano? | não | `;id`, hífen no começo, quebra de linha, espaço com opção e metacaractere de regex: todos levam à suíte completa |
| Erro de carga vira prova? | não | arquivo com byte nulo ou em bytes, propriedade que levanta erro, saída com 0 na carga e pulo na carga: todos sem veredito, saída 2 |
| Erro de leitura dá verde? | não por este diff | ver abaixo |

### Erro de leitura no plano
- O git ilegível segue na suíte completa, ou na saída 2 com `--afetados`. O diff não toca esses caminhos.
- O módulo de teste ilegível que só cita o script fica fora do plano, sem aviso. Não é perda deste PR: a leitura que o pula (`bin/forge-testes:977`) já existia, e na base esse módulo não entrava. O teste da convenção ilegível continua no plano sem opção.
- No `--afetados`, o módulo ilegível ou que é link sai como "não tem arquivo", e a saída é 0 com "nenhum teste rodou", como na base. O CI roda a suíte inteira. Dizer "sem arquivo ou ilegível" cabe em cartão.

### Plano da base contra o do head
Comparei os dois na mesma árvore: 275 planos sem opção (os 190 arquivos da raiz, de `bin/`, `hooks/`, `scripts/`, `.github/`, `.githooks/`, `stacks/` e `templates/`, 60 outros sorteados e 25 trios). Nenhum perdeu módulo, nenhum mudou de modo e 10 ganharam módulos. O `--afetados` saiu igual nos 190 arquivos.

## Provas
- `tests.test_testes_diz_a_causa`: 20 testes, verde. A suíte inteira e a mutação das duas specs valem pelo CI do head.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura estática e sondas locais em pastas descartáveis; a leitura recusada foi simulada, porque o usuário do sandbox ignora a permissão do arquivo.
