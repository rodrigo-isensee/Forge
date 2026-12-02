---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-abrir-pr-rotulo-depois
commit: 28881621d58c9df9694e3929e8c4e48e3d169684
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-02
---
# Review: v048 (E14.1408, PR 1139, 1.ª rodada no head 28881621)

Escopo lido: `git diff 351dd093..28881621` (Base-sha do brief): `bin/forge-abrir-pr` (+31 -9), `tests/test_forge_abrir_pr.py`, `tests/mutantes/v048-abrir-pr-rotulo-depois.json`, `changelog.d/v048-abrir-pr-rotulo-depois.md`. Item do defeito ABRIR-PR-ROTULO-ANTES-DO-PR (E14.1396). Tamanho dentro do teto H1, com um comportamento só.

## Verificação
- ci: 28881621d58c9df9694e3929e8c4e48e3d169684 vermelho. `gh pr checks 1139`: `suíte (python 3.12, parte 6/10)` fail (run 46912770531, job 143572641987) e, por consequência, `bateria` fail. As outras partes, `catraca (conferência)` e `instalação` passaram.
- Falha: `test_forge_mutante.ConferirTodas.test_toda_spec_do_forge_confere_com_a_fonte_fora_as_pendentes`, com as specs `v048-abrir-pr-arquivos-2.json: N3`, `v048-abrir-pr-arquivos.json: M1` e `M8`. Reproduzido localmente com `bin/forge-mutante --conferir --todas`: o `de` dessas specs aparece 0 vezes em `bin/forge-abrir-pr`. O diff reescreveu as três linhas (`if sem_selo:`, `if brief is not None else []` e `or n in derivados)]`) sem realinhar as specs anteriores. O `--conferir --base` do autor só confere as specs do diff e por isso não viu a falha.
- Suíte do item: `python3 -m unittest test_forge_abrir_pr` (pasta `tests/`), 34 testes OK.
- Mutantes: `bin/forge-mutante --base 351dd093 tests/mutantes/v048-abrir-pr-rotulo-depois.json`, com M1 a M7 mortos (linhas 67, 68, 78, 99, 109, 201 e 202). Há um mutante por guarda mudada.

## Nada afrouxa (pedido do brief)
- Outras faltas da catraca continuam barrando. `so_falta_o_rotulo` (bin/forge-abrir-pr:65-68) só libera quando toda linha fora do prefixo `catraca:` é exatamente `msg_protegido(<arquivo>)` (`arquivo_da_violacao` exige igualdade total). Lista vazia é falsa e barra, assim como R-CUSTO, falha do git (`msg_falha_git`), qualquer violação do `pr-texto` e linhas `rotulados:`, que fecham por falha. O teste `test_outra_violacao_junto_do_protegido_barra_sem_gh` usa a catraca real.
- A catraca do CI segue exigindo o rótulo: o diff não toca `tests/catraca.py` nem os workflows, e a regra dos protegidos com o rótulo depois do último push fica como estava. O PR abre sempre em `--draft`.
- O patch do dono só isenta enquanto o arquivo não muda. `aplicados_pelo_dono` delega ao `isencao_do_dono` do `forge-check`, que exige o blob igual no head, e o git que falha não isenta (M5). O teste `test_arquivo_aplicado_pelo_dono_nao_acusa_e_mudado_depois_acusa` prova os dois lados, e o patch só é lido com o brief selado (M6).

## Achados
- A1 (bloqueante) tests/mutantes/v048-abrir-pr-arquivos.json:1 · CI vermelho no head (suíte 6/10): o diff reescreveu as linhas citadas no `de` de M1 e M8 desta spec e de N3 em v048-abrir-pr-arquivos-2.json, sem alinhá-las. Alinhe as três specs à fonte nova no mesmo commit e confira com `forge-mutante --conferir --todas`.

## Sondas
- S1 · bin/forge-mutante --conferir --todas no head 28881621 · espera: nenhuma spec de v048-abrir-pr-arquivos com `de` fora da fonte · obtido: N3, M1 e M8 com o trecho 0 vezes em bin/forge-abrir-pr

## Parecer
Reprovado só por A1: há defeito provado e o CI do head está vermelho. A lógica nova está correta e fecha por falha nos três pontos que o brief pede conferir. Para corrigir, basta atualizar o `de` (e o `para`, se precisar) das três specs antigas para o texto atual das linhas 109, 201 e 202 de `bin/forge-abrir-pr` e enviar. Na revalidação, leio só o delta.
