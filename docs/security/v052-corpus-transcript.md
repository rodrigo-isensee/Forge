---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-corpus-transcript
commit: d8af2a595245e397e2a46e0c054a21d27fc8224c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, E900.798 (PR 1960)

Aprovado, sem achado. O diff só acrescenta quatro arquivos (o corpus, o teste, a spec de mutação e o fragmento do changelog). Nenhuma trava mudou e o corpus só traz texto inventado.

Gatilhos: nenhum (o diff não toca `hooks/`, política, regra, CI nem dependência; o teste novo exercita dois hooks).

- ci: d8af2a595245e397e2a46e0c054a21d27fc8224c verde

**afrouxamento real: não.** O diff contra a base `ec310651e` não altera nem apaga linha existente: nenhum hook, regra, teste ou spec anterior mudou, e nenhuma recusa saiu ou mudou de alcance.

## Achados

## Sondas

## Detalhe dos achados
Sem achado. O que foi conferido:

- **Dado real no repositório público:** as 15 formas de `tests/corpus/transcript-formas.json:4-18` foram lidas uma a uma. Só há nomes de campo do cliente, valores de enumeração, um id de chamada fictício e um caminho genérico de projeto. O texto das linhas vem de `tests/test_corpus_transcript.py:19` e das fixtures sintéticas que os testes dos dois hooks já tinham. A busca no diff por e-mail, UUID, endereço da web e caminho de pasta pessoal não achou nada.
- **Efeito do teste na máquina:** ele monta as linhas em pasta temporária, com a pasta pessoal também temporária (`Base`, em `tests/test_hook_segundo_plano.py`), e não lê conversa da máquina.
- **O defeito conhecido não virou exigência:** o item de `tests/corpus/transcript-formas.json:10` traz o campo `defeito`, e o cabeçalho do corpus e a descrição do teste dizem que o resultado está guardado, não aprovado. Em cópia descartável, simulei o conserto em `hooks/vigia.py` (ler o aviso na fila só com origem humana). Com o corpus de hoje, só esse item fica vermelho; com o item atualizado, os três testes passam. O corpus não está entre os arquivos protegidos da catraca, então o conserto pede, no corpus, só a troca desse item, à vista no diff.
- **A guarda que importa continua:** na mesma cópia, uma leitura larga demais (todo aviso na fila contando como fala do dono) deixa três formas vermelhas, mesmo com o item atualizado: a mensagem de outro agente e os dois términos de tarefa. O corpus barra quem, ao consertar, passasse a aceitar texto que não é do dono.

Rodei só o módulo novo: 3 testes verdes. A suíte e a mutação da spec são as do CI do head.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usei leitura do diff e dos dois hooks, busca por padrão de dado pessoal e a sonda em cópia descartável. O `gitleaks` não está no ambiente; a varredura de segredo considerada é a do CI.
