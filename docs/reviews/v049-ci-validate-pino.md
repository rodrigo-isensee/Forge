---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-ci-validate-pino
commit: 829ebe436123a183c128aa9afd2c3116bd9cec35
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049, CI-VALIDATE-PINO-ESCONDE-AVISO (E1.539, review E1.547, revalidação E1.660)

PR #1253 (rascunho), head 829ebe43 (código em b6b0d86e; 829ebe43 só reescreve o parecer de devops). Autor: forge:devops-engineer.

- ci: 829ebe436123a183c128aa9afd2c3116bd9cec35 verde
- classe: C (protegido da catraca `.github/workflows/ci.yml`); review, QA, devops e segurança.
- delta lido: `forge-check parecer delta docs/reviews/v049-ci-validate-pino.md`, intervalo c4dea821..829ebe43, no domínio `.github/workflows/ci.yml`, `tests/mutantes/v049-ci-validate-pino.json` e `tests/test_ci_validate_pino.py`; fora dele, só `docs/devops/v049-ci-validate-pino.md` (A4).

## O que conferi (só o delta)
- Passo (ci.yml:597-606): o aviso de bin/ agora tem de ser a 3.ª linha do único bloco `⚠ Found 1 warning:` (`grep -x -A2 | sed -n 3p`) e o rc tem de ser 1; o resto igual. `shellcheck` do `run:` extraído pelo próprio teste: limpo. No CI do head (run 47586339343, job `bateria (passos)`), a 2.1.337 real imprime o cabeçalho, uma linha vazia e o aviso de bin/ na 3.ª linha, e o passo passa com a anotação.
- A1 fechado: `test_dois_blocos_de_um_aviso_reprovam` é a S2; nela só ci.yml:598 reprova (com M1, :599 lê o bin/ na 3.ª linha do primeiro bloco, :600 não casa, rc 1 e a última linha batem), e M1 aponta a ele.
- A2 fechado: M5 (:600, teste S3 `test_aviso_de_bin_com_erro_real_reprova`), M6 (:601, rc 2), M7 (:597, `test_validacao_limpa_passa`), M8 (:605, `test_outro_aviso_sozinho_reprova`); M2 refeito para a cláusula nova, com `test_aviso_de_bin_longe_do_cabecalho_reprova`, em que só :599 reprova. Oito mutantes, um por linha de guarda; pelo traçado, cada um cai no teste apontado. O `de` de todos os mutantes de `ci.yml` (esta spec e as outras de `tests/mutantes/`) casa uma vez no head. Nenhum mutante rodado localmente (ordem do brief; rodam no CI).
- S1 não virou teste, como pedido: `test_outro_aviso_junto_do_de_bin_reprova` segue, sem mutante apontado a ele.
- A3 fechado: `rodar_passo` (tests/test_ci_validate_pino.py:40) passa só PATH, RUNNER_TEMP, HOME e LANG.
- A4 fechado: os três achados do parecer de devops trazem `arquivo:linha` (docs/devops/v049-ci-validate-pino.md:29-31).
- Testes afetados, um por vez: `python3 -m unittest tests.test_ci_validate_pino` → 12 OK; `tests.test_ci_local.InstalacaoDoCliTest` → 1 OK.
- Defeito novo no delta: nenhum. O rótulo `afrouxa-regra` do `.github/` é do dono e não reprova (o check `catraca (espera rótulo)` aguarda por ele).

## Parecer
Aprovado. A1 a A4 fecharam no delta: cada guarda do passo tem teste em que só ela reprova e um mutante declarado, o subprocesso roda com ambiente limpo e o parecer de devops está no formato. CI do head verde, fora `bateria (espera parecer)` e `catraca (espera rótulo)`.
