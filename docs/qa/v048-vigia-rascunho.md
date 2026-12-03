---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-vigia-rascunho
commit: 9d02425e10df2df95f6bc4607d87284ae0519ce0
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-03
---
# QA: v048, o vigia por comando (E14.1502)

- ci: 9d02425e10df2df95f6bc4607d87284ae0519ce0 verde

Escopo: diff `fc910564..9d02425e` (`bin/forge-vigia`, 31 testes, 2 specs de mutantes, uma linha de skill). Obrigações: os 20 ataques de `docs/security/vigia-ataques-0312.md` (A1-A8, B1-B6, C1-C3, D1-D3), tomados como `CA-n` do pedido E14.1495. Os pareceres de review e de segurança no head posterior (`1ee0fd61`, só docs) já apontam o mesmo defeito.

## Achados
- A1 (bloqueante) bin/forge-vigia:85 · C2 não cumprido: `--limit 100` sem filtro de fork e `len(prs) >= 100` vira fim=erro; 99 PRs de fork travam o vigia e o reprovado do time não volta a rascunho. Teste :440 usa 90 forks, não os 300/250 da spec. Sonda: rc=2, sem escrita.
- A2 (recomendado) bin/forge-vigia:9 · a docstring diz que toda leitura precede a primeira escrita, mas a releitura de cada candidato (:104-108) vem depois da escrita do anterior; ajustar o texto.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1-A4 (veredito forjado, contexto parecido, arquivo da branch, reprovado velho) | classe `Forjar` (tests/test_forge_vigia.py) | contexto exato, conta dona, só o mais novo | passou |
| A5-A8 (rótulo, fork, pedido pelo texto, registro de agente) | classe `Forjar` | fork ignorado; pedido só pela branch | passou |
| B1-B6 (escrita fechada, base, estado, ausência, saída, argumento) | classe `Sozinho` | só `pr ready <n> --undo`; base develop; falha fechada | passou |
| C1, C3 (laço, prazo) | classe `Custo` | prazo 180 s, sem filho vivo | passou |
| C2 (cota da API, 300 PRs com 250 de fork) | `test_c2_chamadas_nao_crescem_com_os_prs_de_fork` (90 forks) | teto de 100 da lista | **falhou na sonda S1 (99 forks)**: A1 |
| D1-D3 (head mudou, base trocou, duas sessões) | classe `Corrida` | releitura antes de escrever | passou |

## Cenários e resultado real
- `python3 tests/test_forge_vigia.py`: `Ran 31 tests in 78.483s · OK`.
- Sonda do QA (harness do autor, `Cenario`): `[pr(7) reprovado vigente] + 99 PRs isCrossRepository=True` → `SONDA 2 ['fim=erro'] []`; esperado rc=0 e `rascunho pr=7`.
- Mutantes: `bin/forge-mutante tests/mutantes/v048-vigia-rascunho.json tests/mutantes/v048-vigia-rascunho-2.json` → 29 `morreu`, 0 sobrevivente, `rc=0`. `forge-mutante --cobertura --base fc910564`: as linhas 108, 117, 126 e 134 saem `coberta ... declarado, não provado` (a rodada acima as prova). Não há mutante para o teto `len(prs) >= TETO_PRS` com fork: a lacuna que esconde o A1.
- CI do `commit:` (check-runs de 9d02425e): bateria (python 3.14), as 10 partes da suíte, instalação, passos, verificações longas e pareceres em `success`; `catraca` e `catraca (conferência)` esperam os pareceres (fora do que o G3 exige).
- Vermelho antes do verde por `forge-testes --vermelho`: não rodado (ordem do dono: suíte pesada uma por vez); a prova de que os testes do autor falham sem o código vem dos 29 mutantes mortos.

## Bugs
- O defeito é o A1 acima, baixo (disponibilidade de um controle; a escrita segue fechada). Passos, esperado e obtido estão no achado e na sonda; não gravei `docs/qa/bugs/`. Responsável: devops-engineer.

## Parecer
Reprovado pelo A1 (requisito C2 do pedido, provado por sonda). O resto confere. Na volta, o teste do C2 usa a fixture da spec e entra um mutante para o teto.
