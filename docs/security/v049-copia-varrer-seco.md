---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-varrer-seco
commit: 99639bd3e1b5355b39fe5a5b5d02ee6d5c1f4005
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049, varrer --seco (PR 1291, E1.823, volta 1)

Revalidação do parecer reprovado (ea308c26, head e564db6b) no delta e564db6b..99639bd3 (`forge-check parecer delta`): no domínio, só `bin/forge-copia`; fora, `tests/test_forge_copia_varrer.py` e `tests/mutantes/v049-copia-varrer-seco-3.json`, lidos como prova do A1. CI do head 99639bd3: todos os jobs de suíte, bateria e instalação verdes; só falta o check que espera o parecer.

## Gatilhos
Gatilhos: execução de git em cópia escrita por agente (config e hooks da cópia, A7), remoção e listagem fora do sandbox (A3, A4, A8)

## Detalhe dos achados
**A1 (bloqueante na rodada anterior): fechado.** `bin/forge-copia:70-71` define `BLINDADO` (`--no-lazy-fetch`, `--no-optional-locks`, `core.fsmonitor=false`, `core.hooksPath=/dev/null`, `protocol.ext.allow=never`), usado em todo git que roda na cópia: `tomado` (`:137`), `avaliar` (`:380`, o `g` que `fora_do_fechamento`, `sujeira`, `head_do_pr_mesclado` e o `worktree remove` do `apagar` herdam) e `conferir_entrada` (`:460`). O mesmo `avaliar` serve ao `varrer` (`:479`) e ao `limpar` (`:421`). Os git sem o prefixo (`:78`, `:163`, `:198`, `:214-220`, `:362` primeiro termo, `:434-435`, `:537`, `:564-573`) rodam na pasta de onde se chama ou na cópia recém-criada pelo próprio `clone`, não numa cópia escrita por agente. Prova: `test_a7_hook_da_copia_nunca_roda_no_varrer`, `..._com_refspec_do_pr` (as sondas S1 e S2 da rodada anterior) e `test_a7_hook_da_copia_nunca_roda_no_limpar` passam no head (14 testes OK) e os três caem com `core.hooksPath=/dev/null` tirado do `BLINDADO` (rodado no scratchpad; o mutante está em `tests/mutantes/v049-copia-varrer-seco-3.json`).

**`--no-lazy-fetch` equivale ao `GIT_NO_LAZY_FETCH=1` do A7:** sim. Com git 2.53, `git --no-lazy-fetch diff --ext-diff` passa `GIT_NO_LAZY_FETCH=1` ao processo filho e o mesmo comando sem a opção não passa (sonda no scratchpad): a opção exporta a variável, então vale também para os subprocessos do git. Num git sem a opção, todo git do `BLINDADO` falha e a cópia fica (falha fechada).

**Fetch do `refs/pull` no `--seco` (`bin/forge-copia:308`): cartão para a PR-4, não achado desta PR.** O fetch já existia na base (o `limpar`, COPIA-LIMPAR-PR-MESCLADO) e fica fora do delta (G1.2). Sem caminho de ataque: com o `BLINDADO` nenhum hook, fsmonitor nem `ext::` roda; no `varrer` a URL do origin é a do projeto (A3) e a config está na lista positiva (A7). O efeito é só gravar objetos, o `FETCH_HEAD` e, com refspec `refs/pull` na config, uma ref de rastreio na cópia do próprio agente, o que contradiz o "nada muda" do `--seco`, não a segurança. Cartão (dono: tech-lead, PR-4): o `--seco` sem fetch (ou fetch para um repositório de objetos temporário) e o teste que compara as refs e os objetos da cópia antes e depois.

**Cartão (fora do delta, não sondado):** no `limpar` (fora do `varrer`), a config local da cópia não passa pela lista positiva da condição 3 nem pela conferência do origin (só no clone em `--detach`); `ls-remote` e `fetch` leem chaves de transporte da cópia. Se o `limpar` rodar fora do sandbox, levar a guarda do A7 (`CONFIG_PERMITIDA`) e do A3 também a ele. Dono: tech-lead, PR-4.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: `forge-check parecer delta`, leitura do diff e dos git de `bin/forge-copia`, a suíte do varrer no head e no mutante sem `core.hooksPath` (scratchpad), sonda do `--no-lazy-fetch` com diff externo. Sem varredura de segredos nem de dependências: o delta não toca nenhuma das duas.
