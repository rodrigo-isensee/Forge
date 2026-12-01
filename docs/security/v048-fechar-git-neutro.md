---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-fechar-git-neutro
commit: 2fd598fe93530e614bc960ed76282456a5f3ea9e
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (melhoria/v048-fechar-git-neutro, PR 1095, revalidação da volta 2)

Gatilhos: execução de comando pela config de repositório do agente fora do sandbox (SEG-GIT-FORA-DO-SANDBOX), envio com ganchos (R-VERIFY, docs/regras/R-LIMITES.md "## R-VERIFY").

Lido (volta por delta, R-REVIEW em docs/regras/R-REVIEW.md): `forge-check parecer delta` de 7f1034d8..2fd598fe. No domínio: bin/forge-fechar, tests/test_fechar.py, tests/test_fechar_git_neutro.py. De 7d33d981 a 2fd598fe só mudam tests/mutantes/*.json e os pareceres de review e QA, fora do domínio; nada de bin/ mudou desde a correção.

Achados anteriores:
- A1 (bloqueante): resolvido. O `status` dos clones roda com `--ignore-submodules=all`, e `preso_na_copia` conta como preso o clone com `.git/modules` ou gitlink (160000) no índice (bin/forge-fechar:800-801). A S1 virou caso de tests/test_fechar_git_neutro.py e passa.
- A2 (bloqueante): resolvido. Fora do envio e de `fetch`/`ls-remote`, o `git_amb` leva `GIT_NO_LAZY_FETCH=1` e `GIT_ALLOW_PROTOCOL=none` (bin/forge-fechar:130). A S2 virou caso do mesmo arquivo e passa.

O que a 1ª rodada conferiu sem achado (envio com o pre-push ativo, R-VERIFY; guarda do `GIT_CONFIG_COUNT`) segue válido: o delta não toca o caminho de envio (bin/forge-fechar:128) nem a guarda.

Cartão, fora do delta, mantido (dono: o de bin/forge-check): o `git_sem_filtros` do forge-check tem a mesma lacuna de A1, a conferir com a S1.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodei tests/test_fechar_git_neutro.py no head 2fd598fe (9 testes, OK). A suíte inteira roda só no CI: run 46627268709 no head 2fd598fe, com todos os jobs de suíte, passos, verificações longas e instalação verdes. O único vermelho é `bateria (pareceres)`, a catraca que espera os pareceres (R-REVIEW), e o `bateria` que a agrega. Faltam no PATH, como lacuna registrada: gitleaks, osv-scanner, Semgrep CE, zizmor e actionlint; nada foi instalado (R-CUSTO, docs/regras/R-LIMITES.md "## R-CUSTO"). O diff não toca workflow nem dependência.

- ci: 2fd598fe93530e614bc960ed76282456a5f3ea9e verde
