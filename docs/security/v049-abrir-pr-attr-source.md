---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-abrir-pr-attr-source
commit: b49ac1fdab7e28c099b7a2a65d5ca9719d2b8929
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-10
---
# Review de segurança: v049-abrir-pr-attr-source (E1.1389, PR 1386)

Diff `261ce0da..b49ac1fd`, um commit: `conferir_conflito` em `bin/forge-abrir-pr:106-122`, dois testes em `tests/test_forge_abrir_pr.py` (`ConflitoComABase`), a spec do mutante AS1 e o fragmento do changelog. Sem workflow, dependência nem segredo. Fecha o A1/S7 dos ataques do E1.1371 (security-engineer-295).

## Gatilhos
Gatilhos: controle do Forge que decide abrir o PR (portão de conflito com a base), git que escolhe o comportamento da mescla pelo atributo da branch.

## Ataques
- **A1/S7 (o `merge=union` do `.gitattributes` da branch esconde o conflito e o PR abre sem CI): fechado.** `bin/forge-abrir-pr:112-113` roda o `merge-tree` com `--attr-source=<árvore vazia>`, a mesma receita do `juncao_limpa` (`bin/forge-check:3451`). Sonda pelo próprio `conferir_conflito` com o `fc` do head: no código de `261ce0da` a branch com `c.txt merge=union` em conflito devolve `[]` (abre o PR); no `b49ac1fd` devolve `conflito com develop: c.txt`. Teste que prende: `test_merge_union_da_branch_nao_esconde_o_conflito` (rc 1, nenhuma chamada ao `gh`); o controle `test_merge_union_sem_conflito_abre_o_rascunho` mostra que a opção não inventa conflito. Mutação oficial (`/root/.forge-contrib/mutante-1386.log`, rev `b49ac1fdab7e`): `AS1 · morreu · bin/forge-abrir-pr:113`.
- **S8 (repositório sha256): vale.** A árvore vazia vem de `git hash-object -t tree /dev/null` na própria raiz (`:112`), não do literal sha1; em repositório `--object-format=sha256` a mesma sonda devolve `conflito com develop: c.txt` com `union`, sem atributo e com driver da config. O `OID` (`:52`) aceita 40 e 64 hex.
- **Driver de merge da config escolhido pelo atributo da branch:** com `c.txt merge=x` e `merge.x.driver` que cria uma marca, a sonda dá conflito e a marca não aparece, em sha1 e sha256 (atributo ignorado pela árvore vazia; o driver da config segue zerado para `false` pelo `fc.git`). Com o `--attr-source` no 1.º argumento, o `fc.git` lê e zera os filtros (o subcomando deixa de casar com `GIT_SEM_FILTRO`), o que é o lado seguro.
- **Falha fechada:** `--attr-source=` vazio (se o `hash-object` falhasse) faz o git sair 128 com `bad --attr-source` assim que a mescla consulta atributo (sondado), o que cai no ramo `não consegui provar` (`:117-118`), falta sem afirmar conflito. Mescla sem arquivo a juntar não consulta atributo e sai 0, que é o resultado certo.
- **Resíduo conhecido (C5 dos ataques, informativo):** `.git/info/attributes` com `merge=union` continua escondendo o conflito (sondado: `[]` em sha1 e sha256); o git não tem opção que o ignore, só o autor da própria cópia o grava e o GitHub não o lê (o PR fica CONFLICTING e o CI não roda). Igual ao `juncao_limpa`; fora do alcance deste item.

Rodei `tests.test_forge_abrir_pr.ConflitoComABase` no head: 10 testes OK.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte: CI do b49ac1fd todo verde (suíte 1-10, bateria, catraca, instalação, teto de pulados; os pulados são os jobs de push na develop).
- ci: b49ac1fdab7e28c099b7a2a65d5ca9719d2b8929 verde

Ferramentas: leitura estática do diff, sondas em repositórios descartáveis (git 2.53.0) e unittest local da classe. Sem varredura de segredo nem de dependência: o diff não traz segredo, dependência nem workflow.
