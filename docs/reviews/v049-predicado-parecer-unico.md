---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-predicado-parecer-unico
commit: 35d980ae6cb0ef9393f09e75c8012d0dbeb2de4f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-13
---
# Review: v049 (E1.1884, PR 1442, E1.1807: e_parecer único em bin/forge_pareceres.py)

- ci: 35d980ae6cb0ef9393f09e75c8012d0dbeb2de4f verde
- contagem: 0 bloqueante, 1 recomendado

## Achados
- A1 (recomendado) bin/forge-changelog:376 · o atalho de fechamento ainda filtra com `m.startswith(PASTAS_DE_PARECER)`, não com `e_parecer`: PR que fecha fragmentos e muda docs/security/ameacas/ ou uma ligação simbólica em docs/reviews/ passa como só parecer. Preexistente; use `e_parecer(m, Path.cwd())` ali também.

## Parecer
Aprovado. Head 35d980ae confere com `gh pr view 1442 --json headRefOid`; os commits depois do código (37c7f79d, 35d980ae) são só merges da develop. O diff próprio (`git diff origin/develop...HEAD`, 6 commits) move o predicado para `bin/forge_pareceres.py` e o `bin/forge-changelog` passa a importá-lo (o teste confere `__module__ == "forge_pareceres"`, sem cópia), com falha fechada para `..`, `.`, segmento vazio, `\` e, com a raiz, ligação simbólica no caminho (A1), e recusa de `ameacas`/`aceites` de docs/security por começo de nome e sem caixa (A2, A3), só em subpasta (o arquivo `docs/security/aceites.md` segue parecer, como antes).

- Checklist: faz o que o E1.1807 pede; o `Path.cwd()` como raiz segue o contrato do script ("roda na raiz do repositório", linha 14). As cópias do script nos testes (`test_conferir_release`, `test_pre_push_afetados`) levam o módulo novo, e o `MAPA` do `bin/forge-testes` liga `bin/forge_pareceres.py` a quem o carrega ou copia (`test_testes_tocados` atualizado).
- Testes: `tests/test_predicado_parecer.py` cobre os ramos de falha por comportamento, inclusive o `forge-changelog conferir` em subprocesso com `-I` e ambiente limpo (ligação simbólica exige fragmento; parecer comum segue isento). Rodado aqui: `python3 -m unittest tests.test_predicado_parecer` · Ran 12 tests · OK.
- Mutação (`bin/forge-mutante --processos 1` nas duas specs, rev 35d980ae): M1 a M14 morreram, rc=0. `--cobertura --base a38a4377`: as guardas mudadas (forge_pareceres.py:41, 43, 45, 47 e forge-changelog:384) cobertas; a cópia removida isenta com motivo.
- Tamanho (H1): cerca de 20 linhas de código (18 no módulo, o import no forge-changelog, 3 no MAPA), um comportamento.
- `docs/engineering/praticas.md` não tem regra "decidida por: leitura"; nada a ler à mão além do checklist.
- Entregar contra os commits: código (aca722a8), testes (5a2a2dab, 440f6601, 0a576462, e877141a, d598a3ae), mutantes declarados e fragmento do changelog; nenhum item pendente.
- A1 é preexistente e fora do alcance do diff (linha não tocada); vira cartão depois do merge (R-REVIEW).
