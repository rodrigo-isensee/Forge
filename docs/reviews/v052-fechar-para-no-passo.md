---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-para-no-passo
commit: 3cdd2ea7cd0c81ea02953f38880306c390bee1dd
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-31
---
# Review: v052, o fechamento diz o passo certo e lê do lugar certo (E900.1577, PR 2068)

## Achados
- A1 (recomendado) bin/forge-fechar:3126 · `tirar_as_corrigidas` lê o pedido sem a pasta de `--raiz-pedidos`, e a busca que a chama agora lê nela primeiro: com pedidos diferentes, sai aviso a mais ou falta uma busca. O veredito segue do `forge-check pr`. O PR já declara o limite.

## Parecer
Aprovado, com um recomendado. Nenhuma parada do fechamento some, muda de código ou passa a aceitar.

afrouxamento real: não. As duas recusas da conferência de promoção continuam, com código 1; o gancho de envio passa a rodar num caso em que não rodava; a ordem nova de leitura do pedido só afeta a busca de commits, e quem decide é o `forge-check pr`.

- ci: 3cdd2ea7cd0c81ea02953f38880306c390bee1dd verde

### O que foi conferido
- **F5, passo da recusa:** `conferir_1c` tem três chamadores (`promovivel` e os dois ensaios) e `promovivel` tem dois; todos passam passo e contexto. Condições e saída das duas recusas são iguais às da base; só o texto muda. O texto do 1c é o mesmo de antes.
- **F6, gancho da cópia da marca:** a leitura antiga e a nova foram comparadas em oito configurações. Dão o mesmo resultado em sete: nenhuma, global, sistema, `include` no global, valor vazio, valor do ambiente e `GIT_CONFIG` de outro arquivo. Só diferem no arquivo do sistema com `GIT_CONFIG_NOSYSTEM=1`, em que o git não usa valor nenhum e a antiga contava um. O `/dev/null` que a função `git` do script põe sai com o escopo `command` e não é contado. O segundo arquivo global é provado pelo teste do PR.
- **F7, pasta pedida:** no Forge, a ordem é a do `raizes_de_pedidos` do `forge-check`: a pasta pedida, a de controle, a cópia principal. Sem a opção, nada muda. Pedido ilegível na pasta pedida para antes do passo 1.
- **Testes que falham sem o conserto:** com o `bin/forge-fechar` da base, 5 dos 8 testes novos falham (2 do F5, 2 do F6, 1 do F7), como o PR diz; os outros 3 guardam o que não podia mudar. No head, os 8 passam.
- **Mutantes antigos:** M10 troca a mesma guarda por `if false` e FL-M13 tira a mesma nota do fim da recusa; os testes declarados não mudaram. Seguem provando o mesmo.
- **Mutação:** os checks das três specs do diff passaram no CI deste head. A rodada local de PP-M5 e PP-M7 foi recusada por falta de CPU. `--conferir` acha todos os trechos e `--cobertura` não aponta condição sem mutante, só linhas de texto e de declaração.
- **F4 fora do PR:** o motivo se sustenta. A sessão que não consegue devolver a trava já para ali com código 4; mudar só essa linha não resolve o caso, e a releitura do PR antes do merge continua.
- **Commits:** um por ponto, mensagens claras, fragmento do changelog presente.
