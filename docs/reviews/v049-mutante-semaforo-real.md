---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-semaforo-real
commit: 4bf7dbd7c8ff9124cc22dba1181f8f4668008b64
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (PR 1252, E1.548; revalidação E1.610)

- ci: 4bf7dbd7c8ff9124cc22dba1181f8f4668008b64 verde
- detalhe do CI na revalidação: `gh pr checks 1252` no head 4bf7dbd7, runs 47571286145 e 47571286165, todos `pass` (suíte 1/10 a 10/10, instalação, passos, verificações longas, python 3.14, teto de pulados, `catraca` e `catraca (conferência)` agora verdes); pendente só `bateria (espera parecer)`, que espera este parecer.
- detalhe do CI da 1.ª rodada: `gh pr checks 1252` no head a0dbd86d, todos `pass` (suíte 1/10 a 10/10, instalação, passos, verificações longas, python 3.14, `bateria (pareceres)`); `catraca` e `catraca (conferência)` vermelhas no run 47544081012, pela regra `R-QA`: duas guardas de `bin/forge-mutante` mudadas sem mutante declarado (linhas 1295 e 1299). É o A1.

## Escopo conferido
Diff `d2dd4dd2...a0dbd86d` (Base-sha do brief), um commit (a0dbd86d, Conventional Commits em português): `bin/forge-mutante` (+25 −4), `tests/test_forge_mutante_teto.py` (+61, 4 casos novos), `tests/mutantes/v049-mutante-semaforo-real.json` (M1 a M6) e o fragmento `changelog.d/v049-mutante-semaforo-real.md` (seção `Corrigido`). O item do Entregar do autor (E1.543) tem o commit a0dbd86d.

## Checklist
1. Cartão MUTANTE-SEMAFORO-MEDIDA-NAO-CONFIAVEL e etapa E1.543: o teto sem a vez lê `memory.max` menos `anon` + `kernel` de `memory.stat` (o cache de arquivo não conta) e a recusa lista só o limite que passou, com o valor, a fonte e o mínimo. A carga inconstante, o piso do projeto e a mensagem sem medida ficam fora, como ideias, e o corpo do PR diz por quê: é o escopo da E1.543 ("folga real de memória ... e a mensagem traz a causa"). As "3 leituras seguidas coerentes" são o subTest de três rodadas sobre o mesmo cgroup simulado.
2. Arquitetura: os hooks ficam intocados (`hooks/` é trecho do dono); a função nova mora no `bin/forge-mutante` e respeita o mesmo contrato do hook para o `/proc` simulado (sem `FORGE_CGROUP`, não lê o cgroup real). A guarda `if carga / nproc >= teto or memoria < piso:` não muda.
3. Legível e simples: uma função de 13 linhas com docstring e origem; `teto_sem_vez` ganha a troca da fonte e a lista de causas. Um comportamento só.
4. Erros: `memory.max` igual a `max`, arquivo ilegível ou campo faltando devolvem None e vale a medida do hook (falha para a medida antiga, não para "folga infinita"); `max(0.0, ...)` evita folga negativa.
7. Testes: o caso do defeito (cache alto, anon + kernel folgado), o do aperto real (recusa com a causa só de memória), o do kernel sem o campo `kernel` (fonte do hook) e o do `/proc` simulado sem ler o cgroup real. Os testes de subprocesso limpam `FORGE_*` e chamam Python com `-I`. Os 4 casos novos caem sem o conserto (rodado contra a base, abaixo). Mutantes M1 a M6: cada um aponta um teste que o mata pela leitura do ramo (M2 sem `KeyError` vira traceback e rc 1, e o teste exige rc 2; M5 põe a carga na causa e o teste a proíbe). Não rodei mutante (o brief proíbe nesta máquina). Faltam as duas guardas do A1.
9. Commit: um, coerente, mensagem clara.
Tamanho (H1): 25 linhas de código (`git diff --numstat`: `bin/forge-mutante` 25+4), dentro das 150.

## Testes afetados
- `python3 -m unittest tests.test_forge_mutante_teto` no head: `Ran 9 tests in 7.241s`, `OK`.
- O mesmo arquivo de teste contra o `bin/forge-mutante` da base d2dd4dd2: `FAILED (failures=5, errors=1)` (os 3 subTests do cache, o aperto com a causa, o kernel sem campo e o `/proc` simulado, que não acha a função).

## Revalidação (E1.610)
- delta lido: `forge-check parecer delta docs/reviews/v049-mutante-semaforo-real.md`, intervalo a0dbd86d..4bf7dbd7; no domínio só `bin/forge-mutante` (+4 −2, docstring), `tests/mutantes/v049-mutante-semaforo-real.json` (+20, M7 e M8) e `tests/test_forge_mutante_teto.py` (+27 −12); um commit de código (4bf7dbd7), os demais só pareceres.
- A1 da 1.ª rodada (bloqueante: catraca vermelha, sem mutante nas guardas do `or padrao` e do `len(c) == 2`) fechado: M7 (`or padrao` vira `or "/nao/existe"`, linha 1297) e M8 (tira o `len(c) == 2 and`, linha 1301), cada `de` casa uma vez só no arquivo. M7 morre em `test_caminho_padrao_sem_variaveis_le_o_padrao` (sem FORGE_PROC nem FORGE_CGROUP, o `padrao` simulado dá 10.0; com o mutante, None). M8 morre em `test_linha_vazia_no_stat_nao_derruba_a_leitura` (sem o `len`, a linha vazia dá IndexError, pego pelo `except`, e a folga vira None). A catraca passa no head.
- A2 da 1.ª rodada (recomendado: o `file` inclui `shmem`) fechado pela DECISÃO DO DONO de 16:29 de 05/12 (folga = memory.max menos anon + kernel): o docstring diz que a métrica ignora o shmem e o efeito com tmpfs cheio.
- Defeito novo no delta: nenhum. O teste passa a montar o módulo e o cgroup simulado no `setUp`, com `addCleanup` e ambiente limpo de `FORGE_*`; o teste antigo mantém as mesmas duas asserções.
- `python3 -m unittest tests.test_forge_mutante_teto` no head 4bf7dbd7: `Ran 11 tests in 6.433s`, `OK`. Mutante não rodado aqui (brief: mutantes no CI); a morte de M7 e M8 vem da leitura do ramo.

## Parecer
Aprovado na revalidação (E1.610): A1 fechado com M7, M8 e os dois testes do caminho padrão e do filtro; A2 fechado no docstring pela decisão do dono; sem defeito novo no delta; CI do head 4bf7dbd7 verde.

1.ª rodada (a0dbd86d): reprovado. O desenho cumpre a E1.543: a folga real de memória vem do cgroup sem o cache de arquivo, a recusa diz a causa com valor, fonte e mínimo, a falta de campo volta à medida do hook e os testes caem sem o conserto; 25 linhas, um comportamento, fragmento de changelog e ataques no corpo do PR. Bloqueia só o A1: a catraca prova duas guardas mudadas sem mutante (`R-QA`), e o caminho padrão (o cgroup real, o da produção) não tem teste que mate um mutante nele. Na volta, basta declarar M7 e M8 (ou isentar a 1299 com motivo, se o mutante for equivalente) e o teste do caminho padrão. A2 é recomendado e vira cartão depois do merge.
