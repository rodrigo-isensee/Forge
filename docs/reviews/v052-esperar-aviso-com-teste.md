---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-esperar-aviso-com-teste
commit: ad7aa7ca8bfcf167730678681eeef17146e5152d
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052-esperar-aviso-com-teste (PR 1771, E900.183)

- ci: ad7aa7ca8bfcf167730678681eeef17146e5152d verde

afrouxamento real: não. O diff só acrescenta um teste, três mutantes e o fragmento, e isola o ambiente de um auxiliar de teste. Nenhum teste saiu, nenhuma asserção mudou, e as skills e `bin/` estão iguais à develop.

## Sondas

## Parecer
Aprovado, sem achados. O item fecha a recomendação A1 do review do PR 1755, no tamanho que ela pedia.

- **O caso prova a guarda nos dois laços?** Sim. O teste extrai e roda o bloco de `SKILL.md` e o de `envio-longo.md`, com um aviso sem tabulação antes de um `pass`, e confere saída, código e uma leitura só. No `awk`, essa entrada sai 0 com `NF>1` e 1 sem a guarda. Há um mutante por arquivo, e a mutação do CI está verde.
- **Tirar a herança do ambiente mudou o que os outros casos provam?** Não. Os casos dependem do `gh` e do `sleep` falsos, que seguem na frente do `PATH`, e dos arquivos da pasta temporária; nenhum lê outra variável. As asserções são as mesmas e passam. O resultado deixa de depender das variáveis de quem roda, e o idioma fixo em UTF-8 serve aos nomes com acento. O `PATH` ainda vem da máquina, o que é preciso para achar `bash` e `awk`. Detalhe sem efeito: o comentário diz "HOME vazia", mas ela é a pasta dos falsos; o corpo do PR diz "temporária", que é o certo.
- **O terceiro mutante diz algo além do segundo?** Pouco. Com a entrada do teste, `NF>0` e a falta da guarda dão o mesmo resultado; só diferem em linha vazia. O que ele acrescenta é obrigar o caso a usar uma linha com texto: com uma linha vazia no lugar do aviso, o segundo morreria e o terceiro não. Pode ficar; não precisa do par no outro laço, porque o teste é o mesmo.
- **O corpo do PR confere com o diff?** Sim: arquivos, número de mutantes, ambiente e skills sem mudança. O limite declarado, aviso com tabulação lido como check, foi confirmado no `awk`, e erra para o vermelho. A prova pela ferramenta de mutação, que o corpo deixava para o CI, está verde.
- **O teste é simples?** Sim: segue a forma dos vizinhos e reusa `rodar`.

## Provas
- `python3 -m unittest tests.test_esperar_estado`: 31 testes, OK.
- `awk` com quatro formas da guarda (`NF>1`, sem ela, `NF>0`, `NF>2`) e três entradas (aviso solto, linha vazia, aviso com tabulação), cada uma junto de um `pass`: resultados como descritos acima.
- Mutantes: não rodaram aqui; a prova é a mutação do CI.
