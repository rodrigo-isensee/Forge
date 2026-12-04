---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-testes-corte
commit: d1b185949bd4c72024ab0063c1c4e5cea011447c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049 (E1.187, PR 1180, entrega E1.170)

Instância diferente do autor. Diff lido: `829e6f4..d1b18594` (2 commits, `bin/forge-testes` com 101 linhas no diff, abaixo do teto H1, mais testes, specs e fragmento).

- ci: d1b185949bd4c72024ab0063c1c4e5cea011447c verde

Linha acima lida em `gh pr checks 1180` (rc=0): as 10 partes da suíte, a instalação, a bateria e a catraca estão verdes. Ficaram de fora só os skips do push na develop e a cobertura informativa.

## O que foi conferido
- **Núcleo que nunca sai do corte:** `corte_local` (bin/forge-testes:738) põe no plano o módulo de teste do diff e o `test_<nome>` antes de qualquer conta, sem tirar o `test_forge` do diff. `test_o_corte_nunca_tira_o_teste_do_diff` prova isso com o núcleo acima do limite (1.201 testes), e o M4 morre.
- **Regra do MAPA, um módulo por vez:** os módulos entram na ordem do MAPA, sem repetir (`dict.fromkeys`), e cada um só entra se ainda cabe no `LIMITE_LOCAL`. O `test_forge` da regra fica fora. Os módulos cortados saem nomeados no stderr. Sonda no head: `forge-testes --afetados --listar bin/forge-check` planeja 1.000 testes de 6.261 e nomeia 152 módulos cortados (antes, rodava 4.260).
- **rc 0, 1 e 3:** `desfecho` (bin/forge-testes:774). Com teste vermelho, a saída é 1 com qualquer resultado da catraca. A saída é 0 só com testes e catraca verdes. A saída é 3 quando a catraca sai 3, ou sai 1 só com violações liberáveis pelo rótulo. Qualquer outro caso devolve o rc da catraca. O rc 3 continua diferente de zero, e o `.githooks/pre-push` (`[ "$rc" -ne 0 ]`) segue barrando, sem contornar a R-CONFORMIDADE. Com a marca ilegível, com o rc 1 sem violação legível ou com R-CUSTO, o resultado fica vermelho (falha fechada).
- Testes do item: `python3 -m unittest tests.test_forge_testes` deu 18 OK em 3 s.
- Mutantes: v049-testes-corte e -2 com `--processos 1`, 14 de 14 mortos (M1 a M14). Os mutantes v048 realinhados (M1, M22, M27, M29, M31, M36) também morreram, 6 de 6. `--cobertura --base 829e6f4` não deixou nenhuma guarda descoberta. As 2 isenções têm motivo e apontam o mutante que cobre a guarda.
- Os itens do Entregar da E1.170 aparecem nos commits e4ff8ab2 e d1b18594. O subprocesso do teste limpa o ambiente (`GIT_`, `PYTHON`, `FORGE_`) e chama o Python com `-I`.

## Achados
- A1 (recomendado) bin/forge-testes:770 · so_falta_rotulo só lê a linha que começa com `R-...: `. Uma violação de falha do git com quebra de linha no detalhe (nome de arquivo com \n) deixa a marca NAO_LIBERAVEL na linha seguinte e dá rc 3 `espera`, não vermelho. Reproduzido com desfecho(0,1,...). O rc segue ≠0.
- A2 (recomendado) bin/forge-testes:771 · A regra do que o rótulo não libera (prefixo R-CUSTO ou a marca) é uma cópia de tests/catraca.py:2600. Se surgir uma nova classe não liberável na catraca, a linha diria `espera` por engano. Sugestão: a catraca imprimir uma linha legível por máquina que diga se é liberável.

## Sondas

## Parecer
Aprovado. O corte agora roda o que anuncia, o núcleo do diff nunca sai do plano e o rc separa teste vermelho (1) de falta de rótulo (3) sem abrir caminho de rc 0. Os dois achados mexem só no texto da última linha em casos raros, sem efeito no bloqueio (o rc segue ≠0). Viram cartão depois do merge.
