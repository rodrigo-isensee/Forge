---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-lote
commit: efd16044c6351be6260d7cb6911e6d0815375d09
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049-catraca-lote (PR 1198, E1.303)

Gatilhos: controle do Forge (tests/catraca.py, arquivo protegido), regra R-CONFORMIDADE (teste afrouxado na volta).

Escopo lido: diff `b70f9d18..efd16044` (tests/catraca.py, tests/test_catraca.py, tests/mutantes/v049-catraca-lote.json, changelog.d); `efd16044..65379226` só traz os pareceres de review e QA. CI do head 65379226 verde, exceto `bateria (espera parecer)`, que espera este parecer.

O que está certo: o recuo ao mais estrito vale para conflito (rc 1) e erro do git (rc > 1, git antigo sem `--write-tree`, históricos sem base comum): todos caem em `aprovado` (tests/catraca.py:873). A árvore mesclada sai só de `aprovado` e de `b`, então o que a branch muda depois da aprovação não entra nela pelo conteúdo; árvore vazia ou inválida faz o `git diff` de `alterados` levantar `ErroDeDiff` (falha fechada). A troca do I-261 (tests/catraca.py:2641) só muda o texto da espera: o rótulo anterior ao head continua sem liberar nada, e `created_at` vem do servidor. Nenhuma regra com ID afrouxa.

## Achados
- A1 (bloqueante) tests/catraca.py:872 · o `git merge-tree` lê o .gitattributes da árvore de trabalho (o head da branch no CI): com `merge=union` posto depois da aprovação, o conflito da base no mesmo valor não recua e a árvore mesclada fica ilegível, e a troca do valor esperado passa sem violação (S1)

## Sondas
- S1 · assert de valor em duas linhas (base 1, aprovado 2, base depois 3, head 9) e tests/*.py merge=union no .gitattributes da árvore; regra_testes_afrouxados(raiz, b, h, aprov) · espera: 1 violação (recuo ao aprovado) · obtido: 0 violações

## Detalhe dos achados
**A1.** Evidência: tests/catraca.py:872 chama `git merge-tree --write-tree aprovado b` sem fixar a fonte dos atributos; o git aplica o driver de merge do .gitattributes da árvore de trabalho, que no CI é o checkout do head. Sondas locais (git 2.53): sem atributo, `merge-tree` dá rc 1 e a função recua ao aprovado; com `merge=union` só na árvore de trabalho, rc 0 e o arquivo mesclado junta as duas linhas (`2)` e `3)`), o que quebra a sintaxe do assert de duas linhas; `_arvore_do_modulo` trata o módulo como ilegível (`ILEGIVEL`, tests/catraca.py:624) e ele some da comparação. Caminho de ataque: o autor da branch, depois da aprovação, acrescenta uma linha ao .gitattributes (arquivo que a catraca não protege) e troca o valor esperado de um teste cujo valor a base também mudou no mesmo trecho; a volta, que antes media contra o aprovado cru, deixa a troca passar com o CI verde. Exige mudança concorrente da base no mesmo trecho, então a probabilidade é baixa, mas a superfície é nova deste delta e o controle falha aberto. Severidade: média. Correção mínima: fixar a fonte dos atributos na árvore vazia, `git(raiz, "--attr-source=4b825dc642cb6eb9a060e54bf8d69288fbee4904", "merge-tree", "--write-tree", aprovado, b)` (git sem a opção dá erro e recua ao aprovado; conferido na sonda: com a opção, rc 1 e recuo), e um teste em tests/test_catraca.py com o .gitattributes `merge=union` na árvore que espera a violação. Opcional e mais forte: se algum módulo lido da árvore mesclada for ilegível, recuar ao aprovado. Esforço: P. Dono: o autor do PR 1198 (tech-lead).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Análise estática do diff e duas sondas locais em repositório descartável (só biblioteca padrão e git); sem suíte nem mutantes, por ordem do dono. A suíte vale pelo CI do head 65379226.
