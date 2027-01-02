---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-testes-heredocs-rapidos
commit: 74606d1279b2bfa49918c9ea6a9c8eb8b7211c89
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-02
---
# Review: v052, o oráculo dos heredocs escreve cada linha uma vez por texto (E900.1936, PR 2117)

## Parecer
**Aprovado**, sem achados. O oráculo continua sendo o código da base. A memória nova só evita escrever de novo a mesma lista de palavras, e não esconde diferença entre textos.

afrouxamento real: não. Só mudam `tests/test_hooks.py` e o fragmento do changelog. Nenhum teste, entrada ou asserção saiu, e o oráculo novo respondeu igual ao antigo em todos os textos comparados.

- ci: 74606d1279b2bfa49918c9ea6a9c8eb8b7211c89 verde

Rodada 53277064080: as 10 partes da suíte, a instalação, a catraca e a mutação das specs do diff verdes.

### A memória pode esconder uma diferença?
Não, por leitura e por sonda:
- **Chave:** é a lista inteira de palavras, na ordem. A linha escrita depende só dela e de constantes do módulo. Todas as palavras lidas na sonda são texto comum (`str`), sem subclasse com dado a mais que a comparação ignorasse.
- **Vida:** o guardado fica no objeto `DonosDosHeredocs` do lado da base, criado a cada texto. Não passa de um texto a outro.
- **Independência:** o código de produção não lê nem grava esse guardado, e o oráculo não usa `segmento` nem os caches de `montar` da produção.

A sonda comparou o oráculo do commit base com o do head, com os caches zerados antes de cada lado:

| Medida | Resultado |
|---|---|
| Textos | 7291: os 4431 do teste, os comandos das fixtures sem `<<` e 3 escritos para a sonda |
| Donos | 52781 |
| Oráculo antigo diferente do novo | 0 |
| CPU só do oráculo | 83,7 s no antigo, 10,7 s no novo |

O ganho confirma a ordem de grandeza declarada no PR. Os dois testes que mais usam o oráculo, juntos, levaram 17,7 s e passaram.

### O teste ainda pega os erros?
Quatro quebras na classe de produção, contra os dois oráculos, com um em cada 15 textos do teste (296):

| Quebra | Textos diferentes, oráculo antigo | Oráculo novo |
|---|---|---|
| O segmento perde o último item | 253 | 253 |
| A chave do segmento perde o começo e o fim | 26 | 26 |
| A chave do texto montado vira só o tamanho | 26 | 26 |
| A chave do segmento perde só o fim | 0 | 0 |

### A quarta quebra do corpo do PR: equivalente
É equivalente, não lacuna antiga. Em `indice_das_partes` (`hooks/_comum.py`, linhas 1505 a 1510), todo lugar com o mesmo começo recebe o mesmo fim, o último do pipeline. Dentro de uma leitura e de um nível, o começo já determina o fim, e tirar o fim da chave não junta dois segmentos distintos. Na sonda, em 54709 segmentos, nenhum começo apareceu com dois fins. Nenhum teste poderia pegar essa quebra, e não há o que corrigir. Ela só deixaria de ser equivalente se a montagem do índice mudasse.

### O que não foi verificado
O módulo inteiro e a suíte não rodaram aqui; vale o CI. O ganho no tempo total do CI não foi medido.
