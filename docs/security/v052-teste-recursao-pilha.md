---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-teste-recursao-pilha
commit: 738dbf38723e2cc74d7a0bfbf5766913cead474e
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052, JSON fundo sem depender da pilha da máquina (PR 1766, E900.228)

Aprovado, sem achado. O diff é só de teste (`tests/test_forge_copia_deps.py`) e o fragmento em `changelog.d/`; `bin/` é idêntico ao da develop.

Gatilhos: nenhum (parecer pedido pela etapa)

afrouxamento real: não

## Perguntas do brief
1. **Alguma recusa do `forge-copia` deixou de ser provada? Não.**
   - O ramo do RecursionError em `selar_esperas` (`bin/forge-copia:1076`) é provado por erro injetado, sem depender da pilha (`tests/test_forge_copia_deps.py:1477`): a mensagem `funda` só existe na injeção, então nenhum outro motivo satisfaz o caso.
   - O manifesto fundo segue recusado nos dois modos. Os dois motivos aceitos são os dois ramos de recusa possíveis (`bin/forge-copia:829` e `:1076`). `recusa` continua a exigir saída 0, nenhuma promoção e nenhum Traceback; em `LimpaEspera`, a espera ainda tem de sair apagada.
   - O motivo "não bate com a pasta" tem prova própria e exata em `:856` e `:1152`. Os casos do registro e o do manifesto acima do teto não mudaram.
2. **Trocar o executável pela chamada injetada tira alguma guarda do teste? Não.**
   - `gancho` (`:1105`) carrega o mesmo arquivo de `bin/` num processo filho, com o mesmo ambiente e a mesma pasta, e chama o mesmo `main` com `deps --selar`. Só a leitura do conteúdo marcado é trocada; os outros casos usam a leitura real.
   - Fica fora só o bloco de entrada do arquivo, que ajusta a saída de caminho não UTF-8 e que este teste não verificava. O executável direto com `--selar` segue exercido por outros testes do módulo (ex.: `:1152`, `:1494`).
   - As asserções finais são as mesmas: linha de recusa, espera apagada, a boa promovida e o modelo igual à lista.
3. **Há afrouxamento real? Não.** Nenhum caso saiu, nenhum teste passou a ser pulado, e a asserção mais larga aceita só recusas. A prova do RecursionError deixou de depender da máquina.

## Achados

## Sondas

## Evidência
- Os dois testes tocados, rodados aqui no head: 2 de 2 verdes com a pilha de 8 MiB e 2 de 2 com a pilha sem limite.
- CI do head verde (`gh pr checks 1766`): 10 partes da suíte, instalação, mutação, teto de pulados e catraca; pendente só a espera do parecer.
- Leitura do diff inteiro, de `conferir_espera`, de `selar_esperas` e do gancho dos testes.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão estática mais os dois testes do diff; a suíte inteira e a mutação ficam no CI. A conferência à mão que o autor relata no PR não foi refeita aqui.
