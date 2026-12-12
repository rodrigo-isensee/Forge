versao: 0.47.19

# Auditoria dos controles (E31.1, v0481): o que barra e o que pega

Pedido por: dono, 26/11 19:31 (Fase 2 do estudo de atrito). Autor: `forge-dev:aq`. Conferência da lista: agile-coach (**pendente**: o Jarvis a despacha; o aq não aciona agentes). Só leitura: nada mudou no repositório além deste arquivo, sem commit.
Janela: 13/11 00:00Z a 26/11 23:59Z (14 dias). Base do código: develop `707fea56`.

## Fontes e como medi
| Fonte | O que dá | Limite |
|---|---|---|
| Transcrições locais (`~/.claude/projects/`, todas as sessões da máquina: Forge, cópias e projeto piloto) | cada recusa de hook PreToolUse vira um resultado de ferramenta com `PreToolUse:<ferramenta> hook error: [...]: R-<ID>: <motivo>`; contei **linhas** (uma por recusa) com o `timestamp` na janela | teto: uma saída de ferramenta que cite uma recusa antiga também conta (raro); só vale para o que roda na máquina |
| `.forge/run/recusas.log` | recusas do `pesado` (R-TETO), uma linha cada | só o `pesado` grava; os outros hooks não guardam recusa |
| `.forge/run/violacoes.jsonl` e `.1` | avisos do `vigia` | girou: só cobre 26/11 16:05 a 27/11 00:57 |
| `git log origin/develop --first-parent` | merges na janela e os com `[afrouxa-regra]` (a catraca barrou e o dono rotulou) | |
| Saídas do `gh pr checks` dentro das transcrições | menções de check em `fail` | **não são runs**: a mesma falha aparece a cada consulta; serve só para ordem de grandeza entre checks |
| `~/.forge-contrib/docs/anexos/estudo-atrito-2611.md` | runs do CI de 26/11 medidos pelo Controlador com `gh run list` (94 runs) | só um dia |
| `docs/kanban/escapes.md` | escapes | última linha em 03/11: **nenhum escape registrado na janela** |

Lacuna de acesso: o papel `aq` em `hooks/conformidade.json` (`comandos_por_papel.aq`) não tem `gh run list`/`gh run view`, que o brief pede; o `forge-check metricas --gh` dá só `ci=runs/falhas` por item, sem o check. Por isso **barradas por check do CI em 14 dias e defeitos pegos por check: lacuna**, exceto onde o estudo de 26/11 mediu. Não estimei.

"Defeito real pego" aqui = a recusa evitou uma ação que violaria regra ou quebraria algo, **provado pelo texto da própria recusa** (ex.: merge da `homolog` na `main` por agente). Recusa porque "o hook não lê o texto" não prova defeito: conta como **só barra**.

## Resultado em uma linha
**4.216 recusas de hook em 14 dias; 3.203 (76%) são o hook dizendo que não sabe ler o comando, não uma violação.** As que provam violação evitada são cerca de 145 (3,4%). O `pesado` recusou 286 vezes, cada uma depois de até 240 s de espera.

