---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-apaga-atalho
commit: 3f38d1b173eed72206ccf9b22195ababb727c551
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-21
---
# Review: v049 (E1.3253, PR 1642, corte A3 do COPIA-APAGA-AO-ENVIAR), revalidação da volta 1

Segunda rodada, só o delta. `forge-check parecer delta docs/reviews/v049-copia-apaga-atalho.md` deu o intervalo 228758fd9..3f38d1b17 e, no domínio, `scripts/jarvis`, `scripts/jarvis-forge`, `tests/mutantes/v049-copia-apaga-atalho-3.json`, `tests/mutantes/v049-copia-apaga-atalho-4.json` e `tests/test_jarvis_soltar.py`. Tudo isso entrou num commit só, o 3f38d1b17 (E1.3242). Depois dele, o 4c782e9d8 traz só o parecer do QA.

## Sondas
- S1 · scripts/jarvis sem a linha 180, `python3 -m unittest tests.test_jarvis_soltar tests.test_jarvis_limpa_wt tests.test_jarvis_forge_limpeza` · espera: falha · obtido: FAILED (failures=1), `Projeto.test_passada_final_que_come_o_teto_corta_o_fechar`
- S2 · scripts/jarvis-forge sem a linha 149, os mesmos três módulos · espera: falha · obtido: FAILED (failures=1), `Forge.test_passada_final_que_come_o_teto_corta_o_fechar`
- S3 · scripts/jarvis:219 sem ` && kill -0 $$ 2>/dev/null`, os mesmos três módulos · espera: falha · obtido: FAILED (failures=1), `Projeto.test_atalho_morto_sem_trap_o_laco_sai_na_volta_seguinte`
- S4 · scripts/jarvis-forge:178 sem ` && kill -0 $$ 2>/dev/null`, os mesmos três módulos · espera: falha · obtido: FAILED (failures=1), `Forge.test_atalho_morto_sem_trap_o_laco_sai_na_volta_seguinte`

## Parecer
Aprovado. A1 e A2 da primeira rodada estão fechados.

- **A1 e A2 (sondas):** rodei de novo numa cópia do head em scratch (`git archive 3f38d1b17`), um mutante por vez, com o ambiente limpo (`env -i`). Controle sem mutante: 70 testes, OK. Cada sonda derruba exatamente o teste novo do atalho que ela muda. As guardas agora têm mutante por linha em `tests/mutantes/v049-copia-apaga-atalho-3.json`: a do `[ "$resto" -gt 0 ] || return 124` antes do `varrer --apagar` (`scripts/jarvis:180`, `scripts/jarvis-forge:149`) e o `kill -0 $$` do laço (`scripts/jarvis:219`, `scripts/jarvis-forge:178`). Os dois testes novos (`tests/test_jarvis_soltar.py:248` e `:258`) são de comportamento: o primeiro olha a chamada à ferramenta e o aviso na tela, o segundo olha o registro do sono depois de um SIGKILL no grupo do atalho. Nenhum lê o texto da fonte. O teste do SIGKILL usa folgas de 0,5 s contra um sono falso de 0,05 s, o que dá margem de sobra para o CI.
- **A1 da segurança, a guarda em `soltar_entregues` e não em `pode_limpar`: concordo.** O `pode_limpar` decide também o fechar de sempre (`varrer --apagar` e `--enviadas`, `scripts/jarvis:231`), que não depende do M14 nem do M10. Pôr ali os marcadores da retomada desligaria a limpeza que já existe num plugin sem eles. O `soltar_entregues` é o único caminho para o `--entregues`, tanto no laço (`scripts/jarvis:219`) quanto na passada final (`scripts/jarvis:179`). Assim, a guarda cobre o que o A14 pede ("sem os dois, nem laço nem passada final") e não toca no resto. No `jarvis-forge` não há `pode_limpar`, e a guarda fica junto do `"--entregues"` que já estava ali (`scripts/jarvis-forge:166-168`). O `test_sem_os_marcadores_da_retomada_nao_chama` (`tests/test_jarvis_soltar.py:276`) cobre os três casos nos dois atalhos (forge-copia sem `retomaveis`, `agentes.py` sem o marcador, `agentes.py` ausente) e confere que o fechar de sempre ainda roda.
- **A1 do QA:** os mutantes de `tests/mutantes/v049-copia-apaga-atalho-4.json` cobrem o `trap parar_soltar EXIT` e o `parar_soltar` do fechar nos dois atalhos. Cada um aponta o teste de comportamento dele (`:268`, sinal no grupo; `:236`, sono do laço contado durante o `varrer`).
- **Mutação:** `bin/forge-mutante --processos 1 tests/mutantes/v049-copia-apaga-atalho-3.json tests/mutantes/v049-copia-apaga-atalho-4.json` no 3f38d1b17. Os 12 morreram, cada um na linha da guarda (`scripts/jarvis:180,207,208,219,242,243`; `scripts/jarvis-forge:149,167,168,178,464,500`).
- **A3 (recomendado) da primeira rodada:** fica com o parecer de segurança, que conferiu o `wait` sem teto e não deu achado (a ferramenta não trata o SIGTERM e morre na hora).
- **Ferramentas e tamanho:** `shellcheck scripts/jarvis scripts/jarvis-forge` não imprime nada no head. A volta somou 6 linhas de código (3 em cada atalho), e o item vai a 107, dentro do teto do H1.
- **Commit:** o 3f38d1b17 é `fix(jarvis)`, em Conventional Commits em português, e cobre o item da volta E1.3242.

- ci: 3f38d1b173eed72206ccf9b22195ababb727c551 verde via 4c782e9d8d3db391003f2be4db65da4c6e5bd53f
O run 50921948804 do 3f38d1b17 caiu só na parte 4/10, num teto fixo de CPU fora do diff (`test_hooks.test_muitos_heredocs_recusam_dentro_do_orcamento`). O run 50924490281 do 4c782e9d8, descendente com diff só em `docs/qa/` (G3.7), terminou com as dez partes da suíte em success, além de instalação, verificações longas, python 3.14 e as onze specs de mutação do diff. Os únicos vermelhos são `bateria (pareceres)` e `bateria`, que esperam o parecer. O run deste commit fica conferido no relatório da etapa.
