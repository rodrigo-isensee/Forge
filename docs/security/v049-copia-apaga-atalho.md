---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-apaga-atalho
commit: 3f38d1b173eed72206ccf9b22195ababb727c551
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-21
---
# Review de segurança: v049, PR 1642 (corte A3 do COPIA-APAGA-AO-ENVIAR), volta 1

Etapa E1.3254, revalidação depois da volta 1 (E1.3258). A rodada anterior (aprovado em `228758fd9`, com o A1 recomendado) fica no git, no commit `6e9c39b3e`. Delta lido: `forge-check parecer delta` de `228758fd9` a `3f38d1b17` deu `revalida: sim`. No domínio estão `scripts/jarvis` (+3) e `scripts/jarvis-forge` (+3). Fora do domínio, lidos como prova: `tests/test_jarvis_soltar.py` e `tests/mutantes/v049-copia-apaga-atalho-3.json` e `-4.json`.

## Gatilhos
Gatilhos: processo novo fora do sandbox que corre ao lado do sandbox vivo, remoção de pasta (pela ferramenta chamada), fila gravável pelo agente lida fora do sandbox.

## Achados

## Sondas

## Detalhe dos achados
**A1 da rodada anterior (A14a): corrigido.** Em `soltar_entregues`, a passada roda só se a forge-copia tiver `def retomaveis(` e o `hooks/agentes.py` tiver `def recusar_retomada_sem_copia(`. No `scripts/jarvis-forge:167-168`, os dois vêm da vigente. No `scripts/jarvis:207-208`, vêm da raiz do plugin (`${ferramenta_copia%/bin/forge-copia}`, a mesma do `pode_limpar`). O laço de fundo e a passada final do fechar passam pela mesma função, então a guarda cobre os dois. Um plugin ou uma vigente sem o M14 e o M10 não chama o `--entregues`, e a ordem "merge só depois do P5a e do P5b" passa a ser garantida pelo código. Na `origin/develop` (`2409765f6`), os dois marcadores são definições reais (`bin/forge-copia:1041`, `hooks/agentes.py:1053`, chamada em `:1837`), e os PRs 1645 e 1647 já estão mesclados. Com isso, a condição de merge da rodada anterior está cumprida.
Sobre a escolha de pôr a guarda em `soltar_entregues` e não em `pode_limpar`: é correta. O A14 trata só do `--entregues`. O `varrer --apagar` e o `--apagar --enviadas` do fechar já existiam e não dependem do M14 nem do M10. Pôr a guarda no `pode_limpar` desligaria a limpeza de sempre sem ganho de segurança. A guarda falha fechada: marcador renomeado ou arquivo ausente apenas desliga a passada.
Prova: `test_sem_os_marcadores_da_retomada_nao_chama`, nas duas classes e em três casos (sem `retomaveis`, sem `recusar_retomada_sem_copia`, sem `agentes.py`). Ele verifica que nem o laço nem o fechar chamam o `--entregues` e que o fechar de sempre continua rodando. Rodei aqui, em cópia no scratchpad, quatro sondas de mutação, cada uma tirando uma das quatro linhas novas. As quatro derrubam esse teste: as duas da forge-copia no caso "sem retomaveis", e as duas do `agentes.py` nos casos "sem recusar_retomada_sem_copia" e "sem agentes.py".

**Guardas do laço e trap (sem desvio novo).** As linhas `[ "$resto" -gt 0 ] || return 124` (`scripts/jarvis:180,184`; `scripts/jarvis-forge:149,154`), o `kill -0 $$` do laço (`scripts/jarvis:219`; `scripts/jarvis-forge:178`) e o `trap parar_soltar EXIT` não mudaram neste delta. Mudaram só os testes que os cobrem: `test_passada_final_que_come_o_teto_corta_o_fechar`, `test_atalho_morto_sem_trap_o_laco_sai_na_volta_seguinte`, `test_sinal_no_atalho_o_trap_mata_o_laco` e `test_fim_do_claude_para_o_laco_antes_da_limpeza`. Esses testes usam `start_new_session` e `killpg` só no grupo que eles próprios criam, com limpeza por `addCleanup`, sem efeito fora do tmp do teste. O `resto` vem do `FORGE_LIMPEZA_TETO`, que é validado (1 a 300) antes do uso. Reuso do PID do atalho morto manteria o laço vivo só até um fechar novo. Nesse caso ele roda apenas `soltar_entregues`, que segue com todas as guardas e com as recusas da ferramenta. Não há caminho de ataque: é observação, sem achado.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum.
Suíte: o CI do head `3f38d1b17` (run 50921948804) ficou todo verde, exceto a parte 4/10, que falhou em `test_hooks.Hooks.test_muitos_heredocs_recusam_dentro_do_orcamento` (3,07 s de CPU contra o teto fixo de 3,0 s). Essa falha está fora do diff, que não toca `hooks/` nem `tests/test_hooks.py`, e aqui o teste passou. O run seguinte, 50924490281 no `4c782e9d8` (só a revalidação do QA sobre o `3f38d1b17`, mesclado com a develop `2409765f6`), deu verdes as dez partes da suíte (a 4/10 incluída), a mutação das specs do diff, a instalação, os passos e as verificações longas. Ficaram vermelhos só a `bateria (pareceres)` e a `bateria`, que esperam este parecer e o de review no head.
Rodados aqui: `tests.test_jarvis_soltar` e `tests.test_jarvis_limpa_wt` (46 testes, OK) e o `shellcheck` nos dois atalhos (limpo). Faltaram no PATH `gitleaks`, `zizmor`, `actionlint`, Semgrep e `osv-scanner`. O delta não toca workflow nem dependência.
