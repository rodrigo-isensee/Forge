---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-grupo-b-movimento-proximo
commit: af72ae81dae6c9fe02db5098ba3d3d69efc13f41
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-02
---
# Review de segurança: v048, grupo B (PR 1136; E14.1308, E14.1404)

Revisão completa do diff `268766ea...af72ae81` (17 arquivos): `forge-check movimento` com vários cartões e recusa do ID repetido (M2-MOVER-VARIOS, MOVIMENTO-ID-REPETIDO), `proximo` e `acao_da_reprovacao` só ao dono para main, custo, trava e escopo (O4-PROXIMO-SO-DO-DONO), mutantes realinhados e medida do corpus (+553 passos).

- ci: af72ae81dae6c9fe02db5098ba3d3d69efc13f41 verde (run 46908902422, headSha conferido; suíte 10/10, instalação, pareceres, teto de pulados); falta só a `catraca`, que espera o rótulo do dono (afrouxa-regra).

## Gatilhos
Gatilhos: controle do Forge (forge-check que decide o que vai ao dono), afrouxamento de regra por ordem do dono (28/11 21:44, item 4), escrita em arquivo de controle (KANBAN.md, docs/kanban/historico.md).

## Achados
- A1 (recomendado) bin/forge-check:8921 · CLASSE_DO_DONO exige `dono: <classe>` na Obs, mas o formato da Obs do painel (docs/regras/R-DECISAO.md:38) não pede a marca: cartão gravado pela regra (aceite, rótulo, merge na main) vira passo do Jarvis, falha aberta. Pôr a marca no formato da Obs e mapear aceite/rótulo a trava.

## Sondas

## Detalhe dos achados
**A1.** Evidência: `bin/forge-check:8921` (regex), `bin/forge-check:9352` (`cartoes_do_painel`) e o novo passo em `cmd_proximo`; o formato da Obs em `docs/regras/R-DECISAO.md:38` (`origem; ação; comando; destrava`, com `decisão:` para decisão, rótulo e aceite) não tem `dono:`, e o PR não toca `R-DECISAO` nem `skills/kanban-scrum/SKILL.md`. Caminho: um agente leva ao painel, seguindo a regra, o cartão do aceite de risco (`R-SEGURANCA`) ou do rótulo afrouxa-regra; o `proximo` tira o bloqueio e manda o Jarvis "decidir pela recomendação". Variações de grafia também caem no Jarvis (`dono : main`, `dono: mian`). Os controles duros seguem de pé (a pasta `docs/security/aceites/` é só do usuário em `hooks/conformidade.json:78`; o rótulo e o merge na main são conferidos pela catraca e pela proteção de branch), por isso não é bloqueante; o efeito é a ferramenta instruir o Jarvis a decidir o que é do dono. Severidade: baixa. Correção mínima: no formato da Obs do painel em `docs/regras/R-DECISAO.md` (e na linha do painel em `skills/kanban-scrum/SKILL.md`), acrescentar `dono: main|custo|trava|escopo` e dizer que aceite de risco e rótulo afrouxa-regra levam `dono: trava`; opcional, o passo do Jarvis citar a Obs lida, para a grafia errada aparecer. Esforço: P. Dono: autor do PR (tech-lead do grupo B).

**Conferências sem achado.**
- Movimento de vários cartões: toda recusa (vazio, repetido na chamada por `casefold`, `--titulo` com vários, coluna fora do quadro, link simbólico no histórico, ID em mais de uma seção, cartão fora do quadro com `--de` diferente de `—`, K170 de cada cartão) sai antes da primeira escrita; nomes passam por `limpo` (sem `|`, controle nem quebra de linha) antes de entrar na tabela, e as mensagens usam `nome_seguro`. Quadro ilegível (UTF-8 inválido ou link) com vários cartões recusa; com um, segue como antes, com o aviso do `mover_no_quadro`. Testes: `MovimentoVarios` (10 casos) e `MovimentoMoveALinha`, rodados aqui: 35 testes OK junto com os de `proximo` e `acao_da_reprovacao`.
- Troca dos testes existentes: `test_cartao_em_duas_secoes_sai_das_duas` virou recusa sem fundir (mais estrito) e a garantia antiga de `linha_movida` ficou no teste novo sem IO, que os mutantes AE21 e AE31 passam a citar; `test_so_leitura_e_bloqueio_do_quadro` só ganhou `dono: trava` na Obs, mantendo o bloqueio; `test_a_mesma_classe...vai_ao_dono` foi dividido: `consentimento` (classe do dono) segue indo ao dono e `base` vai ao Jarvis, que é o afrouxamento autorizado pelo item 4 da ordem do dono. Nada além do que a ordem autoriza foi afrouxado.
- Regex `CLASSE_DO_DONO` sobre `_sem_acento` (casefold): os limites `(?<![\w-])` e `(?![\w-])` recusam `pre-dono:`, `custos`, `main-extra`; a marca em outra célula do cartão só leva ao dono (direção segura); cartão de outro pedido não conta.
- Medida do corpus (+553, +0,008%): prova em `tests/provas/v0479-corpus-custo.md` com o vermelho antes do verde; dentro da alçada do time.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão estática do diff e execução local dos testes novos; a suíte inteira vale pelo CI do head. Varreduras de segredo e de workflow não se aplicam (o diff não toca workflow, dependência nem configuração com credencial).
