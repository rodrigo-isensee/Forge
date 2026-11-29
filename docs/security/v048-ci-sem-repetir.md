---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-ci-sem-repetir
commit: a55f240f6ab5cc3cda108d0d6525d65c5413e07e
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 E14.587 (CI-SEM-REPETIR), PR #1015, revalidação da volta 3 até a55f240f

## Gatilhos
Gatilhos: workflow de CI (o passo que decide pular a suíte exigida), controle do Forge (check exigido `bateria`)

- ci: a55f240f6ab5cc3cda108d0d6525d65c5413e07e verde (run 46298278395: as 5 partes da suíte, o teto de pulados, a bateria de passos, as verificações longas, a instalação e a árvore provada em success)

## Detalhe
Delta lido: `forge-check parecer delta` no intervalo 4f0860d7..a55f240f (o 399bd85e no meio é só o parecer anterior). No domínio, só `.github/workflows/ci.yml:279-284`, lido com o passo inteiro (269-295). Fora do domínio: `tests/test_ci_workflow.py` e as duas specs de mutantes. Li os três porque provam o controle.

Estado do achado anterior (parecer de 4f0860d7, no git):
- **A1 (M8 da spec 1 sem casar com a fonte, CI vermelho): corrigido.** O `de` do M8 agora é ` || grep -rqF -- "${f##*/}" tests/; then` e casa com a ci.yml:282. Rodei `forge-mutante --ids M8`: morreu. O CI do head está verde, inclusive a parte 4/5 que reprovava.

O delta pode enganar a guarda para pular a suíte? Não:
- **A busca só pelo nome (ci.yml:282)** substitui as duas buscas. O nome é um trecho do caminho, então toda linha de `tests/` que cita o caminho também cita o nome. A busca nova pega tudo o que a antiga pegava. É mais larga, e o erro dela é rodar a suíte à toa (falha fechada).
- **A saída do `break` no começo do laço** não reabre nada. `so_parecer` só passa de `true` para `false`, nunca volta. Se o `git diff` falhar, o laço roda à toa, mas a prova continua falsa. O M28 novo (`|| so_parecer=false` trocado por `|| true`) morreu no `forge-mutante`. O teste `test_git_diff_que_imprime_um_parecer_e_sai_com_1_deixa_a_prova_falsa` usa um git falso que imprime um parecer e sai com 1. A prova ficou falsa.
- **Equivalência declarada no M5** (o `git cat-file -e` trocado por `true`): conferi com uma sonda local. O `git diff` contra o SHA zero e contra um SHA ausente sai com 128, e a falha fechada deixa a prova falsa. Um tree-ish passaria pelo diff sem o `cat-file`, mas o `ANTES` vem de `github.event.before`, que o GitHub preenche com um SHA de commit (ou zeros). Nenhum autor de PR escolhe esse valor. Portanto, a declaração vale para as entradas reais.
- O delta não traz permissão, segredo, ação, consulta à API ou gatilho de evento novo. `R-CUSTO` não é afetado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usei o git, a biblioteca padrão, o `forge-mutante` (M8 e M28) e `python3 -m unittest tests.test_ci_workflow` (11 testes, OK) na cópia de revisão, e o `gh` só para ler os checks e o run. O linter e o auditor de workflows não estão no PATH (lacuna registrada). Não rodei o detector de segredos, porque o delta não traz credencial.
