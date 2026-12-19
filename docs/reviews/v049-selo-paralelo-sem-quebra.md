---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-selo-paralelo-sem-quebra
commit: 6e35ef406ef7169e304394faa7556d63490a67fb
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-19
---
# Review: v049 (selo em paralelo sem quebra, revalidação do merge da develop, E1.2964)

Escopo: PR 1581, terceira rodada. Revalido só o delta desde o parecer anterior, que revisou c158e0f1. Li `forge-check parecer delta docs/reviews/v049-selo-paralelo-sem-quebra.md --base develop`, intervalo c158e0f1..6e35ef40 sem o que veio da base. No domínio: `bin/forge-testes`, `tests/apoio_volta_unica.py` e `tests/provas/v0479-corpus-custo.md`. O único commit novo é o merge 6e35ef40 (origin/develop 9808fb46). Os dois conflitos foram resolvidos à mão, e o `git show --remerge-diff` mostra só esses dois arquivos.

- ci: 6e35ef406ef7169e304394faa7556d63490a67fb verde
- run 50520523366 (CI, pull_request, headSha 6e35ef40, conclusion success): suíte 10/10, instalação, passos, verificações longas, python 3.14, árvore provada e a mutação das sete specs do diff, todos verdes
- à mão: `python3 -m unittest tests.test_hooks_volta_corpus tests.test_hooks_volta_lancador` no 6e35ef40 deu rc 0, com 57 testes. É a medida do corpus com o teto novo.

afrouxamento real: sim. É o mesmo afrouxamento das rodadas anteriores: R-BRIEF, corte M16, DECISÃO DO DONO de 16/12 10:17, opção D. O merge não afrouxa nada a mais, porque o delta não muda nenhum comportamento.

tamanho: o delta não acrescenta código do item. `bin/forge-testes` contra a develop tem só a linha `test_selo_paralelo` da entrega, já contada. A união com `test_jarvis_forge_gh_token`, `test_forge_copia_worktree_link`, `test_forge_copia_limpar_worktree` e `test_decisao_a_mao_recusada` veio da develop sem conflito.

## Achados
- A3 (recomendado) docs/regras/R-BRIEF.md:16 · segue da 1.ª rodada sem mudança: o texto da regra não diz que o selo completa o Fora gerado com a etapa nova de outro papel; a exceção decidida pelo dono deve entrar na fonte da regra (cabe ao Jarvis, vira cartão).

## Parecer
Aprovado. O que conferi no delta:
- `tests/apoio_volta_unica.py`: o teto `interpretador` soma os dois lados. São 7180061 da develop (DECISAO-A-MAO-RECUSADA-NA-HORA com a volta E1.2757) mais os 1659 do selo, medidos no CI (run 50185583704), o que dá 7181720. A conta fecha: +31554 sobre 7150166 é +0,441%, dentro da alçada de +0,5% para o custo dos hooks. Subprocessos e execuções não mudam (6816 e 557). O comentário cita a prova pelo nome da seção.
- `tests/provas/v0479-corpus-custo.md`: as duas seções estão inteiras e em ordem de chegada, primeiro DECISAO-A-MAO-RECUSADA-NA-HORA e depois SELO-PARALELO-SEM-QUEBRA. A linha do merge registra o mesmo +1659 no Python 3.14 local (7207950 para 7209609). O CI verde no 3.12, na parte 7/10, confirma o teto novo.
- O A3 recomendado da 1.ª rodada (docs/regras/R-BRIEF.md:16) segue aberto como cartão para depois do merge. O delta não muda nada nele.
