---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-fila-a01
commit: 8a940cc2bd38cacd146fdb7493eec81e5989daea
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-02
---
# Review: v052, item A01 (E900.1832, PR 2103)

## Achados
- A1 (recomendado) bin/forge-check:4932 · Com a spec fora do formato, o motivo diz `id ilegível de <spec>` e a linha pede para rodar a mutação de novo; quem lê não sabe que o conserto é na spec. Dizer "acerte os `mutantes` da spec" e dar o mesmo motivo à spec com a lista vazia, hoje sem motivo próprio nem teste.

## Sondas

## Parecer
**Aprovado.** A prova de mutação da entrega passa a trazer a linha de resultado de cada id das specs da branch, na rodada da própria spec. É o que o item A01 pede, num comportamento só e dentro do tamanho por item (17 linhas em `bin/forge-check`). O achado é de texto e não pede commit novo neste PR.

afrouxamento real: não. As recusas de antes continuam, na mesma ordem, e a nova vem depois delas; nenhum teste ou asserção saiu. O rótulo pedido pela catraca vem do arquivo protegido.

- ci: 8a940cc2bd38cacd146fdb7493eec81e5989daea verde

Run 53251273635: as 10 partes da suíte, a instalação e a mutação da spec do diff verdes; a conferência da catraca, verde no run 53251273565.

### Quem entrega certo segue passando?
Sim. As formas foram lidas no `bin/forge-mutante` e conferidas com logs montados no mesmo formato:

| Forma da linha ou do log | Resultado |
|---|---|
| morreu; morreu por erro, com ` · ` no motivo; várias trocas (`par com`) | aceita |
| equivalente com testes e sem testes | aceita |
| id de 32 caracteres; id chamado `equivalente`; caminho com espaço | aceita |
| id igual em duas specs, em rodadas separadas ou com dois hashes na mesma linha | aceita |
| várias rodadas no mesmo arquivo; a mesma spec rodada duas vezes | aceita |
| avisos da ferramenta no meio do log | aceita |
| branch sem spec, com mutação de outra stack | aceita, como antes |
| `sobreviveu` ou `sem veredito` no lugar do resultado | recusada |

Os 18135 ids das specs do repositório, escritos na forma que a ferramenta grava, são todos reconhecidos. Log de 7 MB lido em menos de 1 s.

### Spec fora do formato ou vazia
- **Fora do formato** (sem `mutantes`, nulo, número, item sem id): a entrega reprova sem quebrar. A mensagem aponta a spec, mas não diz o conserto (A1).
- **Vazia:** o `forge-mutante` a recusa antes de rodar ("de 1 a N mutantes"), e a entrega reprova por falta da linha da rodada.

### O que foi conferido
- O diff inteiro no `commit:`, contra o item A01 e as regras de leitura do `docs/engineering/praticas.md`: nomes, tamanho e duplicação sem ressalva; regras com ID e ADRs respeitados. A segurança tem parecer próprio.
- O teste das formas usa o log gravado pela própria ferramenta: se o formato mudar, ele falha.
- Os 14 mutantes declarados cobrem a condição nova, os dois erros tratados e cada parte do padrão da linha.
- Sondas só em pasta descartável; nenhuma suíte nem mutação rodou nesta máquina.