## Tabela por controle: hooks (`hooks/hooks.json`)
| Hook (evento) | Regra | Recusas 14 d | Das quais "o hook não lê" | Violação evitada (prova: texto da recusa) | Custo medido |
|---|---|---|---|---|---|
| `conformidade` (Pre Bash/Write/Edit) | R-CONFORMIDADE | 1.841 | 1.666 (`$x`/`${`/crase/heredoc "com ação crítica: o hook não modela", "linha que o hook não lê", aninhado > 3) | 46 posse de papel ("parecer de review é do tech-lead", "gh pr merge é de tech-lead"); 18 caminho protegido (`.forge/config.json`, `.git/forge/`, `.githooks/`, `.git`) | 1.841 chamadas perdidas; 91 delas papel só de leitura barrado em comando de leitura (`head`, `tail`, `gh run list`, `git ls-tree`); nesta auditoria, 12 recusas ao aq |
| `parecer` (Pre Bash) | R-REVIEW, R-QA | 1.653 + 2 | 1.537 (`$`, `>`, quebra de linha, heredoc com programa "não modelado", "aspa sem par", "aninhada fundo demais") | 41 "sem parecer aprovado / nenhum parecer" (PR aberto como pronto sem parecer: o agente reabre em rascunho) | 1.655 chamadas perdidas; cerca de 75 "branch não existe localmente" (inclui `$n`, `$N`, `feature/x` lidos como nome de branch) |
| `pesado` (Pre/Post Bash) | R-TETO | 293 (transcrição) / 286 (`recusas.log`) | 0 | 0: é limite de recurso, não acha defeito | cada recusa sai depois de `ESPERA_S = 240` s na fila (`hooks/pesado.py:54`): até 19,1 h de espera somada |
| `agentes` (Pre Agent/Task/SendMessage, SubagentStart/Stop) | R-TETO | 92: 62 "branch ocupada por", 15 teto de agentes, 14 "o hook não decidiu em 8 s" | 14 | lacuna: "ocupada" evita dois autores na mesma branch, mas nenhum caso registra o conflito evitado | 26/11 20:59 (Histórico do v0481): F2, F6, F4 e esta auditoria presos cerca de 1,5 h por registros de agentes mortos, sem liberação manual |
| `agentes` | R-BRIEF | 47 | 0 | 1 brief de outro papel ("o brief é para tech-lead, não para devops-engineer"); o resto é prompt sem brief ou brief sem selo | 47 chamadas |
| `conformidade`/`parecer` | R-VERIFY | 183 | 0 | 23 `--no-verify`/`core.hooksPath`; 4 `git push --mirror` / `git branch` movendo a develop | 156 "a prova da suíte só é gravada pelo pre-push": o agente tentou gravar o arquivo de prova local |
| `conformidade` | R-MAIN | 13 | 0 | 13 "gh pr merge de homolog (base main) é do usuário" | 13 chamadas |
| `conformidade` | R-CONTRIB | 88 | 0 | 0: "PR indicado só por número, sem branch" é forma | 88 chamadas |
| `quadro` (Post Write/Edit) | R-WIP | 0 | | lacuna | 0 |
| `meta` (Stop) | S4 | 0 recusas do Forge achadas | | lacuna | |
| `vigia` (SubagentStop/Stop/SessionStart) | aviso | não barra | | lacuna | 1.090 avisos de "contorno" só em 26/11 (16:05 a 00:57); 160 apontam "contorno em 2>/dev/null" (pedaço de redirecionamento lido como alvo) |
| `doutor`, `ambiente`, `_maquina`, `ordens`, `decisao`, `salvar` | aviso ou estado | não barram | | | |

## Tabela por controle: CI (`ci.yml`, `catraca.yml`)
| Check | Barradas 14 d (runs) | Menções em `fail` nas consultas (não runs) | Defeito real pego (evidência) |
|---|---|---|---|
| suíte python 3.12, 5 partes (PR) | lacuna | 416 | 26/11: 10 dos 94 runs vermelhos por defeito real na suíte (estudo); por check, lacuna |
| suíte python 3.14, 5 partes (PR) | lacuna | 393 | lacuna: nenhuma evidência de defeito que só a 3.14 pegou |
| suíte e teto de pulados no envio à develop (`rapida-*`) | lacuna | 5 | lacuna |
| teto de pulados 3.12 e 3.14 | lacuna | 14 | lacuna |
| instalação (python 3.14) | lacuna | 0 | lacuna |
| bateria (passos): actionlint, zizmor, degrau, `plugin validate`, fragmento do changelog, segredo no diff | lacuna | 22 | lacuna |
| **bateria (pareceres)** | 26/11: 23 dos 94 runs vermelhos **só** por ela | 651 | 0 por construção: confere que o parecer existe e aprova; o defeito é achado pelo revisor, não pelo check |
| bateria (verificações longas): provas cmd, shellcheck, instalação | lacuna | 17 | lacuna |
| bateria (python 3.14) e bateria (agregadores) | refletem as partes | 220 e 453 | não pegam nada sozinhos |
| árvore já provada; cobertura (informativa) | 0 | 0 | não barram |
| **catraca** (`tests/catraca.py`: termos, config, hooks, política, testes, testes afrouxados, mutantes, custo, protegidos, degrau, pareceres, T1) | lacuna por regra | 669 | 37 dos 360 commits de primeiro pai na develop levam `[afrouxa-regra]`: a catraca barrou e o **dono liberou os 37**. PR fechado por causa da catraca: nenhum achado |

## Lista do que só barra (ao dono, um por um)
Cada linha é uma decisão separada; remover ou juntar é afrouxar regra (o dono decide caso a caso). A moratória não impede: tirar controle não é controle novo.

