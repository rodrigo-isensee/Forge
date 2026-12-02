---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-ambiente-caminhos-do-isolamento
commit: 70fd6881fce8f0735b703649b02aea97f6503cb7
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-02
---
# Review de segurança: v048 (E14.1420, volta 1 do AMBIENTE-CAMINHOS-DO-ISOLAMENTO)

Revalidação por delta: `forge-check parecer delta` de 8d7a5d71..70fd6881; no domínio, `scripts/preparar-estacao.sh`, `scripts/jarvis` e `scripts/jarvis-forge`. CI do PR 1140 no head 70fd6881 todo verde (`gh pr checks 1140`, rc 0). Rodados aqui: `tests.test_preparar_estacao` (OK) e shellcheck em `scripts/preparar-estacao.sh` (rc 0).

Gatilhos: proteção do login (denyRead do isolamento do Bash), preparo da estação.

## Delta lido
- A1 (recomendado, rodada anterior): corrigido. `dentro_do_home` (scripts/preparar-estacao.sh:486) só aceita `$HOME/*`; atalho para `/workspaces` vira conflito sem criar nada (`test_atalho_para_a_area_persistente_nao_e_seguido`). O comentário e a mensagem dizem o que o código faz.
- A2 (recomendado, rodada anterior): corrigido. Dentro do bwrap, cada caminho precisa aparecer como ponto de montagem em `/proc/self/mountinfo` (scripts/preparar-estacao.sh:559); pasta vazia com bwrap que não esconde dá vermelho (`test_prova_nao_da_verde_falso_com_pastas_vazias_e_isolamento_que_nao_esconde`), e montado com conteúdo visível também (`test_prova_nao_da_verde_falso_se_o_conteudo_aparece_mesmo_montado`).
- Corte em duas partes: `scripts/jarvis` e `scripts/jarvis-forge` voltam idênticos à base 351dd093 (`git diff 351dd093 70fd6881 -- scripts/jarvis scripts/jarvis-forge` vazio). Sai só a prova antes de abrir a sessão, que decidia se a sessão abria e não esconde nada: as pastas seguem escondidas dos agentes pela lista denyRead aplicada pelo Claude Code, que o delta não toca (nenhum settings no diff).

**Nada afrouxa:** contra a develop, o PR mexe só em `scripts/preparar-estacao.sh` (+148/-2); a lista denyRead e os settings ficam como estão. A regra de seguir atalho ficou mais estreita (só o home), e a prova ficou mais exigente (montagem e conteúdo).

**Resíduos sem achado:** `~/.forge-contrib` fica sob o home, então um atalho em `~/.config` para lá seria seguido; a pré-condição é a mesma de A1 (gravar em `~/.config` ou `~/.claude`, negado no sandbox; sem sandbox o agente já lê o login direto), sem ganho. `FORGE_MONTAGENS` troca o arquivo de montagens (gancho de teste): quem o define só engana a própria prova, que não esconde nem expõe nada. Caminho com tabulação ou barra invertida não casa no mountinfo e dá vermelho falso, nunca verde falso.

**Limite declarado:** o bwrap real não aninha no sandbox; os testes usam bwrap falso que registra as montagens, e a prova real fica para o dono na estação.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: shellcheck (rc 0); gitleaks e semgrep ausentes no PATH (lacuna; o delta não traz segredo, só caminhos).
