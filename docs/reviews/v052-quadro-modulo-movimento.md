---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-quadro-modulo-movimento
commit: 2fb582cfffe1769479cc91ad157c23554831e6a9
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-02
---
# Review: v052, o movimento do quadro passa a um módulo próprio (PR 2108, E900.1861)

Lido: o diff inteiro de `eac75e14aaf82d176dc64206c99c7d40d9527dec` a `2fb582cfffe1769479cc91ad157c23554831e6a9` (15 arquivos), contra a seção 13 do plano de divisão do `forge-check`.

## O que foi conferido
- **Corpo da função:** sem o prefixo `fc.`, o texto do módulo é idêntico ao da base, e a única linha diferente é a assinatura, que ganhou `fc`. A árvore sintática também é igual.
- **Nomes por `fc`:** são os 15 do desenho, e todos existem no `bin/forge-check`. Os demais nomes livres são `re` e `datetime`, que o módulo importa. Ele não importa o `forge-check`.
- **Chegada dos nomes:** `types.SimpleNamespace(**globals())` é montado a cada chamada, e os 8 argumentos seguem na mesma ordem, com `topo`.
- **Falha fechada e ordem:** todos os cartões são conferidos antes da primeira gravação, e o histórico é gravado antes de o quadro mudar, como na base.
- **Módulo ausente:** sai com 2 e nada grava, com teste.
- **Comportamento:** base e head deram o mesmo código, stdout, stderr e arquivos em 55 cenários (11 chamadas em 5 estados do quadro), com data e hora normalizadas.
- **Specs de mutante:** os 22 mutantes reapontados só mudam o arquivo e o prefixo `fc.`; nenhum sumiu. Os 13 novos cobrem operandos que não tinham mutante. As 6 `isentas` apontam condições que só existiam na base e seguem no módulo, com mutante.
- **Testes:** nenhuma asserção saiu. O módulo entrou na lista do teste do sanitizador e no `COBRE` dos dois testes previstos.
- **Tamanho:** 124 linhas de código (59 no `bin/forge-check`, 65 no módulo), dentro do teto de 150. Specs, testes e documentação não contam: leitura confirmada na regra do tamanho por item.
- **Proteção:** o prefixo `bin/forge_check_` está na catraca e no selo, então o módulo nasce protegido.

## Parecer
**Aprovado.** Sem achados: é a mudança de arquivo que o desenho pede, sem conserto junto.

- **Testes tocados:** `test_sobreposicao_quadro`, `ConferirTodas` e `SaidaSanitizada`: 120 testes, OK. O `test_forge_erros` não foi rodado aqui; vale o CI.
- **Mutantes:** `forge-mutante --conferir` e `--cobertura` contra a base saem com rc 0. A mutação não foi rodada aqui; as 8 specs do diff estão verdes no CI.

afrouxamento real: não. Nenhuma recusa, regra, proteção ou asserção sai, e a função movida segue sob o mesmo prefixo protegido. As `isentas` não tiram guarda. A catraca pede o rótulo só porque o PR muda arquivos de controle.

- ci: 2fb582cfffe1769479cc91ad157c23554831e6a9 verde
