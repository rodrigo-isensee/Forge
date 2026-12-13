---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-ritmo-aviso-limite
commit: b39ab03f43c9bc8deec02ee41087f38a4bc455ec
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-12
---
# Review: v049 (E1.1706, PR 1424, revalidação da volta 1)

- ci: b39ab03f43c9bc8deec02ee41087f38a4bc455ec verde

O run 49054080380 (headSha b39ab03f, completed success) passou verde em tudo: suíte 10/10, bateria (passos, python 3.14, verificações longas, suíte verde), instalação, teto de pulados, catraca (conferência) e árvore já provada. Só `bateria (espera parecer)` segue pendente, à espera deste parecer. Pelo `gh pr view 1424 --json headRefOid`, o head é b39ab03f, sem commit depois dele.

## Delta lido
`forge-check parecer delta`, intervalo b65d73de..b39ab03f, domínio de código e testes: `bin/forge-ritmo`, `tests/test_ritmo.py`, `tests/mutantes/v049-ritmo-aviso-limite-2.json` (só o `de` do M9) e `tests/mutantes/v049-ritmo-aviso-limite-3.json` (novo, M16 a M19). Fora do domínio, nada foi relido.

## Escopo conferido
- A1 da segurança: a leitura de `message.id` passou para dentro do `try` (`bin/forge-ritmo:163`). A chave de duplicata só usa o id quando ele é texto, e o `requestId` entra convertido em `str`, então a chave é sempre hasheável (`:166`). Um id em lista ou objeto vira chave por posição e é contado, sem queda. Teste: `test_id_ou_request_id_fora_de_texto_nao_derruba`, com dois subcasos (id em lista, requestId em objeto).
- A2: o `RecursionError` entrou no `except` da linha (`:164`). O JSON com aninhamento fundo é pulado. Teste: `test_aninhamento_fundo_nao_derruba`, com 200000 níveis, em subprocesso com `-I` e ambiente limpo.
- A3: quando a pasta de sessões do projeto é link, a função devolve `None` antes do `rglob` (`:149`), e a saída fica `não medido`, nunca 0. Teste: o subcaso `pasta link` de `test_uso_sem_leitura_nao_medido`. O `rmtree` por subcaso isola cada caso do link deixado pelo anterior.
- Mutantes declarados: um por linha de guarda mudada (149, 164, 166 nos dois operandos). As duas specs fora da lista do brief do autor são aceitas, como o brief manda.

## Provas locais (só o que o diff toca)
- `python3 -m unittest tests.test_ritmo`: 38 testes, OK.
- `bin/forge-mutante` foi recusado pela carga da máquina (load1/nproc 1.00, teto 0.75). Apliquei à mão o M9 (que ganhou um `de` novo) e os M16 a M19, um por vez, cada um com os testes declarados. Resultado: 5 de 5 mortos, cada `de` com uma ocorrência só, árvore limpa no fim.
- `bin/forge-mutante --cobertura --base b65d73de`: `bin/forge-ritmo:149` coberta (M16) e `:166` coberta (M9, M18).

## Achados
- A1 (recomendado) bin/forge-ritmo:166 · Mudança de semântica no refactor: antes, um id vazio ("") era tratado como ausente e recebia chave por posição. Agora entra na chave, e duas linhas com id "" e o mesmo requestId (ou nenhum) contam uma vez só. Não é dado real do Claude Code. Sugestão: `isinstance(ident, str) and ident`, com um teste.

## Parecer
Aprovado no head b39ab03f. Os três achados da segurança (A1 a A3) estão corrigidos, cada um com teste do ramo de falha e mutante morto. O resto do item não mudou desde o review aprovado no head b65d73de.
