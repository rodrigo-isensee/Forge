---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-repo-no-parecer-delta
commit: 7918f2e2cee363bafff94099234494e2337fa8c8
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-13
---
# Review: v049 (resolver_repo, F-2 parte 1, PR 1437)

Etapa E1.1895, brief v049-tech-lead-1015, head 7918f2e2, revalidação. A rodada anterior (E1.1890) aprovou o head d196dde9. Esta rodada vê só o delta e133f0f1..7918f2e2, que é a volta E1.1893 do autor (o A2 da segurança: cerca aberta em item de lista).

- ci: 7918f2e2cee363bafff94099234494e2337fa8c8 verde
- delta lido: `forge-check parecer delta` mostrou d196dde9..7918f2e2. De d196dde9 a e133f0f1 há só pareceres. O domínio do código são 4 arquivos: `bin/forge_repo_codigo.py`, `tests/mutantes/v049-repo-codigo-3.json`, `tests/mutantes/v049-repo-codigo-4.json` e `tests/test_forge_repo_codigo.py`.

Contagem: 0 bloqueantes, 0 recomendados.

## Parecer
Aprovado.

- Antes de começar, `gh pr view 1437 --json headRefOid` deu 7918f2e2, que é o Revisar-sha. Não há código depois dele.
- A2 da segurança, a cerca aberta num item de lista: corrigido. A abertura passa a usar `ABRE`, que aceita a cerca depois de marcador de item (`-`, `*`, `+`, `1.`, `1)`); o fechamento segue em `CERCA`, sem marcador. Assim, `- ```` dentro de um bloco aberto não fecha o bloco. Os casos fora da forma (item aninhado com 4 ou mais espaços, fechamento com recuo maior que 3) deixam a cerca aberta até o fim ou não abrem uma, e a linha com recuo não casa `LINHA`. Os dois dão `não medido`, o lado seguro: o código nunca escolhe um repositório por engano.
- Testes: a sonda S3 da segurança virou `test_cerca_aberta_em_item_de_lista_esconde_a_linha`. Há também testes para o item numerado com til, para a cerca de item que não fecha o bloco e para a linha que vem depois de uma cerca de item já fechada (essa vale).
- Guardas: as linhas mudadas são `ABRE` e `abre = ABRE.match(linha)` / `if abre:`. O RC16 teve o `de` atualizado, o RC21 tira o marcador de item de `ABRE` e o RC22 (em `-4.json`) troca o fechamento por `ABRE`. Apliquei à mão os mutantes de `-3.json` e `-4.json` (RC14 a RC22), com `PYTHONDONTWRITEBYTECODE=1`, e rodei os testes declarados: os 9 morreram. O RC21 e o RC22 morreram por `AssertionError` (o resultado foi o caminho e não `não medido`), e não por erro de importação. `python3 -m unittest tests.test_forge_repo_codigo` passou os 32 testes.
- Tamanho: cerca de 6 linhas de código no delta, um comportamento só. A docstring do módulo e a da função acompanham a mudança.
- CI do head 7918f2e2 (run 49160775087): as 10 partes da suíte, as baterias, a instalação, o teto de pulados e a catraca estão verdes. Não rodei a suíte local: a prova completa é o CI do head, pela decisão do dono de 13/12 15:56.
- Regras de leitura que alcançam o delta: nada a apontar. Só biblioteca padrão, nomes claros, commit em Conventional Commits.
