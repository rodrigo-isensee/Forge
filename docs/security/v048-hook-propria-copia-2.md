---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-hook-propria-copia-2
commit: c817c683a5283956bc226dbead74a593714c79a6
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: v048 (guia do conformidade, HOOK-PROPRIA-COPIA, E14.729), 1ª rodada do PR 1053 (E14.733)

Gatilhos: controle do Forge (texto do guia que descreve o alcance de uma guarda do hook `conformidade`).

Lido: `git diff f8e02d1d..c817c683` (`docs/hooks.md:71` e o fragmento `changelog.d/v048-hook-propria-copia-2.md`), ao lado de `hooks/conformidade.py` no mesmo head: `identificar_sessao` (4359), a chamada em `principal` (4950-4954), `fora_da_propria_copia` (4977-4991), `FERRAMENTAS_DE_ARQUIVO` (57) e `nome_unico` de `bin/forge-copia` (99-101). Só texto; código e fixtures não mudam.

## O texto contra o código
Cada promessa da entrada nova confere com o código; nenhuma promete mais do que ele faz:
- condição (raiz da sessão no clone do Forge, pasta corrente fora de projeto, só o `PreToolUse`, só com `agent_id`): `principal`, 4937-4950;
- ferramentas (Write, Edit, MultiEdit, NotebookEdit): `FERRAMENTAS_DE_ARQUIVO`, 57;
- caminho real com `..`, `~` e links: `realpath(join(pasta, expandir_home(caminho)))`, 4983;
- cópia é pasta com `.git` sob `wt/`; sufixo `-<papel>` com `-2`, `-3` opcional: 4984-4988, igual ao nome do `forge-copia --papel`;
- sob a raiz só a cópia própria libera; fora da raiz e fora de cópia não age: 4990-4991.

Sondas de ponta a ponta (sessão do Forge de brinquedo, `hooks/conformidade.py` do head, `agent_type: forge:tech-lead`), todas com o resultado que o texto descreve: Write na raiz (com a pasta corrente em `wt/` ou na raiz), em `<raiz>/.forge/run/x` e em `<raiz>/.forge/wt/saida/x` sem `.git`: rc 2, "raiz da sessão"; Edit em `~/.forge-contrib/wt/v1-qa-engineer/../v1-qa-engineer/a`: rc 2, "cópia de outro agente"; Write em `<raiz>/.forge/wt/v2-tech-lead/x` (com `.git`) e em `~/.forge-contrib/docs/x.md`: rc 0; a mesma chamada sem `agent_id`: rc 0 em todos; Bash `echo x > <raiz>/hooks/x.py` e `cp … <cópia alheia>/a` do subagente: rc 0, o limite declarado. No sandbox desta sessão, a raiz e `hooks/` aceitam escrita e o `.git` e o `.git/HEAD` não (`os.access`), como a frase do `.git` diz.

Achados das três revisões do PR 1044 (o texto de lá, reaberto aqui), todos fechados no `docs/hooks.md:71` do head:
- segurança A1 (o Bash do subagente grava na raiz e na cópia alheia): fechado, com a frase proposta no parecer de lá;
- segurança A2 ("com a pasta corrente fora de projeto"): fechado;
- QA A1 e review A2 (sob a raiz, a pasta de saída sem `.git` e o `.forge/run/` recusam): fechado, e as sondas acima o confirmam;
- QA A2 e review A1 (citação de `docs/security/hook-propria-copia-sandbox.md`, ausente): fechado no guia. O comentário de `hooks/conformidade.py:4974` e a `descricao` das fixtures `propria-copia-*` ainda citam o arquivo ausente; fora do delta (só texto), o PR o declara como cartão.

Observação sem achado: a guarda é por papel, não por agente: dois subagentes do mesmo papel (`<branch>-tech-lead` e `<branch>-tech-lead-2`) gravam um na cópia do outro. O texto diz a regra exata ("cujo nome não termina no `-<papel>`"), então não promete o isolamento por agente; o título "grava só na própria cópia" é a leitura curta dela.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do código, sondas no processo contra o hook do head (sem rede) e `os.access` no sandbox. Varredura de segredos não se aplica (delta só de texto, sem segredo em jogo). CI: no head `c817c683`, bateria, suíte 3.12 partes 1 a 5, instalação 3.14 e "árvore já provada" verdes; a catraca de lá ficou vermelha pelo corpo do PR sem "Projeto de origem" e "Como medir", corrigido depois: a catraca do `6606959d` (mesma árvore, mais os pareceres) passou. "bateria (pareceres)" espera este parecer.
