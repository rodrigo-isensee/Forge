---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-abrir-pr
commit: d0727d1b1cce7b151ed276c83df564230b781359
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-28
---
# Review: v048 (forge-abrir-pr, O2-ABRIR-PR-UNICO PR1, 1ª rodada, E14.166)

## Achados
- A1 (bloqueante) bin/forge-abrir-pr:90 · `--body-file a.corpo` vai ao gh com cwd=raiz, mas o corpo foi lido e conferido pela catraca relativo ao cwd do usuário; de uma subpasta, o gh lê outro arquivo (ou nenhum) e o corpo publicado não é o conferido (S1). Passe `str(Path(a.corpo).resolve())` e teste rodando de subpasta.
- A2 (recomendado) bin/forge-abrir-pr:72 · `Path(topo)` e `base_da_entrega` rodam antes de checar `cod`; fora de repositório sai 2 hoje (S2), mas por acaso; teste `cod` logo após o rev-parse.
- A3 (recomendado) bin/forge-abrir-pr:97 · duas linhas em branco extras antes do `sys.exit(main())`.

## Sondas
- S1 · repo com `sub/corpo.md` válido; `cd sub; forge-abrir-pr x --corpo corpo.md --titulo t` com gh falso que grava o cwd · espera: gh recebe o caminho do corpo conferido · obtido: rc=0, `--body-file corpo.md` com cwd=raiz, onde `corpo.md` não existe

## Verificação
- ci: d0727d1b1cce7b151ed276c83df564230b781359 pendente (run do head cancelado pelos pareceres de QA e segurança; descendente bc86c8b3 só em docs/qa e docs/security; a suíte dele ainda corria na hora do parecer)
- teste novo: `python3 -m unittest tests.test_forge_abrir_pr` · 6 testes OK.
- mutantes: `forge-mutante --processos 1 tests/mutantes/v048-abrir-pr.json` · as 8 guardas morreram (bin/forge-abrir-pr:37, 47, 59, 68, 75, 77, 85, 91); `--cobertura --base c6edfe25` sem guarda descoberta.
- tamanho (H1): 99 linhas de código no bin, um comportamento.

## Parecer
Reprovado por A1. O resto atende o brief: ordem fixa mutante, catraca `regras`, catraca `pr-texto`, e só então `gh pr create --draft` com argumentos exatos; com falta sai 1 sem chamar o gh; carrega `tests/catraca.py` e `bin/forge-check` pelo caminho, sem copiar código; testes com ambiente limpo e `-I`; falso do gh grava os argumentos inteiros, sem prefixo. A1 quebra a garantia central (o corpo publicado é o conferido) num uso comum de CLI, rodar de uma subpasta: correção de uma linha mais um teste do ramo, a cargo do autor. A2 e A3 viram cartão.
