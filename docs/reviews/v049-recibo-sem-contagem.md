---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-recibo-sem-contagem
commit: 4cdfaebdec9f16a76184bc5aa0f905c91e320899
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-08
---
# Review: v049 (E1.1057, PR 1339, defeito do hook recibo com "sem contagem")

- ci: 4cdfaebdec9f16a76184bc5aa0f905c91e320899 verde

## Escopo lido
Diff `0320e61a..4cdfaebd`: `hooks/recibo.py` (N = `\d+|sem contagem` no `LINHA` e no `DO_CONTADOR`), `tests/test_hook_recibo.py` (5 testes com projeto novo e o `bin/forge-contador` real), `tests/mutantes/v049-recibo-sem-contagem.json` (2 mutantes), `bin/forge-testes` (uma linha do MAPA) e o fragmento do changelog.

## Não afrouxa
- A comparação da fala final continua exata (`hooks/recibo.py:118`, `!=` contra a linha montada da saída do contador); o `N` só entra no grupo capturado, então a linha esperada traz `sem contagem` só quando o contador o diz.
- Linha inventada no lugar de `sem contagem` volta: `test_projeto_novo_numero_inventado_no_lugar_de_sem_contagem_volta` cobre `0 de 20`, `7 de 20`, `de 21` e versão trocada; com o quadro vazio, o atalho de `SEM_CARTOES` (`:113-115`) exige o prefixo da esperada, que um número no lugar de `sem contagem` não tem.
- Caso comum igual: `test_caso_comum_com_n_nao_aceita_sem_contagem` prova que, com o contador dando N, a fala com `sem contagem` volta (quadro com e sem cartões).
- O `LINHA.match` do recibo do turno (`:109`) é só de forma e já aceitava qualquer N; aceitar também `sem contagem` não abre classe nova.

## Linha fora da lista do brief (`bin/forge-testes:232`)
Justificada: os testes novos rodam o `bin/forge-contador` real, e sem a linha uma mudança nele não levaria o `test_hook_recibo` na rodada dirigida. Sonda: com o `bin/forge-testes` da base, `--listar bin/forge-contador` sai sem `test_hook_recibo`; no head, com ele. Efeito colateral: a rodada local deste PR vira suíte completa (o script do mapa mudou), o que o CI já faz.

## Verificação
- `FORGE_SUITE_PROCS=1 python3 -m unittest tests.test_hook_recibo`: 58 testes, OK.
- `FORGE_SUITE_PROCS=1 python3 -m unittest tests.test_testes_tocados`: 219 testes, OK (1 pulado).
- `bin/forge-mutante tests/mutantes/v049-recibo-sem-contagem.json`: os dois morreram (o de `hooks/recibo.py:26`, `DO_CONTADOR` sem `sem contagem`; o de `:25`, `LINHA` sem `sem contagem`).
- `gh pr checks 1339` no head: todos verdes, fora `bateria (espera parecer)`.

## Parecer
Aprovado. Conserto mínimo e exato do defeito, sem afrouxar a trava do hook; guardas com mutante e teste de ramo de falha; a linha do mapa é dependência real do teste novo.
