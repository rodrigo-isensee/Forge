---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-selo-desenho-existente
commit: a5468b11080230ec61a71ee5b46107d2a5d27129
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-10
escopo: incremental
---
# Review: v049 (selo do desenho existente, revalidação E1.1481)

Escopo: PR 1382, só o delta `c143b24f..a5468b11` (volta E1.1479), lido por `forge-check parecer delta docs/reviews/v049-selo-desenho-existente.md` (revalida: sim; domínio `tests/mutantes/v049-selar-desenho-existente-3.json` e `tests/test_selo_desenho_existente.py`). O `c143b24f` só trouxe a develop. As rodadas anteriores (E1.1324, head e9e60461; E1.1361, head 04a261e5) seguem valendo para o resto.

- ci: a5468b11080230ec61a71ee5b46107d2a5d27129 verde
- runs 48641408999 e 48641408989 (headSha conferido): suíte 10/10, instalação, verificações longas, passos, teto de pulados, catraca e catraca (conferência) verdes; só `bateria (espera parecer)` pendente, que espera o parecer
- mutação: não rerrodada; a oficial do head (`/root/.forge-contrib/mutante-1382.log`, rev a5468b110802) dá rc=0, 23 de 23 mortos, SDE-M21 a SDE-M24 inclusos

## Achados
- A1 (recomendado) bin/forge-check:10474 · `desenho_do_entregar` só tira os prefixos de `RAIZES_DE_BRIEF`: o Entregar com o caminho absoluto da cópia dá None e a premissa não roda. Normalizar também contra a raiz e a cópia principal (mantido da 1.ª rodada).
- A2 (recomendado) bin/forge-check:10508 · com `ids` vazio (etapa sem ID do quadro) o laço ainda lê os desenhos; sair cedo com `if not ids: return saida` depois de `cartoes_do_cobre` (mantido).

## Sondas

## Parecer
Aprovado. Delta lido, cada mutante novo troca um operando só e morre por asserção do teste citado:
- SDE-M21 (`bin/forge-check:10490`, `excedeu` → `False`): com 401 desenhos em `docs/arquitetura` e um em `docs/architecture` (lida depois, `PASTAS_DE_DESENHO` em `bin/forge-check:4979`), o mutante zera a marca na segunda pasta e o `assertEqual` de `test_pasta_alem_do_teto_avisa_mesmo_com_pasta_lida_depois` acha `[]` no lugar do aviso. O teste antigo do teto não matava esse operando, porque a pasta que excede é a última lida; o teste novo fecha a lacuna.
- SDE-M22 (`bin/forge-check:10490`, `len(nomes) > TETO_DE_DESENHOS` → `False`): sem a marca, o aviso some e o `assertEqual` de `test_pasta_alem_do_teto_avisa_e_nao_le_o_excedente` falha.
- SDE-M23 (`bin/forge-check:10512`, `_ler_regular(...)[0]` → `None`): o texto vira sempre vazio, o cartão não é achado e o `assertEqual` de `test_t1_desenho_novo_de_cartao_com_desenho_reprova` falha.
- SDE-M24 (`bin/forge-check:10512`, `""` → `None`): o desenho simbólico devolve `(None, ...)` em `_ler_regular`, o `re.search` sobre `None` levanta `TypeError` e o `premissas()` do teste o converte em `self.fail` (`tests/test_selo_desenho_existente.py:82-85`), asserção e não erro solto, em `test_t6_link_no_lugar_do_desenho_nao_e_lido`.

O teste novo segue o desenho da unidade (tmp sem git, `RAIZES_DE_BRIEF` apontada para o tmp) e afirma a lista inteira. Só teste e spec no delta; nada afrouxa (`R-CONFORMIDADE`). Commit limpo, Conventional Commits em português. A1 e A2 seguem recomendados e viram cartão depois do merge.
