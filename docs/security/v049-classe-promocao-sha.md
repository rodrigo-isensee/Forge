---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-classe-promocao-sha
commit: 04e2250080a13739f1a8f487e3567e834032264f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049 (CLASSE-PROMOCAO-POR-SHA, PR 1308, E1.910)

Gatilhos: controle do Forge (decisão que dispensa a conferência do head numa promoção).

Escopo lido: `git diff d288abf3...04e22500` (bin/forge-check, tests/test_promocao_por_marca.py, tests/mutantes/v049-classe-promocao-sha.json, o mutante realinhado de tests/mutantes/lote-l08-e7b.json, fragmento do changelog).

## Achados

## Sondas

## Detalhe dos achados
Sem achado. A pergunta do brief (abre promoção falsa?) tem resposta não:
- bin/forge-check:1884-1886: a base só escolhe a tupla de integrações anteriores (`develop` ou `develop, homolog`), constantes; o valor dela nunca chega ao git (só `refs/remotes/origin/<constante>`). A exigência do head ser a ponta da integração anterior (`ponta_da_integracao`, bin/forge-check:1899) não mudou. Trocar a forma da base (prefixo) não dá a uma branch de trabalho nada que o nome nu já não desse.
- `BASE_SEM_PREFIXO` (bin/forge-check:1296) é ancorado e tira um prefixo só: `origin/refs/heads/main`, `refs/remotes/upstream/main`, `main` com quebra de linha e afins seguem fora do dicionário, logo item.
- Único chamador (bin/forge-check:1825, `pr_da_cli`) já passa o nome validado em `BASES_DO_FLUXO` (bin/forge-check:1815-1817): a saída do `forge-check pr` não muda.
- Ataques 1 a 6 do cartão B2 cobertos em tests/test_promocao_por_marca.py:87-104 (prefixos viram promoção só com o head na ponta da develop; sha de 40, `None`, vazia, `develop`, `origin/develop`, outro nome, `-homolog` e `--upload-pack=x` seguem item, e o espião confirma que nenhuma opção chega ao git; branch de trabalho com `origin/main` e `refs/remotes/origin/homolog` segue item).
- Rodados um por vez (FORGE_SUITE_PROCS=1), verdes: o teste novo, `test_branch_mesclada_na_develop_nao_vira_promocao` e `ConferenciaPresaAoHead.test_promocao_nao_cobra_a_conferencia_e_branch_de_trabalho_segue_cobrada`. Os mutantes de tests/mutantes/v049-classe-promocao-sha.json (bin/forge-check:1884 sem o `or ""`; bin/forge-check:1885 decidindo pela base crua) e o realinhado de tests/mutantes/lote-l08-e7b.json (bin/forge-check:1885, base desconhecida caindo em `develop`) morreram.

CI do head 04e22500: suíte 10/10, bateria (python 3.14, verificações longas, pareceres, passos), instalação e teto de pulados verdes; `bateria (espera parecer)` e `catraca (espera rótulo)` aguardam este parecer e o rótulo do dono; o `catraca` vermelho é da rodada 47931900503 (texto do PR), superada pela 47934403322 com `catraca (conferência)` verde.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão estática e testes locais; nenhuma ferramenta externa necessária para este delta.
