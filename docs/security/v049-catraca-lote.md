---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-lote
commit: 1f90254f250ccf7bb35c4d11fae870bf44845b78
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049-catraca-lote (PR 1198, E1.303)

Gatilhos: controle do Forge (tests/catraca.py, arquivo protegido), regra R-CONFORMIDADE (teste afrouxado na volta).

Rodada 1 (head efd16044, reprovado pelo A1): fica no git, commit 81d942eb.

## Rodada 2 (volta, head 1f90254f)
Delta lido (`forge-check parecer delta`): `efd16044..1f90254f`, no domínio só tests/catraca.py (+6 -2) e tests/test_catraca.py (+22); o resto do intervalo são os pareceres de review, QA e a rodada 1 deste.

Achados anteriores:
- A1 (bloqueante): corrigido. tests/catraca.py:876 roda `git --attr-source=<árvore vazia> merge-tree --write-tree aprovado b` (constante `ARVORE_VAZIA`, tests/catraca.py:869): o .gitattributes da árvore de trabalho (o head no CI) não escolhe mais o driver de merge, então o conflito da base no mesmo valor dá rc 1 e recua ao aprovado. Git sem a opção (anterior a 2.40) sai com erro de uso, rc diferente de 0, e também recua ao aprovado (falha fechada). As outras fontes de atributo (`info/attributes`, `core.attributesFile`) ficam na configuração do executor do CI, fora do alcance da branch.

Teste: tests/test_catraca.py:691 reproduz a S1 (assert de duas linhas, base 1, aprovado 2, base depois 3, head 9, `tests/*.py merge=union` commitado no .gitattributes) e espera 1 violação. Discrimina: passa no head e falha (0 != 1) numa cópia descartável sem o `--attr-source`.

## Achados

## Sondas
- S1 · assert de valor em duas linhas (base 1, aprovado 2, base depois 3, head 9) e tests/*.py merge=union no .gitattributes; tests/test_catraca.py:691 no head 1f90254f e numa cópia sem --attr-source · espera: 1 violação no head, 0 sem a correção · obtido: 1 no head (OK), 0 na cópia (falha 0 != 1)

## Riscos aceitos e ferramentas
Nenhum risco aceito. Análise estática do delta e a sonda S1 rodada como o teste único dela (git 2.53, cópia descartável no scratchpad); sem suíte nem mutantes, por ordem do dono. A suíte vale pelo CI do head 1f90254f.
