---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-jarvis-limpa-wt-ao-fechar
commit: 620b5473705d55551fe50f89f553c3a8d69c75ae
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049 (PR 1485, corte C11: o atalho dos projetos limpa .forge/wt ao fechar)

## Achados
- A1 (bloqueante) scripts/jarvis:130 · a condição `[ ! -f .forge/config.json ]` (só num projeto) é guarda mudada sem mutante e sem teste que a isole: apagada do diff, os 15 testes do módulo seguem verdes (mutante extra do QA sobreviveu). Falta fixture com `.forge/wt` pasta de verdade e sem `config.json`, que não limpa.

## Critério → teste → resultado
Os 12 ataques do pedido (A1 a A11 da forge-copia varrer, cobertos por tests.test_forge_copia_varrer, mais os do atalho, abaixo) e o código de saída, o desligamento e o teto.
| Critério | Teste (tests/test_jarvis_limpa_wt.py) | Fronteira protegida | Resultado |
|---|---|---|---|
| Sem exec: limpa uma vez, na raiz do projeto, sai com o código do claude | test_fechar_limpa_uma_vez_na_raiz_do_projeto_e_preserva_o_rc | rc 7 preservado; uma só chamada | passou; vermelho na base |
| Limpeza que falha: uma linha de aviso, não vira o código da sessão | test_limpeza_que_falha_avisa_e_nao_decide_a_saida | rc da ferramenta 1, sessão 0 | passou; vermelho na base |
| Teto corta e avisa, rc preservado | test_limpeza_que_passa_do_teto_e_cortada_e_avisa | teto mínimo 1 s contra ferramenta de 20 s | passou; vermelho na base |
| Desligamento FORGE_LIMPEZA=0; valor estranho recusa antes de abrir | test_forge_limpeza_0_desliga_e_valor_estranho_recusa_antes_de_abrir | limpeza 0 e abc; teto 0, 301, 1e3, -5 e 300 | passou; vermelho na base |
| Só num projeto com .forge/wt pasta de verdade (solto, o Forge, sem wt, link) | test_so_limpa_num_projeto_com_forge_wt_pasta_de_verdade | link nunca seguido; sem .claude-plugin | passou; não prova na base (negativo); a condição do config.json não está isolada (A1) |
| Ferramenta só do plugin instalado (nunca a do projeto nem a do PATH; work tree e plugin sem forge-copia não limpam) | test_ferramenta_so_do_plugin_instalado | .git no plugin; bin ausente | passou; vermelho na base |
| Plugin apagado durante a sessão não derruba a saída | test_plugin_apagado_durante_a_sessao_sai_com_o_codigo_do_claude | rc 4 preservado | passou; não prova na base (negativo, rc já era do claude) |
| Roda isolado (python3 -I) com PYTHONPATH hostil | test_ferramenta_roda_isolada_mesmo_com_pythonpath | sitecustomize injetado | passou; vermelho na base |
| Nome hostil do projeto | test_projeto_com_nome_hostil | espaço, `$()`, `-x`; registro sem o nome cru | passou; vermelho na base |
| No tmux: queda que reabre não limpa no meio; opt-out e teto chegam à sessão | test_no_tmux_limpa_so_no_fim_e_recebe_o_opt_out_e_o_teto | rc 137 e depois 6; FORGE_* pelo env do tmux | passou; vermelho na base |
| No teto de quedas também limpa e sai com o código | test_no_teto_de_quedas_limpa_e_sai_com_o_codigo | rc 137 após 4 sessões | passou; vermelho na base |
| Ajuda mostra a limpeza | test_ajuda_mostra_a_limpeza | linhas 2 a 12 do cabeçalho | passou; vermelho na base |

## Cenários e resultado real
- Diff lido contra o escopo: scripts/jarvis (43 linhas), teste novo, duas specs de mutantes, README, mapa do forge-testes e uma spec antiga ajustada (L1, o `exec` virou `rc=0; claude`); nada fora do corte.
- Afetados rodados à mão: `python3 -m unittest tests.test_jarvis_limpa_wt tests.test_sessao_automatica`: 43 testes, OK.
- Vermelho antes do verde: `bin/forge-testes --vermelho origin/develop --modulos test_jarvis_limpa_wt` rc=0. Saída: revertidos à base README.md, bin/forge-testes, changelog.d, scripts/jarvis; 10 testes "prova (asserção)", 2 "não prova (passa na base)" (os dois negativos da tabela, guardados pelos mutantes de link, ferramenta e plugin apagado).
- Mutantes declarados: `bin/forge-mutante tests/mutantes/v049-jarvis-limpa-wt.json tests/mutantes/v049-jarvis-limpa-wt-2.json` rc=0, 15 de 15 morreram (scripts/jarvis linhas 28, 31, 58, 127, 129, 130, 130, 134, 134, 135, 137, 141, 146, 157, 166). `--cobertura --base ac9fee9e3e48d0c561aa4719f512a73429fbe453`: as linhas 146, 157 e 167 constam cobertas.
- Mutantes extras do QA no scripts/jarvis (cópia descartável, módulo do atalho): sem o teste `-d .forge/wt`, sem `|| true` no fechar, sem `--apagar`, sem `-I`, raiz do plugin = PWD, código fixo 0, aviso de falha desligado: todos morreram. Sem a condição `[ ! -f .forge/config.json ]`: sobreviveu (A1).
- Nota de processo, não de código: o desenho (limpeza-clones-velhos) diz que o PR-10 entra só depois de uma semana de registro do PR-9 sem perda; a conferência dessa precondição é do tech-lead, não foi testada aqui.
- Janela de carga (cgroup, cpu.stat): ao fim da rodada usage_usec 55045189501 e nr_throttled 91230 (91227 na leitura do meio da rodada: 3 estrangulamentos depois dela; início sem leitura própria); load1/nproc 0.00 no início do forge-mutante. Os testes têm folga (teto contra 15 s).
- ci: 620b5473705d55551fe50f89f553c3a8d69c75ae verde
- `gh pr checks 1485` no head: suíte 1 a 10/10, instalação, python 3.14, verificações longas, passos, pareceres, conferência da catraca, teto de pulados: todos pass; pendente só `bateria (espera parecer)` (espera este parecer).
- suíte: afetados rc=0 módulos=test_jarvis_limpa_wt,test_sessao_automatica

## Decisão
Reprovado por A1 apenas: o comportamento provado (os ataques, o código de saída preservado, o desligamento) está sólido; a volta é um teste com fixture sem config.json e um mutante que tire essa condição na spec, sem mudar o script.
