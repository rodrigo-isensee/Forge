---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-teste-publicacoes-teto
commit: 71405618f134bad60c5c2a3bfa758f023b0a3a16
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052, teto do teste das publicações do PR (E900.169, PR 1761)

## Achados
- A1 (recomendado) tests/test_ci_workflow.py:280 · O comentário atribui ao `-S -I` um ganho que quase não existe: medi cerca de 2 ms de CPU por partida (20,9 para 18,8 ms), perto de 0,6 s em 300 chamadas, num caso de 30 s. Tirar o `-S -I` e o comentário, ou dizer o ganho medido.

## Parecer
Aprovado. Afrouxamento real: não.

1. **Subida de 60 para 180 s.** Tira a dependência da carga; não esconde lentidão do passo de verdade. O `gh` do teste é falso e sem rede, então o tempo dele mede a partida de centenas de processos na máquina local, não o passo do CI. Quem limita o passo real é o `timeout-minutes: 5` do job, que o diff não toca. Na minha rodada, com carga média entre 3,5 e 10,8, os dois casos mais lentos levaram 31,6 s e 29,9 s: o limite antigo deixava só cerca de 2 vezes de folga. O que se perde: uma piora do passo que leve o teste a algo entre 60 e 180 s deixa de reprovar. Esse sinal era acidental, nenhum requisito o pedia, e vinha misturado com a carga. A catraca verde não entrou neste julgamento.
2. **Asserções, páginas e commits de teste.** Nada saiu. O diff do teste troca a primeira linha do `gh` falso, cria a constante com o comentário e a usa no `timeout`. São 185 linhas com `self.assert` na base e no head.
3. **`-S -I`.** Inofensivo: o falso só usa a biblioteca padrão e lê `os.environ`, que o `-I` não altera. Mas é quase sobra: em 300 partidas intercaladas de cada forma, a mediana de parede foi de 58,3 para 56,5 ms, e a CPU média, de 20,9 para 18,8 ms. A folga vem do limite novo, como o corpo do PR já diz. Não bloqueia (A1).
4. **Passo travado.** Ainda reprova. Com o `gh` falso dormindo 20 s e a constante baixada para 5 s só na sonda, o caso caiu por tempo esgotado aos 5,0 s; com o `gh` normal e o mesmo limite, passou em 0,5 s. Não esperei os 180 s inteiros. O custo de uma trava sobe de 60 para 180 s por execução, e o job da suíte segue limitado a 20 minutos.

Testes rodados aqui: a classe `PublicacoesDoPr`, 21 testes, verde em 84 s. A suíte inteira fica com o CI. O estouro original dos 60 s não foi reproduzido, nem pelo autor nem por mim.

- ci: 71405618f134bad60c5c2a3bfa758f023b0a3a16 verde
