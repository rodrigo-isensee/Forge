---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-espera-404
commit: 0d16d89bee67b35a51af861b28f63ec6baaf6225
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049 (E1.191, PR 1178, ESPERA-404-NA-ABERTURA)

Instância diferente do autor (entrega E1.171). Review em paralelo com QA e segurança no mesmo head.

## Escopo lido
- Diff `829e6f41..b5fa5f22`, três commits (Conventional Commits em português): `.github/workflows/espera.yml` (+14 -2: função `ler` com nova tentativa só do 404), `skills/esperar-estado/SKILL.md` e `envio-longo.md` (contador `sem` e `fim=sem-ci`), testes em `tests/test_espera_amarela.py` e `tests/test_esperar_estado.py`, spec nova `tests/mutantes/v049-espera-404.json` (M1 a M6), spec `v0480-comando-pronto-resto.json` realinhada ao laço novo, fragmento em `changelog.d/`. Dentro do teto H1.
- Falha fechada preservada: o `ler` devolve 1 em qualquer erro que não seja `HTTP 404` (sem pausa) e no 404 que persiste depois de 3 leituras; os dois pontos de chamada seguem com `|| { ...; exit 1; }`, então nada grava `success` nem `pending` sem ter lido os jobs. Sob `set -euo pipefail`, o `[ "$t" -lt 3 ] && sleep 5` da última volta não derruba o passo (lista `&&`, e a função roda num contexto `||`). Pior caso: 3 leituras por chamada e 10 s de pausa, muito abaixo do `timeout-minutes: 5`.
- O texto de erro casado (`HTTP 404`) é o que o `gh api` imprime no stderr (`gh: Not Found (HTTP 404)`), e o gh falso do teste usa o mesmo texto (checklist 12).

## Checklist
1. Pedido: o 404 transitório da abertura vira nova tentativa com teto; o PR aberto sem rodada sai com `fim=sem-ci` depois de 4 voltas; a skill encurtada cabe no teto. Nem mais, nem menos.
2. Regras: `espera.yml` é controle (ADR 0008), então a catraca pede o rótulo `afrouxa-regra` depois das revisões; versão e `CHANGELOG.md` intocados; `R-NEUTRO` ok.
3. Legível: a função é curta e o comentário dá o motivo e o teto.
4/5. Erros tratados e falha fechada (acima); sem segredo nem dado do evento novo em `run:`. O arquivo temporário do `mktemp` não é apagado: o runner é efêmero, sem efeito.
7. Testes: 404 duas vezes e depois a leitura certa (1 POST pending, 2 pausas, 3 leituras); 404 permanente com `atual` nenhum e pending (rc 1, sem POST, 2 pausas, 3 leituras); erro que não é 404 (1 chamada, sem pausa). No laço do PR, os dois laços (com e sem teto) saem com `sem-ci` em 4 voltas, o MERGED antes disso ganha, o `X fail` segue `checks:1`, e o pendente de verdade (código 8) segue até o teto.
9. Commits limpos.
11. A guarda "sem laço" de `test_espera_amarela` trocou `sleep` e `for` da lista proibida por igualdade exata (`["for t in 1 2 3; do"]` e `["sleep 5"]`): qualquer outro laço ou pausa ainda reprova.

## A troca do teste afrouxa ou aperta?
Aperta. `test_pr_recem_aberto_sem_checks_e_pendente` virou `test_pr_recem_aberto_sem_checks_espera_e_sem_rodada_sai_com_sem_ci` e segue afirmando a regra do E96.1 (`no checks reported` com código 1 é pendente, não `checks:1`): os mutantes M1 e M3 da spec `v0480-comando-pronto-resto` (tiram o `case`) apontam para o teste novo e morrem nele (rodei, abaixo). O que mudou de propósito é só o fim: antes o PR sem rodada esperava até o teto e repetia sem fim; agora sai com `sem-ci` na 4.ª volta, afirmado nos dois laços, e o teste novo `test_checks_pendentes_de_verdade_nao_viram_sem_ci` prova que o pendente real (código 8) não é capturado pelo atalho. Na guarda "sem laço" do workflow, a lista proibida perdeu `sleep` e `for`, mas a igualdade exata admite uma só repetição de 3 voltas e uma pausa de 5 s; um laço de espera de verdade segue reprovado. Nenhuma proteção some; o rótulo é exigido pela mudança no workflow (controle), não por afrouxamento real.