| # | Controle | O que mostra a medida | Recomendação | Custo medido |
|---|---|---|---|---|
| 1 | `parecer` (R-REVIEW): recusa "o hook não lê" | 1.537 de 1.653 recusas são o leitor de shell; o portão de verdade disparou 41 vezes | **Remover o hook quando o F1 entrar** (parecer como status do commit, lido pelo CI): o portão passa ao servidor e o leitor de shell sai inteiro. Antes do F1, manter | 1.537 chamadas em 14 d; 4 das 15 linhas de `docs/engineering/achados-recorrentes.md` (AR-7, AR-8, AR-10, AR-11) são achados recorrentes em `hooks/parecer.py` |
| 2 | `conformidade` (R-CONFORMIDADE): ramo "o hook não modela / não lê" com ação crítica | 1.666 de 1.841; nenhuma das 1.666 prova violação | **Juntar**: onde o servidor já protege (merge e envio para `develop`/`homolog`/`main` têm proteção de branch e o degrau no CI), o texto que o hook não lê passa (o CI segura); a recusa por texto ilegível fica só para caminho protegido local (`.githooks/`, `.forge/config.json`, `.git/forge/`) | 1.666 chamadas; AR-13 e AR-15 (`hooks/conformidade.py`) e AR-14 (`tests/catraca.py`) são achados recorrentes do mesmo tipo de leitor |
| 3 | `pesado` (R-TETO pesado) | 286 recusas, cada uma depois de até 240 s; não acha defeito | **Remover quando o F6 entrar** (nenhuma bateria na máquina). Até lá, manter: é a ordem do dono de 22:42 (no máximo 2 rodadas de teste locais) | até 19,1 h de espera somada |
| 4 | `conformidade`/`parecer` (R-VERIFY): "a prova da suíte só é gravada pelo pre-push" | 156 recusas; com o F2 (#923, já na develop) o CI verde no head é a prova | **Remover junto com o arquivo de prova local** quando o F2 e o F6 estiverem completos: sem prova local, não há o que forjar. A parte `--no-verify`/`hooksPath`/`--mirror`, manter (linha 9) | 156 chamadas |
| 5 | `conformidade` (R-CONTRIB): "PR indicado só por número" | 88 recusas; é forma, nenhuma violação | **Remover** | 88 chamadas |
| 6 | `vigia`: aviso de "contorno" | 1.090 avisos em 9 h de 26/11; pelo menos 160 com alvo "2>/dev/null" | **Remover o tipo "contorno"** (os outros avisos do vigia ficam): ruído ao dono, nenhum caso confirmado | 1.090 linhas em 9 h; lacuna em tokens |
| 7 | CI **bateria (pareceres)** | 23 de 94 runs de 26/11 vermelhos só por ela; não acha defeito | **Juntar ao F1**: some o job quando o parecer virar status do commit | 24% dos runs de 26/11 vermelhos de espera |
| 8 | CI suíte **python 3.14** (5 partes) e a suíte repetida no envio à develop | duplicam a 3.12; defeito só da 3.14: lacuna | **Remover** (fica instalação e fumaça na 3.14), como o F6 já propõe; a repetição na develop junta com "árvore já provada" | 5 partes por run; lacuna em minutos por check |
| 9 | Papel só de leitura do `aq` (`so_leitura` + `comandos_por_papel.aq`) | 91 recusas a papéis de leitura em 14 d; 12 só nesta auditoria (`head`, `tail`, `echo`, `cut`, `sha256sum`, `*`, `>`, `\`, crase, `gh run list`, `git ls-tree`) | **Juntar**: trocar a lista própria do `aq` pela lista geral `comandos` mais `gh run list/view` (que o brief de auditoria pede) | 12 voltas nesta tarefa; a medida do CI ficou lacuna por isso |

Manter (com a medida): posse de papel (46), caminho protegido (18), R-MAIN (13), R-VERIFY `--no-verify`/`hooksPath`/`--mirror`/develop movida (27), R-REVIEW "sem parecer aprovado" (41, até o F1), R-BRIEF (47), `agentes` teto e branch ocupada (77), catraca (o dono liberou 37 de 37, mas é a única trava de afrouxamento no servidor; proposta: registrar a regra que disparou para a próxima auditoria, sem trava nova).

## Lacunas que a próxima auditoria precisa
- Recusa por check do CI e por regra da catraca: precisa de `gh run view --log` (fora da lista do `aq`) ou do resumo do job gravado pelo CI.
- Os hooks não registram recusa (só o `pesado` grava no `recusas.log`): esta medida dependeu das transcrições.
- Defeito pego por hook: nenhum lugar liga a recusa ao defeito evitado; `docs/kanban/escapes.md` parou em 03/11.

## Como medir depois das remoções
Mesma contagem das transcrições, 14 dias depois. Sucesso: recusas por dia caem de 301 (4.216/14) para menos de 75, e nenhum escape novo em `escapes.md` ligado a um controle removido. Reversão: um escape ligado ao controle tirado volta o controle, pela retrospectiva.

Fontes do método: `docs/melhoria-continua.md` (medir antes de mudar, um controle por vez) e `docs/economia-de-tokens.md` (custo de chamada perdida).
