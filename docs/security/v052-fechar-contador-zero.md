---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-contador-zero
commit: 8e4f949e3ce2af6ce34d9d1ae87737cbaa6dfe52
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052 (E900.110, PR 1748, contador de config com zero à esquerda no forge-fechar), 1.ª rodada

- ci: 8e4f949e3ce2af6ce34d9d1ae87737cbaa6dfe52 verde

afrouxamento real: não. A regra nova aceita um subconjunto da antiga: nenhum valor antes recusado passa agora.

## Gatilhos
Gatilhos: controle que analisa entrada (conferência de número antes da aritmética), git fora do sandbox (GIT-NEUTRO, `GIT_CONFIG_COUNT`).

## Achados

## Sondas

## Detalhe dos achados
Sem achado. Lido: o diff contra a base f6eebbd4 e o `bin/forge-fechar` da linha 150 à 289 (as funções que usam o contador e a guarda).

1. **Recusa antes de qualquer git: sim.** Entre o começo do código (`bin/forge-fechar:150`) e a guarda (`:289`) só há definição de função e atribuição de constante; nenhum git roda nesse trecho. O teste `test_contador_herdado_com_zero_a_esquerda_para_antes_de_todo_git` usa um git falso que registra cada chamada e prova código 1, a mensagem do contador e registro ausente para `010`, `077`, `08`, `00`, `01`, `000`, `0010` e `1000`. O mesmo registro aparece preenchido no teste dos valores legítimos, então a ausência é prova.
2. **O que funcionava segue igual: sim.** Ausente, vazio, `0`, `1`, `10` e `100` passam, com as chaves herdadas inteiras e as do script depois delas (`test_contador_herdado_na_forma_leva_as_chaves_herdadas_e_as_do_script`). Comparei as duas regras isoladas nos 1110 textos de 1 a 3 dígitos: a nova recusa a mais exatamente os 110 com zero à esquerda, não aceita nada a mais e aceita só a forma canônica de 0 a 999. O resultado é o mesmo em `C`, `C.UTF-8` e `en_US.UTF-8`. Nenhum dos 110 funcionava direito antes: o valor cru entra no nome da primeira chave do script (`:233`), e o git não lê nome de chave com zero à esquerda. O `scripts/configurar-ambiente-local.sh:25` grava `3`, e não achei no repositório quem gere zero à esquerda.
3. **Outras formas seguem recusadas.** Sinal, espaço, tabulação, quebra de linha antes ou depois, base numérica, sublinhado, nome de variável, substituição de comando, mais de 3 dígitos e dígito de outra escrita: recusados nas duas regras.
4. **As duas specs antigas seguem provando a guarda delas: sim.** Em `tests/mutantes/v048-fechar-git-neutro.json` só mudou o texto da linha citada; a troca continua sendo a parada por um comando nulo. Em `tests/mutantes/v049-fechar-faixas-locale.json` a troca continua sendo a lista explícita de dígitos pela faixa do locale, agora nos dois trechos da regra. Os testes declarados são os mesmos. A spec nova cobre a volta à regra antiga e a recusa indevida do `0`. As três pernas de mutação do CI passaram neste head.

Provas: os 4 testes do contador em `tests/test_fechar_git_neutro.py` rodados aqui, verdes; suíte (10 partes), teto de pulados, instalação, catraca e mutação pelo CI do head, verdes.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usados: leitura do diff, comparação das duas expressões em script próprio de rascunho, leitura de config do git com o contador em `00` e `01`, testes do diff e os checks do PR. O `forge-fechar` não foi rodado fora do ambiente temporário dos testes.
