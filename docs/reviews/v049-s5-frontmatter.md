---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-s5-frontmatter
commit: 9bd89ae7bc7c31919c942872dd0d8240ecb03315
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-03
---
# Review: v049 (E1.9, PR 1157, S5-FRONTMATTER-TRACOS)

Instância diferente da autora (E1.1). Classe T: review em paralelo com o QA (E1.10) no mesmo head.

## Escopo lido
- Diff `88c4886e..9bd89ae7`: `tests/test_decisor.py` (+21), `tests/test_forge_pareceres.py` (+12), `changelog.d/v049-s5-frontmatter.md` (+2). Nenhum arquivo de `bin/` muda; 0 linhas de código contra o teto H1.
- Leitores conferidos: `bin/forge_decisor.py:82` (`frontmatter`, fecha só em `linha.strip() == "---"`) e `bin/forge_pareceres.py:177` (`linhas.index("---", 1)`, igualdade de linha inteira).
- Commits: `74262ee7` (teste) e `9bd89ae7` (fragmento), Conventional Commits em português, um por mudança.

## Checklist
1. Pedido: a E1.1 pede que os dois leitores não quebrem com `---` dentro de um valor, fora o `bin/forge-check` (E14.1512 do v048). O código já está correto; o item entrega a guarda de regressão e o PR declara "sem defeito". O "falha antes" não se aplica sem defeito; vale a sonda de mutante abaixo.
2. Regras: sem guarda mudada, nenhum mutante declarado é exigido (`--cobertura --base 88c4886` rc=0, citado no PR); fragmento em `changelog.d/`, `CHANGELOG.md` e versão intocados; `R-NEUTRO` ok.
3. Legível: classe `Frontmatter` em cada arquivo, docstring com a origem (S5); dois casos: `---` no meio do valor e como valor inteiro, mais uma linha `---` no corpo depois do fechamento (o corpo do decisor confere que ela fica no corpo).
7. Testes: as asserções comparam o resultado inteiro (campos e corpo), não só a presença de uma chave; um leitor que feche em qualquer linha com `---` falha nos dois casos.
11/12: não se aplica (sem teste de ausência nem falso de `git`/`gh`).

## Verificação
- Testes novos: `python3 -m unittest tests.test_decisor.Frontmatter tests.test_forge_pareceres.Frontmatter`, `Ran 4 tests ... OK`.
- Sonda de mutante fora da árvore (cópia no scratchpad, `python3 -I`): `forge_decisor.py:90` trocado por `"---" in linha` devolve `({}, 'parecer: aprovado\n---\n# Corpo\n')`; `forge_pareceres.py:182` trocado para fechar na primeira linha que contém `---` devolve `{}`. Os dois diferem do esperado pelos testes, então os mutantes morrem.
- `bin/forge-mutante` não rodou: carga `44.44` em `/proc/loadavg`, acima do limite 8 do brief; a sonda manual cobre o mesmo defeito, e o item não tem spec declarada.
- CI do head: run 47196786188, `completed success` no head; suíte 10/10, instalação, catraca (conferência), passos e verificações longas aprovados; pendente só `bateria (espera parecer)`, que espera os pareceres.
- ci: 9bd89ae7bc7c31919c942872dd0d8240ecb03315 verde
- Testes afetados rodados no commit revisado (cópia destacada em 9bd89ae7, `bin/forge-testes tests/test_decisor.py tests/test_forge_pareceres.py`): `Ran 182 tests ... OK`, rc=0 (E1.42).
- suíte: 9bd89ae7bc7c31919c942872dd0d8240ecb03315 rc=0 módulos=test_decisor,test_forge_pareceres

## Parecer
Aprovado. Testes de guarda corretos, mínimos e no escopo da E1.1; nenhum código muda; CI do head verde. Sem achados.
