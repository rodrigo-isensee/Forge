---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-mutante-conferir-limpa
commit: 988d7765c9007ed769784cafdae99dca726cde2e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-28
---
# Review: v048 (E14.144, PR MUTANTE-CONFERIR-SPEC-DE-TESTE, 1.ª rodada)

Escopo revisado: `c6edfe25...988d7765` (2 commits, 3 arquivos, +44): `tests/test_forge_mutante.py` (+16, um teste em `ConferirTodas`), `tests/mutantes/v048-mutante-conferir-spec-de-teste.json` (M1, M2) e `changelog.d/v048-mutante-conferir-limpa.md`. `bin/forge-mutante` não muda, como o brief pede.

## Verificação
- ci: 988d7765c9007ed769784cafdae99dca726cde2e verde
- CI lido: PR #985, run 46207200301; suíte 1/5 a 5/5, instalação, bateria (passos), bateria (verificações longas), teto de pulados e catraca (conferência) concluídos e verdes.
- Teste afetado: `python3 -m unittest tests.test_forge_mutante.ConferirTodas` · 6 testes, OK.
- Mutantes declarados: `bin/forge-mutante tests/mutantes/v048-mutante-conferir-spec-de-teste.json` · M1 morreu (`bin/forge-mutante:501`), M2 morreu (`bin/forge-mutante:860`), rc=0.

## Leitura
- O teste prende o comportamento certo: `--conferir --todas` e `--conferir --base HEAD~1` saem 2, sem `conferidas:` no stdout, com a mensagem exata `tests/mutantes/x.json: spec inválida (M1: arquivo de teste não se muta)`; a execução da mesma spec diz o mesmo. A guarda é `validar_caminho` (`bin/forge-mutante:501`), alcançada pela `validar_spec` no `--conferir` (`:860`). O `HEAD~1` aponta para o commit do `tests/test_a.py`, então a spec entra no diff do modo base: os dois modos são exercitados.
- Não duplica: nenhum outro teste exercita "arquivo de teste não se muta" (só as linhas 1565-1578); os vizinhos (`:1494`, `:1552`) cobrem spec inválida por `mutantes` vazio. M2 já morria por eles; M1 só por este teste.
- Subprocesso com ambiente limpo (`sem_manutencao`, `GIT_CONFIG_*=/dev/null`) e `python -I`. Um mutante por linha de guarda citada (2 e 2), teste do ramo de falha, sem ler texto da fonte.
- Tamanho (H1): 0 linhas de código fora testes e docs. Commits em Conventional Commits com a etapa citada.

## Parecer
Aprovado. Teste de regressão correto e não redundante, mutantes mortos, CI do head verde. Nota sem achado: o fragmento está em `### Corrigido` sem mudança de comportamento; o texto diz "teste de regressão", o que basta para o leitor do CHANGELOG.
