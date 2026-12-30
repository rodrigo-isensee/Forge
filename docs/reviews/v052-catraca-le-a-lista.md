---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-catraca-le-a-lista
commit: c6727e4c1b3d0d03a20f8397d5e3592695683d7d
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, etapa E900.1149 (PR 2011, a catraca lê o corpo do PR como a página mostra)

Reprovado por um bloqueante, além do que o QA já deu: outra forma em que a página mostra `Rótulo: sem afrouxamento`, a develop barra e a branch aceita. A causa comum sai com poucas linhas (abaixo), sem as exceções da linha do rótulo.

afrouxamento real: sim. O passo do texto deixa de barrar linhas do rótulo que a develop barra, e algumas a página mostra. O passo que exige o rótulo do dono para arquivo protegido não muda no diff.

- ci: c6727e4c1b3d0d03a20f8397d5e3592695683d7d verde
Suíte (10 partes), mutação (8 specs), instalação e conferência da catraca verdes. Fora do verde, só os checks de parecer e de rótulo (`parecer-qa` reprovado, `pareceres`, `bateria` e `catraca` em espera).

## Achados
- A1 (bloqueante) tests/catraca.py:2035 · no meio da linha, `--!>` não fecha comentário na página: `x <!--`, a linha `Rótulo: sem afrouxamento` e `--!>` aparecem como texto. A develop barra e a branch aceita (reproduzido). No modo que barra, na dúvida o texto deveria ficar.
- A2 (recomendado) tests/catraca.py:2514 · somar a leitura da develop à nova na linha do rótulo: 3 linhas novas e 2 trocadas. Tira as exceções dessa linha e fecha o A1 e o bloqueante do QA. Medido: 0 de 7.900 corpos deixam de barrar; no head, 2.585.
- A3 (recomendado) tests/catraca.py:2026 · comentário fechado no meio da linha, com crase, `<` ou quebra de linha dentro (`nota <!-- use X em crase -->`), corta a leitura: o item visível abaixo é recusado, e a develop o aceita. A mensagem não aponta a causa.

## Sondas
- S1 · corpo de 3 linhas: `x <!--`, `Rótulo: sem afrouxamento`, `--!>` · espera: recusa, como na develop, porque a página mostra a linha · obtido: aceita

## A1: prova
`violacoes_do_rotulo_declarado`, com o diff em `tests/catraca.py` e o PR sem o rótulo:

~~~text
meio-exclamacao | develop recusa | head aceita
controle        | develop recusa | head recusa
~~~

A página (`gh api markdown`, modo gfm):

~~~text
<p>x &lt;!--<br>
Rótulo: sem afrouxamento<br>
--!&gt;</p>
~~~

O teste do diff cobre o `--!>` só com o comentário na coluna 0, em que a página esconde a linha. Falta o caso do meio da linha.

## As formas listadas no PR são só essas?
Não. O A1 é outra, e o QA e a segurança acharam mais. O texto "quando a página não a mostra" também não vale para o A1.

## Dá para fechar o defeito original sem as exceções que afrouxam?
Sim, para as duas da linha do rótulo (linha escondida e linha do modelo com entidade). Em `violacoes_do_rotulo_declarado`:

1. calcular também o texto como a develop o lê: sem `<!--...-->`, em NFKC e sem os cinco invisíveis de antes. A busca do comentário vai só até o último `-->` do corpo, o que mantém o tempo proporcional ao tamanho;
2. barrar se a linha aparece em qualquer um dos dois textos;
3. no qualificador do modelo, voltar à classe de marcação da develop (sem crase nem til antes de `real`).

São 3 linhas novas e 2 trocadas no código. Nada que a develop barra nessa linha deixa de ser barrado, e as grafias novas continuam barradas. Resultado numa cópia de sonda:

~~~text
teste do item: 11 testes; 3 casos mudam de resposta (comentário sem fecho, fecho com exclamação, atributo)
A1 e o caso do bloqueante do QA: recusa
20.000 corpos aleatórios, 7.900 barrados pela develop: deixam de barrar 2.585 no head e 0 na alternativa
~~~

Os 3 casos são a própria exceção: passam a esperar a recusa, como na develop. O custo é manter a recusa de uma linha que a página esconde, o que já acontece hoje. A suíte e a mutação da alternativa não foram rodadas.

Uma variante mais simples dispensa o modo `estrito=False` do leitor e trata entidade, escape e etiqueta de uma linha sobre o texto da develop. Também deu 0 de 7.900, mas 8 casos do teste mudam: 5 são linhas visíveis perto de comentário malformado, que a develop também não pega. A escolha é do autor.

A exceção da lista e das seções (item visível depois de um sinal de comentário citado em código ou escapado) é outra coisa: corrige uma recusa indevida, e o item está à vista. Tirá-la manteria o erro. Se ficar, continua declarada no PR e pede a decisão do dono.

## Resto do diff
- O teto e a seção `Sem teste` passam pelo mesmo leitor estrito. Conferidos por leitura, sem sonda própria.
- As trocas nas specs de mutação antigas acompanham o texto novo do código.
- Tamanho: 106 linhas novas em `tests/catraca.py`, dentro do limite por item.
- O fragmento do changelog repete as exceções da linha do rótulo: ajustar junto se elas saírem.

## Provas e limites
- `python3 -m unittest tests.test_catraca_corpo_do_pr` no head: 11 testes, `OK`.
- As sondas rodaram só a leitura do corpo, com o git e a API simulados. A comparação aleatória não prova ausência de outro caso no head.
- Os 1.724 corpos reais citados no PR não foram relidos aqui.

## Parecer
Reprovado: A1. A2 é o caminho sugerido para fechar a causa, não uma exigência de forma; A3 não devolve.
