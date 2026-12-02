---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-ambiente-caminhos-do-isolamento
commit: 8d7a5d71554dc773643704aadc320666fa1eee08
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-02
---
# Review de segurança: v048 (E14.1374, segurança do E14.1373 AMBIENTE-CAMINHOS-DO-ISOLAMENTO)

Sem PR nem CI para a branch: a suíte inteira fica para o CI do PR; este parecer não afirma CI verde. Rodados aqui: `tests.test_isolamento_caminhos` e `tests.test_preparar_estacao` (27 testes, OK) e shellcheck em `scripts/preparar-estacao.sh`, `scripts/jarvis` e `scripts/jarvis-forge` (rc 0).

Gatilhos: proteção do login (denyRead do isolamento do Bash), preparo da estação, abertura do jarvis e do jarvis-forge.

## Achados
- A1 (recomendado) scripts/preparar-estacao.sh:507 · não explorável: plantar o atalho em ~/.config ou ~/.claude exige escrita fora do sandbox. O atalho é seguido para dentro de /workspaces, incluindo áreas que o agente grava (.forge-contrib, o clone); o changelog diz "fora do home não é seguido". Alinhar o texto ou restringir.
- A2 (recomendado) scripts/preparar-estacao.sh:557 · não explorável: a prova é de funcionamento, não a proteção. Com bwrap que não esconde nada e as pastas vazias, a prova dá verde; conferir dentro que cada caminho é ponto de montagem (/proc/self/mountinfo) fecharia o verde falso.

## Sondas

## Detalhe dos achados
**Ataques do brief, conferidos:**

| Ataque | Resultado | Prova |
|---|---|---|
| destino criado com permissão larga ou dono errado | pasta nasce 0700 (`mkdir -m 700`), arquivo 0600 (`umask 077`), mesmo com umask 0; existente larga sob o home é apertada (`chmod go-rwx`, nunca afrouxa); dono diferente vira conflito sem mexer | `test_destino_nasce_0700_mesmo_com_umask_aberta_e_pasta_larga_e_apertada`; hoje `~/.claude/gh` está 755 na estação e seria apertada |
| atalho plantado para fora do home seguido ao criar o destino | `readlink -m` resolve o caminho inteiro (atalho final e pais) antes de criar; destino fora do home e da área persistente vira conflito sem criar nada; `~/../x`, `~/./../y`, `~`, `~/.` e caminho absoluto fora do home saem já no filtro (normpath + prefixo `home/`) | `test_atalho_plantado_para_fora_do_home_nao_e_seguido_nem_ganha_destino`, `test_atalho_cuja_pasta_pai_sai_do_home_nao_e_seguido`; sonda local com as cinco entradas: nada criado fora |
| prova que dá verde falso | bwrap ausente, bwrap recusando, bwrap que sai 0 sem rodar, ou que roda sem esconder com conteúdo presente: vermelho. Resta o caso de A2 (pastas vazias e bwrap que não esconde): verde | testes `test_prova_*`; sonda local para A2: rc 0 |

**Nada afrouxa:** o diff não toca nenhum settings nem a lista denyRead; o script só lê a lista (`caminhos_isolamento`), cria o que falta com modo fechado ou aperta o que existe. Um settings que o agente controla não encolhe a proteção: a proteção real é aplicada pelo Claude Code com os settings todos, e a prova da abertura soma sempre `~/.claude/settings.json` (gravação negada pelo sandbox) aos do projeto (sonda local: lista do projeto vazia, a do home ainda conta). Também não leva a criação para fora do home: entradas fora de `home/` são descartadas antes de qualquer criação, e na abertura do jarvis só se prova, nada se cria. A criação (`--container`) lê só o settings do clone de origem e o do home, ambos com gravação negada ao agente. O pior que um settings hostil faz é criar pasta ou arquivo vazio, fechado, sob o home, ou apertar a permissão de algo do próprio usuário: sem ganho de leitura.

**A1:** `dentro_de_home_ou_persistente` aceita `/workspaces/*`. Caminho: atalho `~/.config/gh` apontando para `/workspaces/.forge-contrib/x` (sem destino) faz o preparo criar a pasta 0700 lá; o login do gh iria para uma área que o agente lê pelo caminho físico. Pré-condição: escrever em `~/.config` ou `~/.claude`, negado ao agente no sandbox; sem sandbox, o agente já lê `~/.config/gh` direto, então o caminho não dá ganho. Sonda local: criado. Correção mínima: só `$HOME` (o layout legítimo é `~/.config/gh -> ~/.claude/gh`), ou, se a área persistente for precisa, recusar destino sob as áreas de `allowWrite` (`~/.forge-contrib`, `/workspaces/.forge-contrib`) e sob o clone; e o changelog dizer o que o código faz. Severidade baixa; esforço P; dono: devops-engineer.

**A2:** a checagem de dentro só detecta isolamento desligado se o caminho tem conteúdo. Na estação real `~/.claude/gh` costuma ter o login, então pega; em container novo, não. Não reduz confidencialidade (a prova só decide se a sessão abre). Correção mínima: no `sh -c`, exigir que cada caminho apareça como ponto de montagem em `/proc/self/mountinfo`. Severidade informativa; esforço P; dono: devops-engineer.

**Limite declarado:** o bwrap real não aninha no sandbox; os testes usam bwrap falso, e a prova real fica para o CI e para o dono. A invocação da prova (`--ro-bind / /`, `--tmpfs`, `--ro-bind /dev/null`) imita a do isolamento, mas não é a do Claude Code.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: shellcheck (rc 0); gitleaks e semgrep ausentes no PATH (lacuna; o diff não traz segredo, só caminhos).
