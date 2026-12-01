---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-suite-10-partes
commit: c547c03a918f52a1750c411f243e61a8ed712078
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (PR 1085, suíte em 10 partes)

Escopo: diff `origin/develop...c547c03` (16 arquivos); lidos em detalhe `.github/workflows/ci.yml`, `bin/forge-check` (`JOBS_DO_AGREGADOR`), `scripts/ci-reaproveita.py` e o consumo em `scripts/suite-partes.py`.

- ci: c547c03a918f52a1750c411f243e61a8ed712078 verde

## Gatilhos
Gatilhos: CI/workflow, controle da fábrica (prova de entrega e agregador do check exigido), conforme `docs/regras/R-SEGURANCA.md`.

## Detalhe dos achados
Sem achado de segurança.

- **Permissão, ação, segredo, gatilho:** o diff do `ci.yml` não acrescenta nem altera linha de `permissions:`, `uses:`, `secrets.`, `runs-on` nem evento; só troca a matriz `parte` de 5 para 10 (`.github/workflows/ci.yml:94`, `:336`), o `--parte K/10`, o `--somar-pulados 10` e textos.
- **Custo (`R-CUSTO`, `.claude/CLAUDE.md`, "Regras invioláveis"):** o repositório é público (`gh repo view` dá `PUBLIC`), em que os minutos de runner padrão do Actions não são cobrados; 5 jobs a mais por run, sem serviço pago.
- **Agregador `bateria`:** segue com `needs: [bateria, pareceres, verificacoes, partes-doze, pulados-doze]` e o resultado da matriz `partes-doze` só é `success` com as 10 pernas verdes; o teto de pulados (`scripts/suite-partes.py:446`) falha fechado se faltar o arquivo de qualquer parte de 1 a 10. Idem no push da develop (`rapida`, com `rapida-partes-doze` de 10 pernas).
- **Prova de entrega:** `JOBS_DO_AGREGADOR` (`bin/forge-check:11210`) lista literalmente as 10 partes `K/10`, o teto e os dois jobs de passos, batendo com os nomes do run de c547c03 (23 jobs, as 10 partes em success). Um nome `K/5` antigo não satisfaz mais a lista (exige cada nome em pass).
- **Reaproveitamento (CI-SEM-REPETIR):** `scripts/ci-reaproveita.py:12` casa só `parte ([1-9]|10)/10` e o teto, contando nomes distintos; o workflow exige `verdes = 11` (`.github/workflows/ci.yml:295`), isto é, todas as partes e o teto. Run antigo de 5 partes dá no máximo 1 e não reaproveita (falha fechada). O run tem 23 jobs, abaixo do `per_page=100`.
- Observação de estilo, para o `tech-lead` (não é de segurança): comentários ainda falam em "um quinto" e "5 pernas" em `.github/workflows/ci.yml:83`, `:84`, `:156` e `:182`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodados localmente `tests.test_suite_partes`, `tests.test_forge_pronto` e `tests.test_ci_workflow` (113 testes, OK); a suíte inteira vale pelo CI citado. Ferramentas de varredura de workflow não usadas: o diff não toca permissão, ação nem segredo.
