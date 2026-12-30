---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-hook-aspas-na-linha-protegida
commit: d605f237ff16b044581920b646ffb8f86317fbbd
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, aspas na linha protegida (E900.1072)

PR 2000, etapa E900.908, base `15d93b6c49de42a3d3e88e649d4c1ef7a6a15f0f`.

## Achados
- A1 (recomendado) hooks/conformidade.py:1969 · a leitura das aspas converte o texto inteiro de novo a cada edição da lista, e o custo cresce com o número delas; numa edição só, não pesa. Sugestão: reaproveitar o texto convertido enquanto ele não muda, ou limitar o número de edições.

## Parecer
Aprovado. A guarda passa a ler as aspas como o editor, e o código é pequeno: uma função nova e um argumento.

- ci: d605f237ff16b044581920b646ffb8f86317fbbd verde

afrouxamento real: não. A leitura literal da develop continua inteira e basta ela para recusar; a das aspas só acrescenta recusas. Nenhum teste, asserção ou guarda saiu.

### O que foi conferido
1. **As duas leituras.** Está certo e simples. O `any` recusa se uma das leituras tira a linha, e a literal é a mesma expressão de antes. Em 20 mil edições sorteadas, nenhuma recusa da base sumiu.
2. **A regra das aspas, com a ferramenta Edit de verdade.** Apliquei edições num arquivo de rascunho e comparei com a função. Saíram iguais a forma das aspas no texto novo (começo, espaço, parêntese, colchete, chave, travessão, apóstrofo e aspas aninhadas), a troca de todas as ocorrências só na primeira forma e as aspas curvas sobre retas. A única diferença vista não é de aspas e já existe na develop; foi ao relatório, fora deste PR.
3. **A mudança do último commit.** A versão anterior não dava ao texto novo a forma das aspas do trecho e, pela leitura do código, recusava acréscimo junto da linha com aspas curvas. A atual a dá, como o editor, e os casos de acréscimo passam no teste.
4. **Quem mais usa a função.** O `acrescenta_decisao` não passa o argumento novo e segue como estava.
5. **Custo.** Em 1 MB, uma edição foi de 44 ms para 73 ms de CPU, longe do teto de 10 s do hook. O maior pedido local tem 1,4 MB.
6. **Testes.** `tests.test_historico_sem_remover_selo`: 7 testes, OK. A suíte e a mutação da spec são as do CI, verdes no commit revisado.
