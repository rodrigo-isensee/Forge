---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-mutante-diz-a-verdade
commit: a48734ea36701bcdc6b3b23b6a9fb745cf06aa34
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, PR 1989, revalidação do delta (E900.1022)

## Sondas
- S1 · --base, duas trocas, testes [do diff, de fora]; o do diff só passa com o módulo de fora carregado e não lê o arquivo mutado · espera: controle vermelho, rc 2 · obtido: controle vermelho, rc 2 (teste do PR, rodado aqui)

## Parecer
Aprovado, sem achado novo. Delta lido: `a774c4fdf..a48734ea3`, no domínio do review (`bin/forge-mutante`, changelog, quatro specs de mutantes e dois arquivos de teste).

afrouxamento real: não. Com `--base`, a rodada que decide o veredito voltou a ser a da base: mesmos testes, mesma cópia, mesma ordem. A conferência nova só começa depois que essa rodada aceita o mutante, e só tem duas saídas: recusar ou deixar o aceite como estava. Nenhum caminho dela transforma recusa em aceite.

### O que o brief pediu para conferir
- **A rodada com os testes do diff é a da develop.** `par_que_nao_sobrevive` só mudou de forma e `provar` só teve o controle extraído para `recusa_do_controle`, sem mudar o que ele decide. O mutante de uma troca só e a rodada sem corte não passam pela conferência.
- **`recusa_em_copia_limpa` só recusa.** Teste que não passa sem a troca, troca que não se aplica, rodada sem registro, teste pulado e morte saem todos com 2. O sobrevivente não entra na conferência e segue com 1.
- **O resultado de controle guardado não vaza entre mutantes.** Os testes inteiros de um mutante cortado incluem ao menos um teste fora dos módulos do diff e um dentro. O corte usa os mesmos módulos em todas as specs da rodada, então nenhum outro mutante decide a morte com essa mesma lista.
- **Simplicidade.** A versão anterior misturava dois conjuntos de testes dentro do controle e dos pares. Agora há uma função separada, chamada num ponto só, e o caminho antigo ficou intacto. É mais fácil de ler e de reverter.
- **Custo nas specs reais.** A conferência acrescenta uma rodada de controle e duas por par (ou duas pelo equivalente), cada uma com a sua cópia. Contei as specs do repositório: de 16171 mutantes, um só tem o formato que pode chegar a ela (equivalente com testes em mais de um módulo), com três rodadas a mais. É desprezível.
- **As specs realinhadas.** `lote-unico-032-l33.json` segue desligando a mesma guarda, num trecho único no arquivo, e passa no CI. `v0480-mutante-varias-trocas-2.json` voltou a ser igual à da develop.

### O que rodei e o que não rodei
- `python3 -m unittest tests.test_mutante_diz_a_verdade`: 30 testes, OK.
- Onze casos próprios com `--base`, na ferramenta da develop e na deste head. Os cinco que a develop recusa seguem recusados, com o mesmo motivo. Os dois legítimos seguem aceitos. Os outros quatro, que a develop aceitava sem base, agora são recusados. Dois dos onze têm mais de um mutante na mesma spec.
- Suíte e mutação: não rodei aqui; cito os checks do CI no head, verdes, incluídas as seis specs do diff.

- ci: a48734ea36701bcdc6b3b23b6a9fb745cf06aa34 verde
