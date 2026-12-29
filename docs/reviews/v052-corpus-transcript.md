---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-corpus-transcript
commit: d8af2a595245e397e2a46e0c054a21d27fc8224c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, E900.796 (PR 1960)

## Parecer
**Aprovado, sem achado.** O PR guarda em teste 15 formas de linha do transcript, cada uma com o que o `vigia` e o `segundo_plano` decidem hoje. Nenhum hook muda.

- ci: d8af2a595245e397e2a46e0c054a21d27fc8224c verde

### As formas vêm do formato real?
Sim. Conferi as combinações de campos que decidem o resultado (tipo, `isMeta`, `isSidechain`, `origin.kind`, `promptSource`, `commandMode`, `humanTurn`, marcas de compactação) contra transcripts gravados pelo cliente neste projeto, lendo só nomes de campo e valores de enumeração, nenhum texto. As de linha `user`, as do aviso na fila e a do registro da fila aparecem lá. A chamada de gravação em sidechain não entrou nessa busca: a forma dela é a do bloco `tool_use` que os testes dos hooks já usam.

Uma diferença sem efeito: o resumo de compactação da sessão principal costuma trazer `turnOrigin`, e o corpus o tira. Nenhum dos dois hooks lê esse campo.

### O resultado esperado é o de hoje?
Sim. O teste chama a função real do `vigia` e roda o `segundo_plano` em subprocesso, sobre os hooks sem alteração, e passa. O mesmo texto serve aos dois hooks em todas as formas, então quem decide é a forma. O terceiro teste impede corpus esvaziado, repetido ou só com `nada`.

### O defeito guardado está dito como defeito?
Sim, nos três lugares:
- no item do corpus, o campo `defeito` diz que a fala do dono no meio do turno não conta como entrada sem registro;
- no `leia` do corpus e na docstring do teste, o resultado está guardado, não aprovado;
- no corpo do PR, "parece errado" e "o conserto não está aqui".

Quem consertar o `vigia` muda esse item de propósito, junto com o conserto.

### O tamanho cabe?
Cabe. São 214 linhas adicionadas e nenhuma de código: a contagem do H1 deixa de fora `tests/` inteira (com `tests/mutantes/`) e `changelog.d/`. O PR tem 0 das 150 linhas, um comportamento só, e não precisa da linha de exceção do teto.

### Há afrouxamento real?
**afrouxamento real: não.** O PR só acrescenta quatro arquivos: dois de teste, uma lista de mutantes e o fragmento do changelog. Nenhum hook, portão, regra ou asserção existente foi tocado, e guardar o defeito não o cria nem o autoriza.

### Provas
- `gh pr checks 1960` no commit revisado: suíte nas 10 partes, `bateria (python 3.14)`, verificações longas, instalação e `catraca` verdes; pendente só o check que espera o parecer.
- Mutação: o check da spec deste PR está verde, e esse passo reprova com mutante sobrevivente. A contagem não foi lida, porque o log bruto fica fora do alcance desta sessão. Localmente conferi só que o trecho de origem de cada um dos 14 mutantes aparece uma única vez no hook.
- `python3 -m unittest tests.test_corpus_transcript` na cópia de revisão: 3 testes, `OK`.

### Regras de leitura
Nomes, tamanho das funções e duplicação: conferidos; as linhas de partida são importadas dos testes dos hooks, sem cópia. Regras com ID e ADRs: sem desvio. Neutralidade: texto inventado (`R-NEUTRO`). Segurança: parecer próprio (`R-SEGURANCA`).
