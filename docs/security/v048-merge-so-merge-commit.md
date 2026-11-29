---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-merge-so-merge-commit
commit: fded344391e998cc7fb2ada1874d863cae03f2fe
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (E14.384, PR #1009, revalidação das voltas 1 e 2 no head fded3443)

- ci: fded344391e998cc7fb2ada1874d863cae03f2fe verde

Gatilhos: hook de controle protegido (`hooks/parecer.py`), guarda de merge (R-FLUXO, R-MAIN), regra com ID alterada (R-FLUXO, ADR 0012).

## Resumo
Revalidação por delta (`forge-check parecer delta`, intervalo `d08bfc54..fded3443`, sem o que veio da develop). No domínio entram só `docs/regras/R-FLUXO.md` e `docs/adr/0012-main-por-merge-commit.md`. Os testes e a prova do corpus ficam fora do domínio, mas foram lidos porque fecham A1 e A2 desta revisão. `hooks/parecer.py` não mudou desde a 1ª rodada, então a leitura da recusa feita no d08bfc54 continua valendo. O CI do head (run 46263961890, `headSha` fded3443) está verde: 16 checks passam e 5 são pulados por serem só de push na develop.

## Achados anteriores
- A1 (1ª rodada), fechado: `tests/test_hook_parecer.py:30` agora monta `AMBIENTE` com `ambiente_git.sem_manutencao`, e as chamadas de `:59`, `:72`, `:120` e `:125` usam esse ambiente. A sonda S1 da 1ª rodada, rodada de novo aqui, dá OK.
- A2 (1ª rodada), fechado: `tests/apoio_volta_unica.py:240` leva a medida do interpretador a 6092831 (+2260). O motivo está em `:236` e a prova em `tests/provas/v0479-corpus-custo.md` ("MERGE-SO-MERGE-COMMIT-NA-DEVELOP"). Os +2260 batem com o que medi no d08bfc54 sobre a base (6092245 contra 6089985), então o aumento é só o custo da mudança. O total acumulado fica em 0,379%, abaixo de 0,5%, como a autorização do dono de 27/11 permite. Ruído e subprocessos (4607, teto 4631) não mudam. A sonda S2, rodada de novo aqui, dá OK. É uma medida do código novo: nenhuma guarda fica mais fraca.
- A3 (1ª rodada, recomendado fora do diff): segue como cartão (`bin/forge-fechar:223` com `--merge`), cuidado em outro PR. Não muda nesta rodada (G1.2).

## Delta lido no domínio
- `docs/regras/R-FLUXO.md:18`: os métodos de merge passam a ser `develop` e `homolog` por merge commit e `main` por merge commit, mesclada pelo usuário. A regra fica mais estrita na `develop` (proíbe o squash) e igual na `homolog` e na `main`. Não afrouxa outra guarda. O `R-MAIN` continua intacto: só o usuário mescla a `main` (`:17`).
- `docs/adr/0012-main-por-merge-commit.md:38-39`: a nota datada cita a DECISÃO DO DONO de 29/11 09:05, que confere com o bloco do pedido v048. O texto anterior fica e é marcado sem efeito só no ponto da `develop` por squash. A nota traz um critério de reversão. A consequência de segurança nova é que os commits das branches de trabalho chegam à `main`, o que tira a garantia da ADR 0008 de que a `main` só tem commits do usuário. A nota reconhece isso e põe "commit de identidade de teste na `main`" como critério de reversão. É uma decisão do dono, já registrada, e não é achado.
- O título do PR traz `[afrouxa-regra: R-FLUXO e ADR 0012 ...]` com o motivo, como pede a proteção das regras com ID.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: `forge-check parecer delta`, leitura estática do delta, `gh pr checks`/`gh run view` do head, e de novo os testes `tests.test_ambiente_git.LeituraEstatica.test_nenhum_modulo_roda_git_sem_o_ponto_unico`, `tests.test_hook_parecer` (7 testes, OK) e `tests.test_hooks_volta_corpus.CorpusDaVoltaUnica.test_corpus_nos_dois_hooks` (OK). Não usei `gitleaks`, `zizmor` nem `actionlint`, porque o delta não toca segredo nem workflow.
