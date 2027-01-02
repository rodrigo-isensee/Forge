---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-testes-heredocs-rapidos
commit: 74606d1279b2bfa49918c9ea6a9c8eb8b7211c89
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-02
---
# Review de segurança: v052, E900.1937 (PR 2117)

Aprovado, sem achados. O teste que compara a leitura dos heredocs pelo hook com o oráculo da base confere o mesmo que antes, com menos processador.

Gatilhos: controles do Forge (`tests/test_hooks.py`, teste de controle).

afrouxamento real: não. O diff só guarda a linha já escrita dentro do oráculo. Entradas, pisos e asserções do teste não mudaram, e nenhum arquivo de `hooks/` mudou.

- ci: 74606d1279b2bfa49918c9ea6a9c8eb8b7211c89 verde

## Achados

## Sondas

## O que foi conferido
- **A chave basta.** A linha guardada depende só das palavras, e a chave é a sequência inteira delas (`tests/test_hooks.py:2770`). As funções usadas para escrevê-la não guardam estado (`hooks/_comum.py:1089`).
- **O oráculo segue independente.** O guardado fica num atributo próprio do objeto de cada texto (`tests/test_hooks.py:2767`), que o código de produção não lê nem grava. Cada lado cria o seu objeto, e os caches continuam zerados antes de cada lado (`tests/test_hooks.py:2809`).
- **Mesmas linhas e asserções.** O corpo do teste, com o piso de 4200 linhas e a lista vazia de diferenças, está fora do diff.
- **Oráculo antigo e novo iguais.** Comparados no corpus inteiro do teste: 4431 textos, 52376 donos, nenhuma diferença; 1703 textos têm linha repetida no mesmo dono, o caso em que o guardado é reaproveitado.

## Diferença de propósito
O teste do item rodou com o oráculo novo e uma quebra por vez no código lido, só em memória, sem editar arquivo:

| Quebra | Teste |
|---|---|
| nenhuma | passa |
| o segmento perde a última linha | falha |
| linhas iguais do segmento viram uma só | falha |
| a chave do texto montado vira só o tamanho | falha |
| some a última palavra de cada comando | falha |

Toda falha foi da asserção, não de erro de execução. A quarta quebra do corpo do PR (a chave do segmento sem o fim) não muda o resultado: o fim é função do começo no mesmo nível (`hooks/_comum.py:1505-1510`). Não é lacuna do teste.

## Texto público
Título, descrição, commit e fragmento descrevem só a mudança do teste. Nenhum segredo no diff, por leitura.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e sonda local com o teste do item. Suíte: a do CI, verde no commit revisado, com este teste na parte 7/10 (32,3 s). Nenhuma lista de mutantes mudou, e o job de mutação do CI não teve o que provar; por isso as quebras acima. Lacuna: o `gitleaks` não foi usado.
