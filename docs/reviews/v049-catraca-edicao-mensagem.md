---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-edicao-mensagem
commit: d22ae11f2d28e3ee6813391d350cb58a2313c400
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049-catraca-edicao-mensagem (E1.429, PR 1214)

Diff contra a base 086cb87f: 1 linha em `.github/workflows/catraca.yml`, classe `MensagemDaEspera` (2 testes) em `tests/test_catraca_rotulo_nao_cancela.py` e o fragmento `changelog.d/v049-catraca-edicao-mensagem.md`. Classe C pelo `forge-check pr` (protegido da catraca).

## Verificação
- ci: d22ae11f2d28e3ee6813391d350cb58a2313c400 verde
- detalhe: `gh pr checks 1214` no commit revisado com bateria (passos, verificações longas, python 3.14, suíte verde), suíte 1/10 a 10/10, instalação, teto de pulados e catraca (conferência) em pass; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.
- testes afetados: `python3 -m unittest tests.test_catraca_rotulo_nao_cancela tests.test_ci_local` · Ran 95 tests · OK.
- sonda local do fallback (E1.421): o trecho das linhas 70 a 72 com `ultimo=failure`, sem `GITHUB_STEP_SUMMARY` no ambiente e `bash -e` · rc=0, aviso no log e `espera=` no `GITHUB_OUTPUT`.

## Leitura (regras "leitura" do praticas.md que alcançam o diff)
- Faz o pedido, nem mais nem menos: a linha nova vem depois do `case` de veredito, que ficou intocado; só `failure` e `cancelled` ganham o aviso, gravado no log e em `${GITHUB_STEP_SUMMARY:-/dev/null}`. Veredito, guarda e nomes de job iguais.
- O teste executa o trecho real do workflow no bash (não lê o texto da fonte para afirmar), com ambiente limpo, e cobre os dois ramos: o aviso nas duas conclusões e o veredito inalterado em `nenhum`, `success`, `skipped` e `in_progress`.
- A linha nova não tem `exit`, `die` nem `||`/`&&` de erro: sem guarda nova a declarar em `tests/mutantes/`.
- Nomes e mensagem claros; commits em Conventional Commits, um por comportamento (a mensagem e o fallback).
- Neutralidade: só texto de diagnóstico da fábrica.

## Achados
- A1 (recomendado) tests/test_catraca_rotulo_nao_cancela.py:189 · o helper sempre define GITHUB_STEP_SUMMARY; o fallback `:-/dev/null` do d22ae11f (E1.421) não tem teste com a variável ausente. A sonda local deu rc=0; um subTest sem a chave no env fixaria isso.

## Sondas

## Parecer
Aprovado. Mudança de uma linha, só de texto, com teste de comportamento dos dois ramos e CI verde no commit revisado. A1 é recomendado e vira cartão depois do merge. Devops, segurança e QA têm parecer próprio pelos gatilhos.
