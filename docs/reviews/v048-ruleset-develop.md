---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-ruleset-develop
commit: d1821aaf37695a73b0a349d266aa42ac4ec09f9a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: v048 (E14.803, revalidação da volta 1 do ruleset da develop)

Escopo: só o delta `11728e47..d1821aaf` (`docs/protecao-de-branch.md` -59/+6, `changelog.d/v048-ruleset-develop.md` 1 linha, `tests/test_protecao_develop_ruleset.py` novo, 30 linhas), lido com `forge-check parecer delta` (revalida: sim). Nada fora do delta foi relido.

## Delta lido
- A1 (bloqueante, linha 83 antiga): resolvido. A seção virou registro do estado lido (linhas 82 a 87): `rules/branches/develop` com `required_status_checks` do 26701749 e `deletion` e `non_fast_forward` do 28232670; sem passo do dono.
- A2 (bloqueante, linhas 130 e 139 antigas): resolvido. Conferência do PUT e reversão retiradas; a linha 87 diz que desligar o 28232670 é decisão do dono (`R-CONFORMIDADE`).
- A3 (recomendado): virou nota na linha 86 ("mexer no 26701749 atingiria também a `main` (alvo duplo)"). Basta, já que não há mais passo de escrita.
- Changelog: o fragmento acompanha a nova descrição.
- Teste novo: `tests/test_protecao_develop_ruleset.py` prende os seis identificadores da seção e a ausência de `-X PUT`. É teste de texto sobre documento, o que cabe aqui (diff sem guarda de código). As sondas S1 e S2 da segurança ficam como comentário (GET manual, sem rede no teste), o que está certo para `R-CUSTO` e o CI.

Estado real conferido só por GET em 30/11 (sem escrita):
- `rulesets`: 26701749 `checks-obrigatorios-develop-main` active; 28232670 `develop-sem-envio-forcado-nem-apagar` active; 25432260 `merge-commit-homolog-main` active; 27992073 `tags-v-imutaveis` active (tag); 24947028 `mainRuleset` disabled.
- 26701749: alvos develop e main, `required_status_checks`, bypass vazio. 28232670: alvo develop, `non_fast_forward` e `deletion`, bypass vazio, criado em 27/11. 25432260: homolog e main. 27992073: `refs/tags/v*`.
- `rules/branches/develop`: 26701749 `required_status_checks`; 28232670 `non_fast_forward` e `deletion`. Bate com as linhas 84 a 86.

Testes à mão: `python3 tests/test_protecao_develop_ruleset.py` OK (2 testes); junto de `test_modelos_projeto` e `test_textos_034`, 36 OK. Mutantes de leitura: trocar `28232670` por `28232671` e apagar "Não há PUT a fazer" no documento fazem o teste falhar (restaurado depois).

## Parecer
Aprovado no delta. Os três achados da rodada anterior estão resolvidos.

- suíte: d1821aaf37695a73b0a349d266aa42ac4ec09f9a rc=0 módulos=test_protecao_develop_ruleset,test_modelos_projeto,test_textos_034,test_doutor_protecao_gh,test_qa_doutor_f8
- ci: d1821aaf37695a73b0a349d266aa42ac4ec09f9a verde via abade182178a8fa4160529f2f3e4e1ca07063898
- CI lido em `gh pr checks 1068` (PR em rascunho, head abade182): 18 pass, 5 skipping (jobs de push na develop), nenhum pendente nem falho. De d1821aaf a abade182 o diff é só `docs/reviews/`, `docs/qa/` e `docs/security/` (E14.794).
