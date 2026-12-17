---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-codigo-em-selo-base
commit: 74816ccee4d9805659831ecfe3d8f0dfd2b8b211
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-17
---
# Review de segurança: v049 E1.2652 (PR 1574, `--codigo-em` no selo e no Base-sha)

Gatilhos: controles-do-forge (`bin/forge-check`: conferência de citação do `brief selar`, Base-sha do `brief gerar` e do selo).

Escopo lido: `git diff 4f3c48d6..74816cce` (`bin/forge-check`, `tests/test_selo_repositorio.py`, specs de mutante), contra a lista de ataques do commit 09b6649f (`docs/security/ameacas/v049-codigo-em-selo-base.md`). Revisão estática; `tests.test_selo_repositorio` rodado na cópia própria (70 testes, OK); CI do head 74816cce verde fora `bateria (espera parecer)` e `catraca (espera rótulo)`, inclusive as cinco specs de mutante do diff.

## Mitigações contra o teste (a mesma tentativa de ataque)
- A1: `bin/forge-check:10805-10814` (a linha canônica, `molde_da_copia_do_parecer`, procurada em `codigo` com ancestralidade do Base-sha ou de `refs/heads/<branch>`) · `test_sha_so_no_codigo_sela` (selar completo, sem `--sem-selar`).
- A2: o sha que não resolve não é ancestral de nada (`e_ancestral` falha), sai `citação:` com a mensagem do código, sem a sugestão `(outro repositório)` · `test_sha_inexistente_nos_dois_reprova`.
- A3: existir no código não basta, só a ancestralidade · `test_sha_de_branch_solta_do_codigo_reprova`, `test_sha_de_terceiro_repositorio_reprova`.
- A4: `repositorio_conferido` (`bin/forge-check:11589`) exige `mesmo_repositorio` com o `Repositório de código:` do pedido; pedido ilegível ou divergente recusa (falha fechada); `corrigir_derivados` passa a usá-lo (`:12440`) · `test_repositorio_do_cabecalho_diferente_do_pedido_reprova`, `test_pedido_ilegivel_reprova`, `test_repositorio_do_pedido_igual_sela`, `test_sem_a_linha_no_brief_vale_a_raiz_mesmo_com_o_pedido`.
- A5: sem segundo parser; motivo do `repositorio_do_brief` dá `codigo=None`, e o molde vira `(?!)`, então o sha da cópia cai na regra da raiz · `test_caminho_invalido_nao_dispensa_o_sha` (6 subtestes: relativo, `..`, subpasta, controle, worktree do controle, pasta sem git).
- A6: o caminho real é resolvido uma vez em `avaliar_brief` (`:11078`) e passado ao git · `test_link_para_o_controle_reprova`, `test_link_trocado_depois_da_validacao_nao_muda_o_repositorio`.
- A7: `no_codigo` só por `fullmatch` da linha inteira; a chave de `vistos` inclui `no_codigo`, então o mesmo sha noutra linha segue a raiz · `test_sha_do_codigo_fora_da_linha_da_copia_reprova`, `test_o_mesmo_sha_reprova_uma_vez`.
- A8: no repositório do código só `rev-parse --verify --end-of-options`, `merge-base --is-ancestor` (sha hex do regex, sem injeção de opção) e `config --get`; tudo pelo `git()` com `GIT_NEUTRO` e filtros zerados · `test_fsmonitor_do_codigo_nao_executa`.
- B1 e B5: `prefixo_da_base` (`:11583`), a mesma função no gerar (`:12082`) e no selo (`repositorio_do_brief`), remoto primeiro e a local só sem ele · `test_base_sha_do_remoto_do_codigo`, `test_local_atrasada_e_remoto_dao_o_mesmo_no_gerar_e_no_selo`.
- B2: sem fallback para a raiz; sem base no código fica `PREENCHER` · `test_sem_base_no_codigo_nao_usa_a_do_controle`.
- B3: só a ref completa `refs/remotes/origin/<base>`; o digitado é recalculado · `test_ref_homonima_nao_sombreia_o_remoto`, `test_base_sha_editado_e_recalculado_pelo_remoto`.
- B4: `url_do_origin` (`:12011`) com a normalização do `url_normal` (`bin/forge-copia:610`, E166.1) · `test_codigo_com_origin_do_controle_recusa`.
- B6: `choices` do `--base` intocado; o `Repositório:` gravado é o caminho real e o link para o controle recusa · `test_codigo_em_por_link_grava_o_caminho_real`.

## Afrouxamento (rótulo `afrouxa-regra` da catraca)
afrouxamento real: não. A catraca pede o rótulo só por mudança em arquivo protegido (`bin/forge-check`, log da catraca (conferência) do head). Os três critérios do dono: (1) sha só no repositório do código sela (A1, provado); (2) sha inexistente nos dois segue recusado (A2, provado); (3) nada aceita sha sem conferir que existe: o único caminho novo de aceite é a linha canônica, com existência e ancestralidade no repositório do código conferido contra o pedido (A3, A4); repositório inválido devolve à regra da raiz (A5). Além disso o diff aperta duas guardas: o cabeçalho tem de ser o repositório do pedido (A4) e o clone do controle é recusado (B4).

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito novo; a ref de rastreio forjada à mão no código (B3) é o mesmo risco já aceito na raiz (offline). Ferramentas: leitura estática e a suíte do módulo; sem varredura externa (não se aplica a este diff).
