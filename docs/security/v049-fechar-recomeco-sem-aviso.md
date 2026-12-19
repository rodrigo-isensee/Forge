---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-recomeco-sem-aviso
commit: 020d558b86748114f3062d19b153866dc1986fc0
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-18
---
# Review de segurança: v049, PR 1594 (E1.2865, 1ª rodada)

Diff inteiro `573b5309..020d558b` (contra a develop): `bin/forge-fechar` (+19/-3), o fragmento do changelog, `tests/test_fechar_recomeco_aviso.py` e a spec de mutantes. Nada em `hooks/`, `.github/`, `docs/regras/` nem `tests/config.json`.

Gatilhos: controle de portão (`bin/forge-fechar`, sensível da catraca: o passo 1 confere os pareceres antes do merge).

- ci: 020d558b86748114f3062d19b153866dc1986fc0 verde

`gh pr checks 1594` no head: todos concluídos e verdes (bateria, catraca, instalação, mutação, as 10 partes da suíte, teto de pulados), fora `bateria (espera parecer)`, que espera este parecer.

## Afrouxamento
afrouxamento real: não. O código de saída do `forge-check pr` sai do `wait` do `em_fundo` (`bin/forge-fechar:679-684`) para `rc_p1` (`:2585`), antes do filtro e sem passar por ele. As violações vão pelo stdout (`saida_p1`, `:2586-2589`) e não passam pelo filtro. Com `rc_p1 != 0`, o `die` de `:2592` continua lá. O filtro só existe com `--trazida` (`:2583`). Fora do recomeço, o `erro_em_fundo` vazio do prefixo na `:2585` sobrepõe um eventual valor do ambiente, e o stderr passa como antes. O aviso filtrado (`bin/forge-check:2639-2643`) só vai ao stderr no modo `adiar`. Sem `adiar`, ele é violação no stdout e não é tocado.

## O que li e rodei
- `tests.test_fechar_recomeco_aviso` no head: 3 testes, OK.
- Sondas no scratchpad, sem versionar, sobre o ambiente de `test_fechar.AmbienteFechar` e um `forge-check` falso que no recomeço sai com rc 1, uma violação no stdout e uma recusa no stderr:
  - recusa no recomeço: o fechar sai com rc 1 e mostra a recusa do stderr, a violação e `parou no passo 1`;
  - rc 3 do pr: o fechar sai com rc 1 pelo `die` (como antes);
  - linha do stderr com o trecho do aviso no meio de outro texto: some inteira (o padrão casa em qualquer ponto da linha);
  - stderr com um byte NUL: a busca de linhas responde `binary file matches` e some todo o stderr do recomeço, a recusa inclusive; rc 1 e o `die` ficam (A1);
  - `erro_em_fundo` no ambiente, com recomeço: o `em_fundo` da `:1511` para com `saida_em_fundo: unbound variable`, rc 1, e nada roda (A2).
- O arquivo temporário do stderr fica para trás se um sinal cortar o passo 1, como o `saida_p1` de antes. Não guarda segredo, só avisos do `forge-check`.

## Achados
- A1 (recomendado) bin/forge-fechar:2569 · Busca sem -a: um NUL no stderr do pr vira "binary file matches" e some todo o texto do recomeço, a recusa inclusive (rc e o die ficam). O padrão casa em qualquer ponto da linha. Use -a nas 2 buscas (:2569 e :2570), ancore no prefixo `aviso: ` e teste a recusa no recomeço.
- A2 (recomendado) bin/forge-fechar:679 · não explorável: um erro_em_fundo herdado do ambiente chega ao em_fundo do recomeço (:1511) e para com unbound variable em saida_em_fundo, rc 1, sem rodar nada (falha fechada). Faça os dois nascerem vazios na :216, como pede a R2 do lote a.

## Sondas

## Detalhe dos achados
- A1: evidência `bin/forge-fechar:2569-2570`. Caminho: um texto vindo do repositório que o `forge-check` cite no stderr com um NUL (ou, num locale UTF-8, um byte inválido) esconde, só no recomeço, a explicação da recusa e os outros avisos. O portão continua barrando: o rc e o `die` ficam. Severidade baixa. Correção mínima: `-a` nas duas buscas, o padrão preso ao início da linha (`aviso: ` + caminho + o trecho) e um teste com rc != 0 no recomeço que confira a recusa no stderr. Esforço P. Dono: o autor do PR. É recomendado de segurança: volta e é corrigido antes do merge.
- A2: evidência `bin/forge-fechar:216` e `:679`. Não há caminho de ataque: quem controla o ambiente de quem roda o fechar já controla o fechar, e o resultado é uma parada. Severidade informativa. Correção mínima: `saida_em_fundo=""` e `erro_em_fundo=""` na lista da `:216`. Esforço P. Dono: o autor do PR.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Varri as linhas acrescentadas atrás das formas de segredo (token de forja, chave de nuvem, chave privada, token de chat, chave de API, senha): nenhuma ocorrência. O varredor de segredos não está no PATH desta estação (lacuna registrada). Não fiz varredura de dependências nem de workflow: o diff não traz nenhum dos dois.