## Verificações
- ci: 0d16d89bee67b35a51af861b28f63ec6baaf6225 verde

`gh pr checks 1178` no head `0d16d89b` (run 47297456861, `success`): todos `pass` (instalação, suíte 1 a 10, verificações longas, passos, teto de pulados, árvore provada), fora `catraca` e `catraca (conferência)`, que esperam o rótulo `afrouxa-regra` (R-CONFORMIDADE: workflow mudado e o teste renomeado). Não rerrodei o SHA.
- Testes afetados: `python3 -m unittest tests.test_espera_amarela tests.test_esperar_estado` · 37 testes, OK.
- `bin/forge-mutante --processos 1 tests/mutantes/v049-espera-404.json` · M1 a M6 morreram, rc 0.
- `bin/forge-mutante --processos 1 tests/mutantes/v0480-comando-pronto-resto.json` · M1 a M8 morreram, rc 0.
- `bin/forge-mutante --cobertura --base 829e6f41` · rc 0, com o aviso `não coberto: .github/workflows/espera.yml` (A1).

## Achados
- A1 (recomendado) .github/workflows/espera.yml:68 · a guarda `[ "$t" -lt 3 ] && sleep 5` e os dois `ler ... || { exit 1; }` mudados não têm mutante declarado; a --cobertura avisa `não coberto` no arquivo. O teste já conta as pausas (2), então declarar `-lt 3`→`-lt 4` mataria; vale o mutante.
- A2 (recomendado) skills/esperar-estado/SKILL.md:32 · `Sem rodada em 2 min` não bate com o laço: a 4.ª leitura sem rodada é aos 90 s (leituras em 0, 30, 60 e 90 s, e sai sem dormir). Troque por `em 90 s` ou `em 4 voltas`.

## Revalidação (volta 1, E1.199)
Delta lido: `forge-check parecer delta docs/reviews/v049-espera-404.md` sobre `5f09d80b..0d16d89b` (um commit: `tests/test_esperar_estado.py` +18 -2 e `tests/mutantes/v049-espera-404.json` +20), instância diferente do autor.
- O gh falso ganhou o arquivo `sequencia` (`código|texto` por leitura, a última se repete); sem ele, o comportamento antigo segue igual.
- `test_pendente_no_meio_zera_a_contagem_de_voltas_sem_rodada`: no laço com teto, `s,s,s,p,s` dá `sem` 1,2,3,0,1 e sai `fim=teto` em 5 voltas; sem o reset seria 1,2,3,3,4 e `fim=sem-ci`. No laço sem teto, `s,s,s,p,s,s,s` e MERGED na 8.ª leitura: com o reset sai `fim=MERGED` com 8 leituras; sem ele sairia `sem-ci` na 5.ª. Teste de comportamento, não lê a fonte.
- M7 e M8 (`*) sem=0;;` para `*) :;;` nos dois laços) apontam para o teste novo e morrem. A3 da 1.ª rodada resolvido.
- `python3 -m unittest tests.test_esperar_estado` · 18 testes, OK. `bin/forge-mutante --processos 1 tests/mutantes/v049-espera-404.json` (carga 1,14 conferida antes) · M1 a M8 morreram.

## Parecer
Aprovado (revalidado no head `0d16d89b`). O 404 transitório da abertura vira nova tentativa com teto de 3 e sem perder a falha fechada; o laço do PR sai com `fim=sem-ci` em vez de esperar sem fim; testes de comportamento cobrem o ramo de sucesso, o de falha e o atalho, e os mutantes declarados morrem. A1 e A2 são recomendados e viram cartão depois do merge. O rótulo `afrouxa-regra` segue com o dono, depois das três revisões.
