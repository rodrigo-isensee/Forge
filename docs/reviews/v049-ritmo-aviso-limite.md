---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-ritmo-aviso-limite
commit: b65d73de95be5d3ea6f9021f83b175c73ac969ff
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-12
---
# Review: v049 (E1.1697, PR 1424, E1.1696)

- ci: b65d73de95be5d3ea6f9021f83b175c73ac969ff verde

O run 49050222805 (headSha b65d73de, conclusion success) teve verdes a suíte 10/10, a bateria (passos, python 3.14, verificações longas, suíte verde), a instalação, o teto de pulados, a catraca (conferência) e a árvore já provada. Ficou pendente só `bateria (espera parecer)`, que espera este parecer. O head do PR é b65d73de, sem commit depois dele.

## Escopo conferido
- Item SUG-AVISO-LIMITE-DA-CONTA, parte 1: `bin/forge-ritmo`, 56 linhas de código (H1) e um comportamento. `forge ritmo` sem valor imprime `limite da conta: N% de L` e avisa a partir de 80%. O modo que grava o ritmo não mudou, e `test_modo_que_grava_o_ritmo_fica_igual` afirma a saída exata e o config gravado.
- `limite_conta` não tem valor padrão (`bin/forge-ritmo:172-176`). Quando ele falta ou é inválido, a saída é `não medido` com o motivo. Texto, 0, negativo, booleano, fração e `null` são recusados por `inteiro_positivo` (o `bool` é excluído antes do `int`).
- Sem uso lido, a saída é `não medido`, nunca 0: `uso_da_janela` devolve `None` quando nenhuma mensagem é lida (`:167`), e `:178` trata esse caso. `test_uso_sem_leitura_nao_medido` cobre a pasta ausente, a mensagem fora da janela, o arquivo velho e o link, e afirma que a saída não traz `0%`.
- A janela de 5 h é fixa e a leitura cobre só as sessões do projeto, pela decisão técnica do Jarvis de 2026-12-12 22:17. A diferença para o uso real da conta está na descrição do PR, em "O que não foi verificado" e no critério de reversão, como a decisão pede.
- Leitura só do disco local, sem rede (R-CUSTO). O arquivo com mtime anterior à janela não é aberto, e o link não é seguido. O timestamp sem fuso cai no `TypeError` dentro do `try` e a linha é pulada, sem traceback.
- A duplicata de streaming (mesmo `message.id` e `requestId`) conta uma vez, e a mensagem sem id ganha uma chave única por posição. A conta de 80% usa só inteiros (`uso * 100 >= 80 * limite`), e a porcentagem mostrada é truncada, coerente com o limiar: 79,x% não avisa.
- As duas specs de mutantes fora da lista do brief do autor são aceitas, como o brief manda (lacuna conhecida da conferência). O fragmento está em `changelog.d/v049-ritmo-aviso-limite.md`.
- Regras de leitura do `praticas.md` que alcançam o diff: nomes, funções pequenas e sem duplicação; o código segue as regras com ID (R-CUSTO, R-NEUTRO: nada de projeto). Quanto à segurança, só há leitura de arquivos do próprio usuário, sem comando montado; o parecer é do `security-engineer`.

## Provas locais (só o que o diff toca)
- `python3 -m unittest tests.test_ritmo`: 36 testes, OK.
- `bin/forge-mutante` recusou pela carga da máquina (load1/nproc 1.00 no teto 0.75). Por isso, apliquei à mão os 15 mutantes das duas specs, um por vez, cada um com os testes declarados: 15 de 15 mortos, cada trecho `de` com uma ocorrência só, árvore limpa no fim.
- `bin/forge-mutante --cobertura --base 71c98e28`: 11 linhas de guarda (`bin/forge-ritmo:141, 151, 159, 162, 163, 164, 167, 173, 175, 178, 181`), todas `coberta`.

## Sondas

## Parecer
Aprovado no head b65d73de. O item faz o que o cartão pede: o limite é declarado pelo dono e não tem padrão, `não medido` vale para todo caso sem dado e nunca aparece 0, o aviso começa em 80% inclusive, e a janela e a fonte seguem a decisão técnica gravada. Cada operando das guardas tem mutante morto e teste do ramo de falha.
