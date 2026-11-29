---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-merge-so-merge-commit
commit: d08bfc5434a14f52ced35ac66e392993849b8c27
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (E14.363, PR #1009, 1ª rodada no head d08bfc54)

- ci: d08bfc5434a14f52ced35ac66e392993849b8c27 vermelho (suíte partes 3/5 e 4/5; run 46253701584)

Gatilhos: hook de controle protegido (`hooks/parecer.py`), guarda de merge (R-FLUXO, R-MAIN, R-CONTRIB).

## Resumo
A leitura dos métodos (`hooks/parecer.py:363`) e a recusa (`hooks/parecer.py:385`) estão corretas do ponto de vista da segurança. As variações de grafia testadas recusam: ordem das opções, `-s`/`-r`, grupos `-ds`/`-sd`, `--squash=true|TRUE|T|1`, `-s=true`, opção antes do `pr` (`gh --squash=true pr merge`, `gh pr --rebase=1 merge`), caminho absoluto do programa, `GH_REPO=`, alias do gh com `--squash` na expansão ou na chamada, `--auto`/`--admin` juntos. O valor de opção valorada (`-b -s`, `-bs`) e o que vem depois do `--` não contam como método, o mesmo que o gh faz. A recusa fica depois do `verificar` (`hooks/parecer.py:1233`), e na promoção (`:1227`) ela só acrescenta recusa: nenhuma guarda anterior ficou mais fraca. O `gh api` de merge continua recusado por inteiro (`merge_por_api`). O merge sem método só avisa, como o cartão E14.306 permite ("recusa ou avisa"), e o gh fora de terminal recusa o merge sem método. O aviso sai como `systemMessage` sem `permissionDecision` e não libera nada. Mesmo assim, o parecer reprova: o CI do Revisar-sha está vermelho por dois defeitos do PR, os dois reproduzidos aqui (A1, A2).

## Achados
- A1 (bloqueante) tests/test_hook_parecer.py:110 · o teste novo roda o git com `AMBIENTE_GIT`, que não é montado com `sem_manutencao` (também em :50 e :115); `test_ambiente_git` reprova na parte 3/5 do CI e aqui (S1)
- A2 (bloqueante) hooks/parecer.py:363 · o corpus dos hooks passa do teto de trabalho do interpretador: 6092245 contra o teto de 6089985 (`tests/apoio_volta_unica.py:233`), com ruído 0; a base 1bc33680 passa (S2, S3); parte 4/5 do CI
- A3 (recomendado) bin/forge-fechar:223 · o caminho oficial de integração mescla na develop com `metodo=--squash` por subprocesso, que o hook não vê; a ordem MERGE-SO-MERGE-COMMIT segue descumprida no fluxo do tech-lead. Fora do diff: vira cartão (forge-fechar com `--merge`)

## Sondas
- S1 · python3 -m unittest tests.test_ambiente_git.LeituraEstatica.test_nenhum_modulo_roda_git_sem_o_ponto_unico · espera: OK · obtido: FAILED, test_hook_parecer.py:50, :110 e :115 sem sem_manutencao
- S2 · python3 -m unittest tests.test_hooks_volta_corpus.CorpusDaVoltaUnica.test_corpus_nos_dois_hooks (head d08bfc54) · espera: OK · obtido: FAILED, 6092245 interpretador acima do teto de 6089985
- S3 · o mesmo teste na árvore da base 1bc336800b4f62a03511909c466e87de80d081bf (git archive) · espera: OK · obtido: OK

## Detalhe dos achados
**A1.** Evidência: `tests/test_hook_parecer.py:50`, `:110`, `:115`. O git dos testes precisa do ambiente do ponto único, montado com `sem_manutencao`, para não disparar manutenção automática (a regra que `test_ambiente_git` protege). Severidade: baixa (só nos testes), mas o CI fica vermelho e isso bloqueia o merge. Correção mínima: montar o ambiente desses testes pelo mesmo utilitário que os outros módulos usam (com `sem_manutencao`). Esforço: P. Dono: tech-lead (autor).

**A2.** Evidência: o custo novo por decisão de `gh pr merge` (`metodos_do_merge` em `hooks/parecer.py:363`, `so_merge_commit` em `:385` e o laço dos `AVISOS` em `:1318`). Na base, o corpus cabe na medida; no head, passa dela em cerca de 2260 passos. O teto de trabalho do hook existe para que ele decida dentro do prazo. Prazo vencido falha fechado, então não abre nada, mas trava o fluxo. Severidade: baixa. Correção mínima: medir de novo e registrar `MEDIDA_DO_CORPUS["interpretador"]` em `tests/apoio_volta_unica.py:233`, com o motivo do custo novo no commit (subir uma medida não afrouxa uma regra de segurança, é a medida do código novo), ou reduzir os passos. Esforço: P. Dono: tech-lead.

**A3.** Evidência: `bin/forge-fechar:223` (`origin/develop) alvo=develop; metodo=--squash`), também em `origin/develop`. Caminho: o tech-lead integra pelo `forge-fechar` (o histórico do pedido registra "integrado pelo forge-fechar, squash"). O `gh pr merge --squash` roda dentro do script, e o PreToolUse só vê a chamada `forge-fechar`. A recusa nova não pega esse caminho. Isso não abre nada que antes era barrado, porque o script já fazia squash, mas a ordem do dono só fica cumprida de fato quando o script usar `--merge`. Severidade: baixa (é integridade da conferência, não exploração). Correção mínima: em `bin/forge-fechar:223`, trocar para `metodo=--merge` e ajustar o comentário de `:16` e `:1055`. Esforço: P. Dono: tech-lead. Fica fora do diff deste PR, por isso vira cartão (G1.2) e não bloqueia esta rodada.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática do diff `1bc33680..d08bfc54`, sondas locais de `analisar` e `alias_do_gh` (42 grafias, todas como esperado) e os testes acima. Não usei `gitleaks`, `zizmor` nem `actionlint`: a mudança não toca segredo nem workflow.
