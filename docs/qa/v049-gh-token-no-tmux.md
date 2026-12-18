---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-gh-token-no-tmux
commit: 545a4f036c0d51422b422ece87a0ad99264aeab5
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-18
---
# QA: v049-gh-token-no-tmux (E1.2828, PR 1590, 1.ª rodada, diff inteiro contra a develop)

- ci: 545a4f036c0d51422b422ece87a0ad99264aeab5 verde

`gh pr checks 1590` no head 545a4f03 (run 50359814303): tudo `pass` (suíte 10/10, instalação, mutação das specs do diff, teto de pulados, catraca de conferência); `skipping` só nos jobs de push na develop; pendente só `bateria (espera parecer)`, que espera este parecer.

afrouxamento real: não. O diff só soma controle (unset dos tokens herdados, validação do token, aviso de Admin); a única linha tocada em spec existente (`tests/mutantes/v049-limpeza-jarvis-forge.json`) acompanha o texto novo do `claude` do script, na mesma guarda; no MAPA do `bin/forge-testes` entra um módulo, nada sai.

## Achados
- A1 (recomendado) scripts/jarvis-forge:400 · a saneação do login da conta no aviso de Admin (`tr -cd`) não tem teste: trocá-la por `cat` sobrevive. Login real é só alfanumérico e hífen; o risco é de terminal, baixo. Cartão depois do merge: fixar um login com escape no `gh` falso.

## Escopo e diff
Diff: `scripts/jarvis-forge` (+27 -2), `tests/test_jarvis_forge_gh_token.py` (novo, 7 testes), `bin/forge-testes` (MAPA e FORGE_CHECK), spec de mutantes e fragmento de changelog. O parecer lê a branch sem escrever nela.

## Critério → teste → resultado (casos de abuso CA1 a CA9 do modelo de ameaças)
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA1 token fora do argv | `test_sessao_nova_so_o_claude_recebe_o_token_do_login_e_nao_o_do_servidor` (a sentinela não aparece em argv do tmux, saída ou arquivo; o claude recebe o hash) | argv do tmux | passou |
| CA2 sem set-environment, `-e`, update-environment | mesmo teste, mais `test_estatico_script_nao_mexe_no_ambiente_nem_no_acesso_do_tmux` | ambiente do servidor tmux | passou |
| CA3 saída ruim do gh sem vazar | `test_saida_ruim_do_gh_abre_sem_token_com_aviso_sem_o_valor` (rc 1 com sentinela no stderr, vazia, 2 linhas) | saída vazia, falha, multilinha | passou |
| CA4 só o claude tem o token | mesmo teste de CA1 (forge-copia, forge-check e sempre-atual falsos sem GH_TOKEN) e `test_filhos_da_primeira_passada_nao_herdam_o_token_do_terminal` | filhos de terceiros | passou |
| CA5 aviso de Admin | `test_admin_avisa_com_a_conta_e_nunca_barra` (true, false, falha; a sessão abre nos três) | permissão, falha da API | passou |
| CA6 token velho do servidor | teste de CA1 com servidor falso em `GH_TOKEN=velho`; o gh roda sem a variável | ambiente herdado | passou |
| CA7 escape, espaço, 256 caracteres | teste de CA3 | máximo 255, caractere de controle | passou |
| CA8 reanexação não lê o token | `test_reanexar_a_sessao_aberta_nao_le_o_token` | `has-session` verdadeiro | passou |
| CA9 `--dev` e `--sem-tmux` | `test_dev_e_sem_tmux_leem_no_proprio_processo_sem_argv` (3 combinações) | modos alternativos | passou |

## Evidência
- Testes: `python3 -m unittest tests.test_jarvis_forge_gh_token tests.test_jarvis_forge_limpeza`: 31 testes OK (15,9 s).
- Vermelho antes do verde: `bin/forge-testes --vermelho origin/develop --modulos test_jarvis_forge_gh_token`: `vermelho: base=573b5309bf60 head=545a4f036c0d`; revertidos à base `bin/forge-testes`, o fragmento e `scripts/jarvis-forge`; 5 testes provam (asserção) e 2 "não provam (passam na base)": o da reanexação e o estático, ambos guardas negativas (a base já não lê token nem usa set-environment); a barreira deles é a mutação abaixo e a revisão do código.
- `bin/forge-mutante --cobertura --base origin/develop`: sem mutante declarado em `jarvis-forge:19` (unset) e `:388` (inicialização da variável, sem decisão); a linha do `claude` está coberta pela spec do autor. O pedido não é de controle (script de atalho), então a lista é do QA.
- Mutantes do QA (spec fora da árvore, 8 mutantes em `scripts/jarvis-forge`): morreram o unset dos tokens herdados (:19), o limite de 255 e a exclusão de espaço (:392), o teste de Admin true (:399), o token só ao `claude` (:409) e o stderr do `gh auth token` descartado (:390). Sobreviveram dois: (a) o `gh api` sem o prefixo `GH_TOKEN` (:398): equivalente aceito, o unset do topo já tira o token do ambiente e o `gh` real usa o mesmo login; (b) a saneação do login (:400): vira o A1, recomendado, fora do requisito M6 do modelo de ameaças.
- Janela de carga: não se aplica (sem E2E nem medida de velocidade); os testes rodam com `gh`, `tmux` e `claude` falsos, sem rede e sem serviço.
- Acessibilidade: não se aplica (sem interface).
