---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.49.2
branch: melhoria/v049-marca-0492
commit: c03e6b31c8e6ca0fd358cb646a73b33a07b84c94
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: release-0.49.2 (PR 1304, marca da 0.49.2 e leva contra a main, E2.4)

Escopo: `origin/main..c03e6b31`, 255 commits, 174 arquivos, os 24 PRs juntados desde a marca da 0.49.1 e a marca. A main (46fbd738) só andou por merges de promoção, com a árvore igual ao merge-base 85924a89 (`git diff 85924a89 origin/main` vazio). Depois do Revisar-sha, a branch só recebeu os pareceres de devops (da285b31), QA (b1da3eeb) e review (fa0517ef), todos em docs/. Nenhum deles cai no domínio de segurança.

Gatilhos: controles do Forge (.githooks/pre-push, hooks/pesado.py, catraca e medida do teto, forge-check selar/entrega/brief, git neutro do forge-check e do hook parecer, forge-fechar trava e espera do rótulo, forge-copia limpar e varrer), workflows ci.yml e diario.yml (ação de terceiro).

## Resumo
Aprovado. Os 24 PRs têm o parecer de segurança `aprovado` em docs/security/<branch>.md. Um script conferiu cada `commit:` desses pareceres contra o head mesclado. Os merges de PR na develop têm o `^2` igual ao `headRefOid` do PR (24/24), e o `commit:` é ancestral do head em todos. Entre o `commit:` e o head entrou só:
- pareceres em docs/, em 19 PRs;
- a junção da develop sem conflito, em 1266, 1289, 1290 e 1291: o `--remerge-diff` de todos os merges da leva é vazio;
- no 1282, o 3f041570, que veio da QA depois do parecer de segurança. Ele muda só `tests/apoio_sandbox.py` (o `identificador` do `exigir`). Na execução direta do arquivo, o ID `__main__.` vira o nome dele, só se o arquivo está em tests/. O CI roda pela descoberta (`tests.` + nome), então a lista `PODEM_PULAR` não ganha entrada nova. Não abre furo.

A marca (c03e6b31) só toca os dois plugin.json (0.49.1 → 0.49.2), o CHANGELOG e os 23 fragmentos que ela apaga (`git diff origin/develop HEAD`: 26 arquivos; a develop está em 9206a573, ancestral do head).

## As 12 regras afrouxadas (PRs com o rótulo afrouxa-regra)
A leva não muda docs/regras/ nem tests/config.json. Dois PRs afrouxam de fato, com decisão do dono. Os outros dez levam o rótulo por tocar arquivo protegido e apertam ou ficam neutros. Nenhum abre furo explorável:
- 1284 (bin/forge-check:9153): afrouxa R-BRIEF, com DECISÃO DO DONO de 06/12 08:00 e 08:01 (v049). Nas etapas de parecer, uma branch ausente de origin, com o remoto lido pelo `ls-remote`, passa com `aviso: commit:` e grava a ponta local no Revisar-sha. O `forge-check pr` segue conferindo os pareceres contra o head enviado. O A1 do item (o sha no clone do portão) está na ideia PR1284-A1-PARECER-NOVO-SHA-NO-CLONE.
- 1293 + 1295 (bin/forge-check:10412 a :10431): a recusa de selar com pergunta aberta é nova e aperta. A exceção que só avisa afrouxa. O 1293 entrou na develop antes da volta dos A1 e A3 do parecer dele (Histórico v049, 12:57). O 1295 fechou os dois:
  - a etapa casa sem caixa (`re.I`);
  - o aviso exige `afrouxa-regra` como palavra no literal (:10427).
  - O A2 (`tipo=afrouxa-regrax`) segue em ideia, não explorável.
  - `tests.test_selo_e_entrega.SelarPerguntaAberta` rodou aqui: 12 OK.
- 1286 (.github/workflows/ci.yml:412 e :535, diario.yml:77): setup-node 4.4.0 → 7.2.0, fixado por sha. O sha bate com a tag v7.2.0 (`gh api .../git/ref/tags/v7.2.0` dá 8fccf151, commit). Não mexe em `permissions:` nem em gatilho. Neutro.
- 1274 (bin/forge-check:2753, bin/forge_tamanho.py:50): a medida do teto conta link e gitlink, com `--ignore-submodules=none`, e falha fechada no `--raw`. Aperta.
- 1272 (bin/forge-check:11236 e :11248): o brief cita a cópia já criada só se:
  - não for link;
  - for do mesmo origin;
  - for repositório próprio ou worktree registrada;
  - estiver limpa.
  Os A1 a A3 do item estão fechados e o A4 está em ideia (COPIA-GIT-INTERNO-POR-LINK). Neutro.
