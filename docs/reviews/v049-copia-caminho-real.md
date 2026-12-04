---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-caminho-real
commit: 25b2518a131a3ab03f3cded25b2481ea3713af25
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049 (PR 1168, FORGE-COPIA-CAMINHO-REAL, entrega E1.98)

Revalidação no head 25b2518a (E1.126), instância diferente do autor e da 1.ª rodada. Li só o delta: `forge-check parecer delta docs/reviews/v049-copia-caminho-real.md` (101f5f70...25b2518a, `revalida: sim`), o commit 25b2518a (bin/forge-copia, tests/test_forge_copia.py, as specs `v049-copia-caminho-real.json` e `-2.json`, o fragmento changelog.d). O A1 da segurança (reflog) e o A1 do QA (ignorado) são dos pareceres deles e não os revalido aqui.

- ci: 25b2518a131a3ab03f3cded25b2481ea3713af25 verde

## O que conferi
- CI do head 25b2518a (run 47268225294, headSha 25b2518a, conclusion success): suíte 1 a 10, instalação, bateria (python 3.14, passos, verificações longas), teto de pulados, árvore já provada, catraca (conferência), todos verdes. Pendente só `bateria (espera parecer)`, que espera os pareceres. Não rerrodei a suíte.
- A1 da 1.ª rodada (clone de item em --detach): resolvido. `fora_do_fechamento` (bin/forge-copia:332-335) recusa o clone com branch local fora da padrão do `origin/HEAD`. O `--d2` (que o forge-fechar também usa como "clone da develop", bin/forge-fechar:2058) tem só a branch padrão local, e sai. Sem `origin/HEAD`, `padrao` vira `refs/heads/` e qualquer branch local segura a cópia: o erro cai do lado seguro. A sonda S1 da 1.ª rodada virou o teste `test_clone_de_item_em_detach_com_pr_aberto_fica` (rc=2, "clone de item fica"), e o M10 o mata.
- A2 da 1.ª rodada (origin cru): resolvido com `url_normal` (bin/forge-copia:317), igual ao do forge-fechar (barra final, depois `.git` final). O teste `test_clone_em_detach_com_origin_escrito_de_outro_jeito_e_apagado` trava o caso, e o M13 o mata. O M3 foi realinhado à linha nova.
- Testes afetados, à mão no 25b2518a: `python3 -m unittest tests.test_forge_copia.Limpar`, 39 testes, OK.
- Mutantes (`bin/forge-mutante --processos 1`, carga abaixo de 8): `-2.json` M9 a M13 mortos; `v049-copia-caminho-real.json --ids M1,M3` mortos (os dois realinhados).
- Tamanho (H1): 24 linhas mudadas no bin nesta volta, mais as 35 da 1.ª: abaixo do teto, um comportamento só.
- Regras de leitura do `praticas.md` que o diff alcança: `url_normal` é curta, com nome claro e a referência ao forge-fechar; a guarda nova tem comentário de motivo e mensagem própria. Uma guarda por linha, um mutante por linha (M10 a M13).

## Parecer
Aprovado no head 25b2518a. Os dois achados da 1.ª rodada (A1 bloqueante e A2 recomendado) foram corrigidos, com teste do ramo de falha e mutante morto em cada guarda nova. O CI do head está verde.
