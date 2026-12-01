---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-catraca-so-quando-afrouxa
commit: 3b2086bff925b16d1e2ea7ce5620be5bf5ec28a4
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (#1101, CATRACA-ROTULO-SO-AFROUXA, 1ª rodada, E14.1067)

Diff lido: `90c0f0e9..3b2086bf` (7 arquivos: `tests/catraca.py` +102, o teste novo, quatro listas de mutantes e o fragmento do changelog). Desenho conferido: `docs/security/catraca-rotulo-so-afrouxa.md` (C6 a C8, A1 a A12).

- ci: 3b2086bff925b16d1e2ea7ce5620be5bf5ec28a4 verde

Rodado à mão: `tests.test_catraca_so_quando_afrouxa` (24 testes, OK) e `bin/forge-mutante` nas quatro listas (29 mortos de 29, rc=0). Tamanho (H1): 102 linhas de código, dentro do teto.

## Achados
- A1 (bloqueante) tests/catraca.py:1420 · a dispensa exige status e `commit:` no head exato do PR, mas o modelo do parecer manda `commit:` = Revisar-sha e os três portões commitam os pareceres depois: no fluxo normal a dispensa nunca vale (S1). O desenho só derruba por commit posterior em arquivo DIA_A_DIA.
- A2 (recomendado) tests/catraca.py:1437 · a dispensa depende de o job `conferencia` ler statuses (sem `statuses: read`) e de a Catraca rodar de novo depois do status publicado (catraca.yml não dispara por status): sem prova de ponta a ponta, cartão ao devops-engineer.
- A3 (recomendado) tests/catraca.py:1355 · a cerca A9 só vê import e nomes de DINAMICOS: `subprocess.run([sys.executable, "tests/x.py"])` ou `globals()["__builtins__"]["exec"]` levam a guarda para fora sem tirar a dispensa; vale caso de abuso e parecer da segurança.

## Sondas
- S1 · teste do PR: `endurece()`, `publica()` no head X, commit de `docs/security/v1.md` (head Z), `headRefOid` = Z, `sem_os_dispensados` · espera: dispensa (só docs depois do parecer) · obtido: `mudança em hooks/conformidade.py` segue (dispensa False)

## Parecer
Reprovado por A1. O código cumpre C6, C7 e C8 e falha fechado em todos os ataques A1 a A12 (testes e mutantes conferidos), mas o requisito do pedido (a mudança que não afrouxa passa sem o rótulo com o parecer da segurança) não se cumpre no fluxo do Forge: o parecer publicado aponta o Revisar-sha e os commits de parecer em `docs/` movem o head, e `pr_aberto`/`conferir` exigem o head exato. O teste `test_a6_head_do_pr_que_nao_e_o_conferido_nem_o_segundo_pai_nao_vale` fixa justamente esse comportamento.

Sugestão para A1: aceitar o status no commit `X` publicado (com `commit: X`) quando `X` é ancestral do head do PR e o diff `X..head` fica só em `docs/reviews/`, `docs/qa/`, `docs/security/` (o domínio do G3.7), sem tocar DIA_A_DIA, como o `vigentes` de `bin/forge_pareceres.py` já faz por herança; o teste citado passa a provar o caso que derruba (commit posterior em DIA_A_DIA ou fora dessas pastas). A mudança de desenho volta ao parecer da segurança.

A2 e A3 não bloqueiam: falham fechado (o rótulo segue pedido) e viram cartão depois do merge.
