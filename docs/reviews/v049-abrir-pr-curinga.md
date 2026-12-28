---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-abrir-pr-curinga
commit: 3a7baabc7b219de0bac5c78a247b71bbe42d281b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v049 (E1.4285), PR 1904, o curinga que abrevia o nome da ferramenta segue o papel

## Rodada 1 (E1.4285, head 3a7baabc)
Escopo: diff `e5c339df..3a7baabc`, 3 commits, 6 arquivos: `hooks/conformidade.py` (+7/-3), o teste, 3 specs de mutantes e o fragmento do changelog. Revisor: instância que não é a autora.

- ci: 3a7baabc7b219de0bac5c78a247b71bbe42d281b verde
  - Run 52360423179, rodada 1, `success`: suíte 1 a 10 no 3.12, teto de pulados, verificações longas, instalação e passos. Os três jobs de mutação (`v049-abrir-pr-papel.json`, `-4.json`, `-5.json`) terminaram em `success` no passo que reprova o sobrevivente. Catraca (conferência): `success`; falta só o rótulo.
  - Lido pelo estado dos jobs e dos passos. O texto dos logs não foi lido: o destino deles está fora da rede liberada.
- Teste do diff: `python3 -m unittest tests.test_conformidade_abrir_pr_papel` dá `Ran 6 tests`, `OK`.

### O que o brief pediu
- **Só os dois filtros prévios e a descrição mudaram:** sim. O diff do hook tem a constante `SO_CURINGA`, a condição do filtro no projeto e na sessão do Forge, o comentário dela e a descrição da função. A decisão (`o_que_roda`, `glob_casa`, a política `pr_criar`) e a mensagem são as mesmas.
- **O custo declarado vale para este head:** em parte conferido. O `hooks/conformidade.py` da base deste PR é o mesmo blob do head do PR 1898 (`669f3ec7`), então o "antes" da medida é o desta base. O "depois" foi medido num commit que só existe na cópia do autor, e não pude comparar o blob dele com o deste head. O que sustenta o head é o CI: a suíte no 3.12, onde o teto do corpus é conferido com ruído zero, passou, e este PR não mexe no teto.
- **Nenhuma leitura aceita na develop passou a ser recusada, fora a declarada:** há uma, estreita, no A1. Saiu da leitura do código, não de execução. Para haver recusa nova, o programa do comando (ou o script do interpretador) tem de ter curinga, casar com o nome da ferramenta e vir com outra palavra. Argumento de leitura ou de busca não chega a isso. O caso que sobra é a lista de arquivos do shell: o hook lê o conteúdo do parêntese como um comando, e o primeiro item vira o programa.
- **O texto do PR é o que o hook faz:** sim, menos na frase "continua livre a lista de arquivos", que vale para a lista que começa por curinga puro ou por nome que não casa com o da ferramenta (A1).
- **Tamanho:** 7 linhas de código no hook, um comportamento (`R-REVIEW`, H1).

### O que não foi verificado
- A comparação por execução entre o hook da base e o do head, com linhas fora do teste, não rodou: o hook da sessão recusou o comando da sonda (`R-VERIFY`), e ela não foi refeita por outro caminho. O A1 fica, por isso, como dedução da leitura.

afrouxamento real: não. A condição nova é a antiga mais uma alternativa (`or`), então tudo o que chegava à conferência continua chegando; a conferência, a mensagem, `hooks/conformidade.json`, `tests/config.json` e o teto de custo não mudaram.

### Leitura
- Cada termo da condição tem mutante declarado nos dois modos, até 8 por arquivo, e os testes são de comportamento, pelo hook real.
- A condição está repetida nos dois filtros. O comentário dá o motivo: chamada de função conta no custo do corpus.
- A descrição da função diz o limite em termos neutros.

## Achados
- A1 (recomendado) hooks/conformidade.py:3183 · Pela leitura (não executado), a lista do shell cujo 1.º item é um curinga que casa com o nome da ferramenta, seguido de outro item, passa a ser recusada (`a=(bin/forge-* docs)`); a develop aceita e o PR diz que a lista segue livre. Contorno: outro item primeiro. Cabe declarar no PR.

## Parecer
Aprovado no head 3a7baabc. O A1 não devolve o PR: erra para o lado da recusa, é estreito e tem contorno.
