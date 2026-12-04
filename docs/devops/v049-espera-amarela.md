---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-espera-amarela
commit: ba62f476c8b125f00cc32d6bc342a0a246d9deac
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-04
---
# Review de devops: v049-espera-amarela (PR 1166, E1.95), revalidação da volta 1 (E1.117)

## Detalhes
- ci: ba62f476c8b125f00cc32d6bc342a0a246d9deac verde

Revalidação só do delta da volta 1, `7feffe03..ba62f476`: no domínio de devops mudou apenas `bin/forge-vigiar-ci` (os testes `tests/test_vigiar_ci.py` e o mutante `tests/mutantes/v049-espera-amarela.json` são do QA). Nada em `.github/` mudou desde o parecer anterior, que segue valendo para `ci.yml`, `catraca.yml` e `espera.yml` (permissões, ações, custo, `R-MAIN`, `R-VERIFY`).

- `bin/forge-vigiar-ci` passa a ler o sufixo `espera=` do `ci.yml` e do `catraca.yml` e os contextos `export CONTEXTO=` do `espera.yml`, em vez de constante duplicada: fonte única, conferida contra os workflows reais (`ci.yml:675`, `catraca.yml:69`, `espera.yml:56-57`).
- Leitura só de arquivo local, por regex com captura literal; nada vai a `run:` nem a shell. Espera duplicada (ambígua) não vale e deixa o exigido ausente; workflow ilegível dá `fim=erro` e rc 2, sem aprovar por omissão. Falha fechada, sem custo (`R-CUSTO`).
- O status pendente `bateria (espera parecer)` não segura o vigia, e o nome de espera do job nunca cobre o exigido (`fim=espera`, rc 3): o check exigido continua barrando.
- Testes só do item, rodados à mão: `python3 -m unittest tests.test_vigiar_ci` 36 OK. Mutante não rodado: trabalho leve e carga da máquina; o CI do head cobre a suíte.
- CI do `ba62f476` (run de `CI`): concluído com sucesso, e2e incluso; só os pulados de `push na develop` e `cobertura (informativa)`, esperados em PR. `catraca` e `catraca (conferência)` falharam, como previsto, por esperarem o rótulo do dono. O head remoto atual (`72da71a8`) só acrescenta `docs/reviews/` e `docs/qa/`.
- `actionlint` e `zizmor` ausentes nesta máquina; sem mudança de workflow, não se aplica ao delta. Instalação é de `scripts/preparar-estacao.sh`.

## Achados
- A1 (recomendado) .github/workflows/espera.yml:56 · `job=` repete o nome do job de `ci.yml` e `catraca.yml`, um terceiro lugar a manter; o teste de `test_ci_workflow.py` prende a igualdade, então só vira cartão depois do merge se o nome mudar de novo.