- 1283 (bin/forge_pareceres.py:318 e :331): o `git_lido` ignora a config global e a de sistema, menos `credential.*` e `safe.directory`, que são repassados. Um `insteadOf` do usuário não desvia mais o origin lido. A credencial vem da config do próprio usuário, sem fronteira nova. Aperta.
- 1292 (bin/forge-check:609 e :612, bin/forge_pareceres.py:25): textconv e filtros da config da cópia ficam zerados, e entra `--no-textconv` em diff, log e show. Aperta. Os A1 e A2 do item são não exploráveis e estão em ideia (E1.815, E1.817).
- 1270 (.githooks/pre-push:653): `FORGE_SEMAFORO_ESPERA_S` fora de `^[1-9][0-9]{0,5}$` cai em 300 s antes da conta aritmética. Isso fecha o `$( )` de `a[...]` e o semáforo órfão. Aperta.
- 1281 (bin/forge_tamanho.py:93 a :120): o motivo do teto só vale visível, fora de comentário e de bloco HTML. Aperta.
- 1287 (skills/esperar-estado/SKILL.md:41, envio-longo.md): o embrulho grava o código real (`echo "rc=$?"`), e o 3 do forge-fechar deixa de virar rc=1. Neutro.
- 1288 (bin/forge-check:4295): o log de mutação com a linha `base= mb=` (rodada dirigida) não vale como prova. Aperta.

Fora do rótulo, entraram na leva:
- hooks/pesado.py:175 (1266, folga de 4 GB): DECISÃO DO DONO de 05/12 18:26, com o trecho do dono confirmado em 06/12 07:42 e 07:44. Aperta o semáforo.
- bin/forge-fechar:623, :677 e o laço `kill -0` do `fim` (1273, 1289): a espera do rótulo sai com 6 sem merge, e a trava por PR sai em TERM, INT e HUP com o filho ainda vivo.
- bin/forge-copia:67 a :70, :418, :443 e :482 (1290, 1291): o `--seco` e o `varrer` (só `--seco`) nunca apagam. O git da cópia roda com BLINDADO (sem hook, fsmonitor, lazy fetch nem `ext::`). A config local é lida antes de qualquer outro git e conferida contra uma lista positiva. `tests.test_forge_copia_varrer` rodou aqui: 14 OK.
- bin/forge-atualizar:49 (1280): `status --porcelain -z`, e git com erro para sem mexer.
- bin/forge_apoio_testes.py e scripts/pesos-do-ci.py (1296, 1276): só medida, sem efeito em controle.

## Recomendados abertos nos itens (em ideia, não seguram)
Todos têm `não explorável:` no parecer do item e estão em docs/kanban/ideias.md do controle:
- 1296 A1: estouro com cota de mais de 308 dígitos (E1.844).
- 1297 A1: custo quadrático do `descontar_editadas` (E1.852).
- 1272 A4: `.git` interno por link (COPIA-GIT-INTERNO-POR-LINK).
- 1290 A1: caminho sem repr no motivo (PR1290-A1-REPR-NO-MOTIVO).
- 1284 A1: sha no clone do portão (PR1284-A1-PARECER-NOVO-SHA-NO-CLONE).
- 1292 A1 e A2: `--no-ext-diff` no `diff` e `ls-files -m` (E1.815, E1.817).
- 1293 A2: token inteiro do tipo (E1.827).

O A1 e o A3 do 1293, sem a marca, foram fechados no 1295 (acima).

Pendência de governança, para o dono (R-DECISAO), fora do código: o rótulo afrouxa-regra do 1286, do 1292 e do 1293 foi aplicado pelo Controlador entre 12:05 e 12:57 (Histórico v049). Isso foi antes da DECISÃO DO DONO de 13:53, que lhe deu essa delegação, e contra as de 10:55 e 11:32. A segurança dos três está conferida acima. Fica para o dono confirmar se a delegação das 13:53 cobre esses três rótulos.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito.
- ci: c03e6b31c8e6ca0fd358cb646a73b33a07b84c94 verde

CI do Revisar-sha c03e6b31:
- run 47912255561 (CI): suíte 10/10, bateria (python 3.14, passos, pareceres, verificações longas, suíte verde), instalação, teto de pulados e árvore já provada em success; os jobs de push na develop, skipped.
- runs 47912255565 (Catraca) e 47912255573 (Obsoletas) em success.

O CI do head fa0517ef (só os pareceres das outras etapas) está em curso e não toca o domínio.

Ferramentas: gitleaks, osv-scanner, zizmor, actionlint e semgrep faltam no PATH. É lacuna registrada, e nada foi instalado (R-CUSTO). O que rodou aqui:
- busca de padrões de credencial nas linhas acrescentadas: nada;
- leitura dos diffs de código da leva;
- o script de âncora (`commit:` de cada parecer contra o head do PR, e o `^2` de cada merge);
- `--remerge-diff` das junções;
- as duas classes de teste afetadas citadas acima.

Por ordem do brief, nenhuma suíte nem mutante rodou aqui.
