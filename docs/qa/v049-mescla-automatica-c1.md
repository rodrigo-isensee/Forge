---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mescla-automatica-c1
commit: 8e777c5598c86c34823a0a1a648f6b45a33b1cf3
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-18
---
# QA: v049-mescla-automatica-c1 (E1.2709, PR 1584)

- ci: 8e777c5598c86c34823a0a1a648f6b45a33b1cf3 verde

`gh pr checks 1584` no head: todos os checks concluídos passam (suíte 1/10 a 10/10, instalação, catraca e a conferência dela, teto de pulados, as duas specs de mutação); só `bateria (espera parecer)` pendente, que espera este parecer. afrouxamento real: não (a opção só estreita; sem ela o caminho é o de sempre).

## Achados
- A1 (recomendado) bin/forge-fechar:2605 · RB4 pede `bin/forge-fechar` fora do automático, mas a catraca não o lista em PROTEGIDOS (só em SENSIVEIS, que pede os três pareceres): o rótulo do dono não é cobrado. Cobrar no 2º corte, antes de o disparo ligar.
- A2 (recomendado) bin/forge-fechar:2604 · O corpo do PR diz que `bin/forge-fechar` é arquivo protegido e que o dono aplica o rótulo; a catraca passa sem rótulo (check verde, nenhum rótulo no PR). Corrigir o texto ou pôr o arquivo na catraca (A1).
- A3 (recomendado) tests/test_fechar_automatico.py:135 · `test_base_fora_da_develop_recusa` passa na base: lá `--disparo` é opção desconhecida e dá rc 1 igual. Afirmar a frase da recusa de base para o teste provar a guarda real.

## Critério → teste → resultado
Os critérios são os requisitos bloqueantes RB4 e RB8 da lista de ataques (E1.2575) que o corte declara cobrir, e os casos de abuso CA11, CA12 e CA15. RB1 (cadeia completa) é conferido pelo teste do PR elegível.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| RB1: elegível mescla pela cadeia inteira, preso ao head | `test_pr_elegivel_mescla_pela_cadeia_completa_presa_ao_head` | `--match-head-commit` com o sha conferido | passou (cai na base) |
| RB4/CA11: diff com arquivo do portão vai ao manual, mesmo com rótulo | `test_arquivo_do_portao_vai_ao_manual_mesmo_com_o_rotulo` (20 arquivos, um por prefixo) | cada prefixo da catraca e dos extras | passou (cai na base) |
| RB4: renomear arquivo do portão também para | `test_renomear_arquivo_do_portao_tambem_para` | rename sem detecção | passou (cai na base) |
| RB4/CA12: título com a citação para, mesmo com rótulo | `test_titulo_com_afrouxa_regra_para_mesmo_com_o_rotulo` | título | passou (cai na base) |
| RB4: rótulo `afrouxa-regra` para | `test_rotulo_afrouxa_regra_para` | rótulo | passou (cai na base) |
| RB8/CA15: fork para | `test_fork_para` | `isCrossRepository` | passou (cai na base) |
| RB8/CA15: bot (login `[bot]`, `app/`, tipo) para | `test_bot_para_pelo_login_e_pelo_tipo` | 3 formas de bot | passou (cai na base) |
| RB8: rascunho para | `test_rascunho_para` | `isDraft` | passou (cai na base) |
| RB8: branch fora de `melhoria/*` recusa antes de qualquer chamada | `test_branch_fora_de_melhoria_recusa_antes_de_tudo` | `hotfix/x`, nenhuma chamada ao gh | passou (cai na base) |
| RB8: não combina com promoção, lote, laço, corte, limpar, esperar-rótulo | `test_nao_combina_com_promocao_lote_laco_corte_limpar_nem_esperar_rotulo` | 6 combinações | passou (cai na base) |
| RB8: base fora da develop recusa | `test_base_fora_da_develop_recusa` | `origin/homolog` | passou (não prova: passa na base, A3) |
| RB3 (parte): leitura do PR ou dos rótulos que falha para sem merge | `test_leitura_que_falha_para_sem_merge`, `test_leitura_dos_rotulos_que_falha_para_sem_merge` | falha fechada | passou (cai na base) |
| Sem a opção nada muda | `test_sem_a_opcao_o_pr_do_portao_segue_o_caminho_manual` | controle | passou (passa na base, é o controle) |

## Cenários e resultado real
- `python3 -m unittest tests.test_fechar_automatico`: 14 testes, OK.
- Vermelho (`bin/forge-testes --vermelho origin/develop --modulos test_fechar_automatico`): `vermelho: base=be2df20d09a7 head=8e777c5598c8 módulos=test_fechar_automatico (restrito por --modulos)`; `contagem: não prova (passa na base)=2; prova (asserção)=12`. Os 2 que passam são o controle sem a opção e a base fora da develop (A3).
- Mutação: `bin/forge-mutante` nas duas specs, 18 mutantes, `--processos 2`: todos `morreu`, nenhum sobrevivente nem sem veredito (guardas nas linhas 300, 333, 2605 a 2627 e 2670 de `bin/forge-fechar`).
- Cobertura: `bin/forge-mutante --cobertura --base be2df20d09a79fefc01341d57f568abc902fcfd5`: toda condição Python mudada tem mutante; só aparecem como "texto sem mutante" a inicialização `automatico=0` e a linha que liga a opção (sem condição; qualquer erro nelas derruba os testes de recusa).
- Leitura do diff contra RB4: a lista `MANUAIS_AUTOMATICO` mais a PROTEGIDOS da catraca cobrem tudo o que o RB4 enumera (`.github/`, `hooks/`, `bin/forge-fechar`, `scripts/promover-homolog.py`, `tests/config.json`, `docs/regras/`, `docs/security/aceites/`, `.claude-plugin/`). "A catraca pediu o rótulo" fica coberto pela espera: sem o rótulo a catraca fica pendente e o forge-fechar não mescla; com o rótulo aplicado, o 3c para.
- Fora deste corte, declarado pelo autor: o disparo em si, RB2, RB3 (parte), RB5, RB6, RB7, RB10, RB11, RB12. O 3c é opt-in: sem o disparo ligado (2º corte), nada o impõe; hoje não abre caminho novo.
- Sem E2E, API de rede ou tela: não se aplica acessibilidade nem janela de carga.
