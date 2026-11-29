---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-ci-sem-repetir
commit: 4f0860d7cde7e53f5e601f0ff3bbe12f5947c31f
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 E14.504 (CI-SEM-REPETIR), PR #1015, revalidação da volta 2 até 4f0860d7

## Gatilhos
Gatilhos: workflow de CI (o passo que decide pular a suíte exigida), controle do Forge (check exigido `bateria`)

- ci: 4f0860d7cde7e53f5e601f0ff3bbe12f5947c31f vermelho (run 46293729949: suíte parte 4/5 em failure, `test_forge_mutante.ConferirTodas` com `tests/mutantes/v048-ci-sem-repetir.json: M8`; as outras 4 partes, a bateria de passos e as verificações longas em success)

## Achados
- A1 (bloqueante) .github/workflows/ci.yml:283 · a linha nova quebrou o M8 da spec 1 (tests/mutantes/v048-ci-sem-repetir.json:76), que procura `|| grep -rqF -- "$f" tests/; then`: a guarda da citação fica sem mutante que a prove e o CI do Revisar-sha está vermelho (S1).

## Sondas
- S1 · cópia do 4f0860d7, `python3 -m unittest tests.test_forge_mutante.ConferirTodas.test_toda_spec_do_forge_confere_com_a_fonte_fora_as_pendentes` · espera: OK · obtido: FAILED (failures=1), o mesmo do run 46293729949 parte 4/5

## Detalhe dos achados
Delta lido: `forge-check parecer delta` no intervalo 3c0992b5..4f0860d7. No domínio, só `.github/workflows/ci.yml` (linhas 279-285, lidas com o passo inteiro de 269-295). Fora do domínio: `tests/test_ci_workflow.py`, `tests/mutantes/v048-ci-sem-repetir-2.json` e `docs/devops/ci-tempos.md`. Li o teste do workflow porque ele prova o controle, e conferi a spec 1 porque o CI a acusou.

Estado dos achados anteriores (parecer de 3c0992b5, no git):
- **A1 anterior (citação em tests/ só pelo nome): corrigido.** A ci.yml:283 confere também `grep -rqF -- "${f##*/}" tests/`, e o nome contém o caminho inteiro. Rodei o laço da ci.yml:280-285 contra o `tests/` real do head: `docs/security/release-0.47.15.md` e `docs/security/heredoc-donos.md` dão `so_parecer=false`, e um parecer novo sem citação dá `true`. Um nome curto citado só em fixture roda a suíte, o que é falha fechada e custa só tempo. Nenhum teste de `tests/` varre as pastas de parecer por glob. As varreduras gerais (neutralidade, referências, antiduplicação) continuam no passo da ci.yml:429-431, que roda quando a suíte é reaproveitada. O teste `test_arquivo_citado_so_pelo_nome_roda_a_suite` (`tests/test_ci_workflow.py:125`) mata o mutante que remove a busca pelo nome: com ele, FAILED.
- **Falha do git diff (A5 do review): fechada.** `lista=$(git diff ...) || so_parecer=false` vem antes do laço, e o laço sai na primeira volta se `so_parecer` já for falso (ci.yml:280-282). No shell padrão do passo (`-e`), o `||` não aborta. A troca da substituição de processo pela string do laço também fecha um caso que antes passava: com o diff vazio (mesma árvore), o laço antigo não rodava nenhuma volta e deixava `so_parecer=true`. Agora a linha vazia falha o padrão e deixa `false`. `test_git_diff_que_falha_deixa_a_prova_falsa` (`tests/test_ci_workflow.py:129`) mata o mutante que volta ao laço antigo: com ele, FAILED.
- Nenhuma permissão, segredo, ação ou consulta à API nova no delta. `R-CUSTO` não é afetado.

A1 desta rodada: a mudança da ci.yml:283 acrescentou texto entre `tests/` e `; then`. O `de` do M8 da spec 1 (`tests/mutantes/v048-ci-sem-repetir.json:76-80`) não casa mais com a fonte, e `ConferirTodas` reprova. Não é um caminho de ataque. É um defeito provado na prova do controle com gatilho: a guarda da citação pelo caminho inteiro fica sem mutante vivo, e o check exigido fica vermelho. Severidade: baixa no risco e bloqueante pelo CI vermelho do Revisar-sha. Correção mínima: trocar o `de` do M8 por `|| grep -rqF -- "$f" tests/ ||` e o `para` por `||`, ou por outra troca que case uma vez com a ci.yml:283 e seja morta por `test_qualquer_outro_caminho_roda_a_suite_inteira`. Também vale conferir que os outros mutantes das duas specs ainda casam com a fonte. Esforço P. Dono: devops-engineer, autor do E14.492.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usei o git, a biblioteca padrão e o `gh` só para ler o run, os jobs e o log do job que falhou. Os mutantes e as sondas rodaram numa cópia descartável. O linter e o auditor de workflows não estão no PATH (lacuna registrada). Não rodei o detector de segredos, porque o delta não traz credencial.
