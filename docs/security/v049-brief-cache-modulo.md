---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-brief-cache-modulo
commit: a03a784ed1fad14184a17b6db07f05414e86262a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-11
---
# Review de segurança: v049 (BRIEF-GERAR-LENTO PR-A, cache do gerador de briefs, PR 1408, E1.1573)

Gatilhos: controle do Forge (`bin/forge_check_brief_cache.py`, módulo novo do `brief gerar`, ainda sem chamador).

- ci: a03a784ed1fad14184a17b6db07f05414e86262a verde
- CI do head (`gh pr checks 1408`): suíte 10/10, bateria (pareceres, passos, verificações longas, suíte verde), instalação, teto de pulados, catraca e catraca conferência verdes; pendente só "bateria (espera parecer)", que espera este parecer.
- rodado aqui: `tests.test_brief_cache_modulo` (19 OK) e as sondas S1 a S4 abaixo, importando o módulo do head num diretório temporário (biblioteca padrão, sem rede).

## Leitura
- Diff `e6738ce2...a03a784e`: `bin/forge_check_brief_cache.py` (novo, 73 linhas), o teste, a spec de mutantes, o fragmento do changelog e uma linha do índice. Nenhum chamador em `bin/` (o PR-B o liga): nada muda no comportamento do `forge-check` neste PR.
- Sem `subprocess`, `eval`, `open`, escrita em disco nem variável de ambiente; só `os.scandir`, `os.path.realpath` e `hashlib`.

Foco do brief:
- **Memo que vaza entre chamadas:** o único estado é `Contexto._memo`, de instância (`:20-21`); no nível do módulo só a regex compilada (`:13`). Teste `test_dois_contextos_nao_dividem_o_memo`. Exceção em `calcular` não grava entrada (`:24-25`).
- **Chave do pedido:** `(realpath, sha256 dos bytes)` (`:34`); conteúdo diferente dá chave diferente e o link cai no arquivo real (testes `ChaveDoPedido`, mutante M2). Cache velho só seria servido se o chamador calcular a partir de bytes diferentes dos que deram a chave (PR-B, abaixo).
- **Link e nome fora da forma em `briefs_das_raizes`:** `docs` ou `docs/briefs` que é link pula a raiz (`:43-45`); entrada que é link (inclusive pendurado) ou pasta fica de fora por `is_file(follow_symlinks=False)` (`:49`); o nome segue a forma do `BRIEF_SELADO` do `forge-check` (`bin/forge-check:11640`), com classes ASCII explícitas e `fullmatch` (S1: nome com quebra de linha, dígito não ASCII e `.MD` ficam de fora). Mutantes M3 a M5.
- **Cache velho servido como novo (`conferidas_desde`):** começo do Histórico diferente devolve None e recalcula tudo (`:59-60`); linha nova que `muda` recalcula (`:71`); erro em `conferidas` propaga (falha fechada). Mutantes M7 a M9.

## Achados

## Sondas

## Detalhe dos achados
Sem achado neste PR. Sondas (todas de comportamento esperado, nenhuma prova bloqueante):
- S1 raízes `[rl, r, inexistente]` (`rl` link para `r`; em `r/docs/briefs`: `ok.md`, `a.md\n`, `١.md`, `x.MD`, link para fora, link pendurado, link físico `duro.md` para fora): obtido `duro.md` e `ok.md`, duas vezes (uma por raiz).
- S2 `linhas_novas([], ["a"])` dá `["a"]`; `linhas_novas(["a"], [])` dá None.
- S3 `conferidas_desde` com começo diferente e `muda` sempre falso: recalcula e devolve `{E1}`.
- S4 valor mutável devolvido por `Contexto.obter` e alterado pelo chamador: a próxima leitura na mesma chamada vê a alteração.

Requisitos para o PR-B (o chamador), a conferir no parecer dele, sem efeito neste PR:
1. `Contexto.obter(chave_do_pedido(caminho, dados), calcular)`: `calcular` deriva só de `dados`, nunca de uma releitura do arquivo (senão a chave e o valor divergem). Valor guardado imutável ou não alterado pelo chamador (S4).
2. `muda(linha)` cobre toda linha que o `etapas_conferidas` lê para conferir uma etapa (de preferência a mesma regex); um predicado mais estreito serve o conjunto velho no instante da gravação (K-166).
3. Raízes que resolvem para o mesmo caminho real dão os briefs repetidos (S1); o código atual (`bin/forge-check:1926`) também não deduplica: o PR-B usa conjunto ou deduplica as raízes.
4. Brief que é link fica invisível na listagem; se o PR-B escolher nome novo de brief a partir dela, a gravação não segue link (criação exclusiva), para não escrever fora da raiz por cima de um link de mesmo nome.
5. Link físico para fora passa (S1, `duro.md`), como no `glob` atual; sem ganho para quem já escreve em `docs/briefs/`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, os testes novos e sondas em Python da biblioteca padrão. Varredor de segredos, SAST e auditoria de dependências ausentes no PATH (não instalados); o diff não toca dependência, workflow nem segredo.
