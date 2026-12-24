---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-area-credencial-em-todo-arquivo
commit: 4248819eb867f165e8a23ecdc151d5d6b623de3b
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v052, E900.49 (PR 1739)

O código cumpre o que promete e não abre risco novo. O que reprova é a prova: um check de mutação do head terminou vermelho, por causa reproduzível e não por falha do ambiente.

Gatilhos: segredos e configuração (busca de credencial antes de salvar a área).

## Achados
- A1 (bloqueante) tests/mutantes/v052-area-credencial-em-todo-arquivo-2.json:25 · mutação vermelha no CI: o mutante do nome com espaço não muda o aviso, porque `caminho_impresso` já tira o `\t` do fim; falta teste que prove o `strip` de `bin/forge-check:7473`

## Sondas
- S1 · caminho_impresso("docs/ação nova.md" + "\t") == "docs/ação nova.md" · espera: False, para o teste distinguir o mutante · obtido: True

## Detalhe dos achados
**A1.** Severidade: baixa (só a prova; a credencial é acusada com ou sem o `strip`). O check `mutação (specs do diff)` da segunda spec saiu com código 1, e o `bateria` cai junto. O registro do job não foi baixado: a causa foi deduzida da leitura do código e da sonda S1. O `strip` só faz diferença observável no nome que o git põe entre aspas. Correção mínima: um teste com nome desse tipo (por exemplo, com aspas no nome) e o mutante apontado para ele; ou tirar do `strip` o que a limpeza da impressão já faz e ajustar a spec. Esforço: P. Dono: o autor (`tech-lead`).

## O que foi conferido
- **Credencial que era achada e passa a escapar:** nenhuma encontrada. A busca da base e a do head rodaram lado a lado em repositórios de brinquedo, com valores falsos: os seis tipos de `AREA_SEGREDOS`, arquivo sem fim de linha, editado, renomeado e editado, conteúdo que imita cabeçalho e preferências pessoais de cor e de prefixo do diff. Tudo o que a base acusava o head acusa.
- **Casos novos cobertos:** byte nulo, texto fora do UTF-8 (na base, erro interno), separadores de linha que não são o `\n` e linha que imita cabeçalho. Binário comum não gera aviso falso.
- **Valor nunca exibido:** o aviso traz só arquivo, linha e tipo (`bin/forge-check:7475`); nenhuma saída das sondas trouxe o valor. O corpo do PR e os testes não têm valor real; o falso é montado em partes.
- **Falha do git na busca:** qualquer código diferente de zero devolve `None` (`bin/forge-check:7464`), que desfaz o preparado e recusa antes do commit e do envio (`bin/forge-check:7515-7519`). Provado com objeto ausente e com índice corrompido. Quando o objeto falta e o arquivo segue intacto na pasta, o git lê a pasta, e a credencial é acusada do mesmo jeito.
- **Conversor e programa externo:** `--no-textconv` e `--no-ext-diff` ficam na chamada; o teste do conversor passa.

## Há afrouxamento real de controle?
**Afrouxamento real: não.** A busca lê mais conteúdo e recusa em mais casos. Nenhuma regra, trava ou teste protegido foi removido; a condição apagada, declarada como isenta, foi trocada por uma leitura mais estrita do cabeçalho.

## CI e testes
No head revisado: as 10 partes da suíte, a instalação e a primeira spec de mutação terminaram verdes; a segunda spec de mutação terminou vermelha (A1). Os 15 testes do arquivo tocado passam também aqui.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, os testes do arquivo tocado e sondas locais. Suíte e mutação não rodaram aqui, só no CI.
