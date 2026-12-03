---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-g2-c2-catraca
commit: cf9d92f79fc2a8c9deba7036a253126b151f00fb
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-03
---
# Review: v049 (E1.35, PR 1160, corte C2 do G2)

Diff revisado: `88c4886e..cf9d92f7` (2 commits, 3 arquivos, +19 −1).

## CI
- ci: cf9d92f79fc2a8c9deba7036a253126b151f00fb verde

`gh pr checks 1160` no head cf9d92f7: runs 47204235518 (CI) e 47204235153 (Catraca), `headSha` cf9d92f7, `conclusion: success`; suíte 10/10, instalação (python 3.14), teto de pulados, verificações longas e `catraca (conferência)` em pass. Pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo (PARECER-LE-O-CI); a suíte inteira não foi rodada aqui.

## Leitura
- `.github/workflows/catraca.yml:8`: `ready_for_review` somado aos tipos do `pull_request`. O job não lê `github.event.action` nem `draft`; o evento só dispara de novo a mesma conferência sobre o mesmo head, sob o grupo de concorrência único por PR com `cancel-in-progress: false`. Continua só `pull_request` (sem o de contexto da base) e só leitura. Faz o que o C2 pede, nem mais.
- `.github/workflows/ci.yml:26` intocado: o CI pesado não roda no evento novo (R-CUSTO), e o teste P5 o prende.
- `tests/test_ci_workflow.py:192-205`: dois testes de comportamento do arquivo de configuração (a lista de tipos é lida e comparada por item, não por substring da fonte inteira). Guardas de código mudadas: nenhuma (só a lista de gatilhos), sem mutante declarado a exigir.
- `changelog.d/v049-g2-c2-catraca.md`: fragmento presente, seção `Alterado`.
- Tamanho (H1): 1 linha de código, um comportamento.
- Commits: Conventional Commits em português, um por mudança.
- Segurança e custo de pipeline: pareceres do `security-engineer` (E1.37) e do `devops-engineer` (E1.38), citados, não refeitos.

## Mutantes
Carga 6.38 (< 8). Sondas à mão numa cópia em `$TMPDIR` com os dois testes novos (`python3 -m unittest tests.test_ci_workflow.CatracaNoReadyForReview`):
- M1: `ready_for_review` tirado do `catraca.yml` · `test_p5_catraca_roda_no_ready_for_review` FAIL (morto).
- M2: `ready_for_review` posto no `ci.yml` · `test_p5_ci_nao_roda_no_ready_for_review` FAIL (morto).
No head, os 2 testes passam (OK).

## Parecer
Aprovado. Mudança de uma linha no gatilho da catraca, presa pelos dois testes P5 (os dois mutantes morrem), CI do head verde.
