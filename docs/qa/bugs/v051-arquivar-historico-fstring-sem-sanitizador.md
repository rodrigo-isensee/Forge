# FECHADO no head eafbbf2c: `cmd_arquivar_historico` interpola `arq.stem`, `arq.name` e `destino.name` crus em f-string e derruba a guarda `SaidaSanitizada`

- Severidade: alta (o head 837237bd deixa a `bateria` vermelha: `suíte (python 3.12, parte 3/10)`; o merge exige tudo verde)
- Responsável sugerido: autor da entrega (`bin/forge-check`, linhas 9552, 9566 e 9571)
- Ambiente: head 837237bd, python 3.14 local e CI python 3.12 (run 48817690912, job 150098030746)

## Passos
1. Na cópia do head: `cd tests && python3 -m unittest test_forge.SaidaSanitizada.test_todo_valor_de_caminho_numa_fstring_passa_pelo_sanitizador`.

## Esperado
Passa (na base da7ae52b passa): todo valor de caminho numa f-string passa por `caminho_impresso`, `nome_seguro` ou `sem_controle`.

## Obtido
FAILED, `interpolação crua de caminho`, em 3 f-strings de `cmd_arquivar_historico`: 9552 (`{arq.stem}`, `{arq.name}` no corpo do arquivo), 9566 (`{destino.name}` na referência gravada no pedido) e 9571 (`{destino.name}` na saída). O mesmo erro saiu no CI.

## Evidência
Saída local e log do job 150098030746. O id do pedido é limitado por `ID_DE_PEDIDO`, então o risco real é baixo; o defeito é a guarda do repositório vermelha. Correção: envolver os três valores em `caminho_impresso(...)`, como `arquivar_etapas_fechadas` já faz.

## Fechamento
Resolvido no head eafbbf2c (caminho_impresso nas três f-strings): test_forge.SaidaSanitizada e test_arquivar_historico passam (24 testes, OK local).
