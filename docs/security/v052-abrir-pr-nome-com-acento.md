---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-abrir-pr-nome-com-acento
commit: 6111e0e76d87d68a5ebc7244515773965a4e15da
parecer: aprovado
afrouxa: não
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052 E900.284 (PR 1777, nomes do diff lidos por NUL na abertura do PR)

Gatilhos: controle do Forge (`bin/forge-abrir-pr`, que confere o diff contra o brief selado antes de abrir o PR).

## Afrouxamento real
**Não.** O que passou a abrir é o nome que o brief declara, ou que já era sempre aceito, e que a develop recusava só porque o git o mostrava entre aspas: acento, aspas, barra invertida e outros caracteres fora do ASCII que não estão em `OCULTOS` (`bin/forge-abrir-pr:60`). O `forge-check entrega` já aceitava esses nomes declarados. A regra do que é declarado, a do oráculo e a isenção do patch do dono não mudaram.

## Respostas
Comparei a develop com o head em repositórios descartáveis: 41 nomes, cada um com as duas configurações de aspas do git.

1. **Os casos do estudo estão fechados?** Sim, todos com teste em `tests/test_forge_abrir_pr.py`: B1 (`:507`), B2 (`:516`), B3 (`:521`), B4 e B5 (`:525`), B6 e B7 (`:530`), B8 (`:536`), D1 (`:549`), D2 e D3 (`:555`), C1 a C4 (`:568`), G1 (`:578`).
2. **Nome hostil altera corpo, saída ou comando?** Não. No corpo, cada nome ficou em um item de uma linha, com os caracteres de `OCULTOS` e a crase escapados (`bin/forge-abrir-pr:223`); nas faltas `brief:`, o mesmo escape (`:191`, `:193`). Nenhum nome entra na linha de comando do `gh` (`:315`), e os comandos do git recebem lista de argumentos, sem shell.
3. **A falha da catraca que virou falta esconde outro erro?** Não libera nada: só o erro de decodificação é capturado (`:113`), ele volta como falta, a saída segue 1 e o `gh` não é chamado. As outras exceções continuam a subir. O ganho é que as faltas das outras conferências aparecem. A mensagem não diz qual arquivo; o que a catraca já tivesse escrito naquele modo não sai, como antes.
4. **Saiu alguma recusa?** Só a das aspas do git, descrita acima, que é o objetivo da etapa. Entraram três: espaço na ponta do nome, caractere de `OCULTOS` mesmo com as aspas do git desligadas, e lista do diff que o git não lê (saída 2, `:285`).

## Diff inteiro
Li os cinco arquivos. Nada fora do que a etapa pede. A classe de teste `BriefSelado` só separa a preparação comum; os testes antigos trocam texto por lista sem mudar o esperado. A spec `tests/mutantes/v048-abrir-pr-arquivos-2.json` mira a mesma guarda no `bin/forge-check`, onde a leitura agora está, com o mesmo teste.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodados aqui: os 14 testes de `NomesDoDiff` e `ForaDoBriefDireto`, OK, e a comparação acima, feita nas funções de leitura, de recusa e de corpo. Não medidos: GitHub e `gh` reais e a exibição do corpo no site. Suíte e mutação das duas specs: só no CI, verdes. Varredura de segredo e de dependência à parte: não se aplica, o diff não toca nenhuma das duas.

- ci: 6111e0e76d87d68a5ebc7244515773965a4e15da verde
