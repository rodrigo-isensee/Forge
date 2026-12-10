---
tipo: revisao-devops
contrato: 1
pedido: release-0.49.3
branch: melhoria/v049-marca-0493
commit: 29746b458cbd5d5c36d6cac3e1e47a62ad729725
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-08
---
# Review de devops: release-0.49.3

Escopo: marca da 0.49.3 e a leva inteira contra a `main` (`origin/main..e97f0986`, 155 arquivos), PR 1322, para a promoção develop para homolog e o PR homolog para main (E2.3).

- ci: 29746b458cbd5d5c36d6cac3e1e47a62ad729725 verde via 57a577cfb713131de56b08d1cda815cd3d6cf776

## O que a leva muda no CI
- `.github/`: nenhum arquivo muda contra a `main` (workflows, Dependabot e modelos intactos). Sem mudança de permissões, ações de terceiros, segredos, cache, `concurrency` ou retenção; nada para `actionlint`/`zizmor` avaliar.
- Pre-push e `.githooks/`: nenhum arquivo muda; o envio leve e os bloqueios seguem como na `main`.
- Hooks de máquina (`hooks/agentes.py`, `hooks/conformidade.py`): endurecem. O vigia de agentes só encerra por tempo o registro da sessão do hook; o hook de conformidade passa a negar o atalho físico para HEAD, refs e `packed-refs` (inclusive de `worktrees/<n>/`). Nenhum afrouxamento.
- Scripts de CI e ferramentas (`bin/forge-testes`, `forge-mutante`, `forge-check`, `forge-copia`, `forge-abrir-pr`, `forge-atualizar`, `forge-fechar`, `forge_voltas.py`, `forge_erros.py`, `scripts/placar-mutacao.py`): varredura do diff sem `--no-verify`, `continue-on-error`, `[skip ci]`, chamada de rede nova nem serviço pago. O único `--force` no diff é texto de documentação ("sem --force"). `R-CUSTO`, `R-VERIFY` e `R-MAIN` preservadas.

## Checks exigidos e promoção
- Versão: `plugin.json` em 0.49.3 e `CHANGELOG.md` com a entrada `[0.49.3] - 2026-12-08`; `[Não publicado]` vazio (fragmentos juntados).
- Checks do PR 1322 no head `e97f0986`: todos verdes (bateria em passos, python 3.14, verificações longas, suíte 10/10 partes, teto de pulados, instalação, árvore já provada, catraca e conferência, obsoletas). Fora do critério, como o brief prevê: `bateria (espera parecer)`, pendente à espera do parecer. Os `skipping` são jobs só de push na develop.
- Os três runs do head (CI, Catraca, Obsoletas) concluídos com sucesso. A suíte mais lenta fica em 6m53s por parte, com o paralelismo de 10 partes.
- Promoção: a base do PR 1322 é `develop` (o brief fala em leva contra a `main`, e o diff foi lido assim). Para homolog e depois `main`, valem o portão verde no sha do candidato, "Nada pula degrau" e o check de versão nova com `CHANGELOG` fechado; o merge em `main` é do dono (`R-MAIN`). Nada neste parecer pede alteração de proteção, ruleset, segredo ou `environment` (`R-CONFORMIDADE`).
- Rollback: reimplantar a 0.49.2; a leva não traz migração.

## Ferramentas
`actionlint` e `zizmor` não foram necessários: nenhum workflow mudou.

## Revalidação (E2.9): delta e97f0986..57a577cf
- Delta: merge da develop com os PRs 1321 e 1323 (bin/forge-copia, testes, mutantes e os pareceres deles) e o commit 29746b45, que juntou os dois fragmentos na 0.49.3; os commits seguintes só gravam pareceres.
- .github/, .githooks/, hooks/ e scripts/ não mudam no delta; só bin/forge-copia e testes. Varredura do diff: sem --no-verify, continue-on-error, [skip ci], rede nova nem serviço pago (o único --force é texto de ajuda, "sem --force"). R-CUSTO, R-VERIFY e R-MAIN preservadas.
- CHANGELOG.md: [Não publicado] vazio, entrada [0.49.3] - 2026-12-08 com 22 itens; changelog.d/ só com o README.md; plugin.json em 0.49.3.
- CI do head 57a577cf (run 48088460003) todo verde, 10/10 partes da suíte inclusas; Catraca e Obsoletas verdes. O diff de 29746b45 até o head é só docs/qa/, docs/reviews/ e docs/security/ (G3.7).
- Este parecer supera o anterior (commit e97f0986).
