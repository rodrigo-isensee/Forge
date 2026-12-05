---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-selar-premissas
commit: 756a3057eddbdfd33e497fbb9ba6e554381a67cf
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (BRIEF-SELAR-CONFERE-PREMISSAS, PR 1255, E1.562)

Gatilhos: controle do Forge (`bin/forge-check`, `brief selar` e `brief` via `avaliar_brief`).

- ci: run 47546810066 no head 756a3057 vermelho: suíte parte 3/10 (`test_hooks_volta_corpus.CorpusDaVoltaUnica.test_corpus_nos_dois_hooks`, passos do interpretador 7151732 acima do teto 7150166 com ruído 0) e `bateria`, que a agrega. Não é de segurança: os hooks carregam `bin/forge-check` como módulo (`hooks/_comum.py:2491`) e o código novo de nível de módulo sobe a medida; é do autor (nova medida do corpus). As outras 9 partes, instalação e catraca verdes.
- rodado aqui: `tests.test_selo_e_entrega.SelarPremissas` e `tests.test_citacao_p2` (30 testes, OK) e as sondas abaixo, fora da árvore, sobre o mesmo harness (`origin` local e `gh` falso que registra o argv). Mutantes e suíte não rodados aqui (CI).

## Ataques do corpo
- A1 (PR de outra branch sela): contido, `bin/forge-check:10320-10322`; `test_pr_da_prova_que_nao_e_o_da_branch_reprova`.
- A2 (branch sem PR sela): contido (`{}` de `pr_da_branch` cai no `elif`); `test_pr_da_prova_sem_pr_na_branch_reprova`.
- A3 (sem rede trava o selo): contido, só `aviso:` (`bin/forge-check:10318-10319`); `test_gh_sem_rede_so_avisa`.
- A4 (PR certo reprova): contido; `test_pr_da_prova_igual_ao_da_branch_sela`.
- A5 (falso mais frouxo): o falso só responde ao argv exato; conferido. Mas o contrato do argv não está fechado do lado do script (A1 abaixo, S1).
- A6 (caminho inexistente no Entregar sela): contido; `test_caminho_inexistente_no_entregar_reprova`.
- A7 (o criado reprova): contido; `test_caminho_criado_pela_entrega_ou_existente_sela`. A lista fechada de `LINHA_QUE_CRIA` (`bin/forge-check:10304`) é falso negativo declarado no corpo; não é caminho de ataque.
- A8 (refatoração muda o `Ler`): contido; `caminhos_ausentes_do_ler` só delega, `refs=()` mantém as refs de antes; `CaminhoDoLer` verde.
- Leitura fora do permitido: não há leitura de conteúdo; só `os.path.exists` e `git cat-file -e` (existência, como o `Ler` já fazia). A ref `refs/heads/<branch>:<rel>` começa por `refs/` e não vira opção do git. Saída passa por `nome_seguro`/`caminho_impresso`; o número do PR é `int`.

## Achados
- A1 (bloqueante) bin/forge-check:10316 · O `Branch:` do texto do brief vai cru ao `pr_da_branch`, como argumento do gh: valor com hífen inicial vira opção (S1). Um `--jq`/URL forjado faz o gh devolver o número que a prova cita e a trava aceita valor forjado. Validar com `branch_de_trabalho_valida`; inválido, só `aviso:`.
- A2 (recomendado) bin/forge-check:10303 · não explorável: o número só é lido logo depois da ação; `gh pr checks --required 9`, `-R o/r 9` e a URL do PR escapam (S2) e o brief sela como antes do PR. Falso negativo da trava, sem ganho para ninguém; cartão para cobrir opção antes do número e URL.

## Sondas
- S1 · brief com `Branch: --repo=o/r` e PQ `gh pr checks 9`, `brief selar` com gh falso que registra o argv · espera: gh não chamado com a opção (Branch inválida só avisa) · obtido: argv `pr view --repo=o/r --json number,state,headRefOid`
- S2 · PQ `gh pr checks --required 9`, `gh pr checks -R o/r 9` e `gh pr view https://github.com/o/r/pull/9`, PR da branch #7 · espera: premissa reprova · obtido: rc=0 e nenhuma linha premissa nas três (controle `gh pr checks 9`: rc=1)

## Detalhe dos achados
A1. Evidência: `bin/forge-check:10313` lê `Branch:` por `\bBranch:\s*(\S+)` (`bin/forge-check:3177`) e `bin/forge-check:10316` o passa a `pr_da_branch` (`bin/forge-check:10897`), que monta `["gh", "pr", "view", branch, ...]` sem `--`. Até este PR o único chamador passava branch de linha de comando; agora entra texto de brief. O mesmo defeito já foi barrado no parecer (A2 da E14.60, `branch_de_trabalho_valida`, `bin/forge-check:1860`). Caminho: quem escreve o brief (o Jarvis, por erro ou instrução injetada) põe no `Branch:` uma opção do `gh pr view` (`--jq=...`, `--template=...`, `--repo=...`) ou a URL de outro PR; o gh responde o número escolhido e a premissa (a) passa com PR forjado. Sem shell (lista de argumentos) e só `pr view` (leitura), por isso severidade baixa; bloqueia por ser defeito provado num controle com gatilho e regressão de um padrão já exigido. Correção mínima: em `premissas_do_brief`, `branch = branch_de_trabalho_valida(raiz, branch)` antes de chamar o gh; inválida, a linha `aviso: premissa: ... não conferido (Branch inválida)`, e a S1 vira teste (o falso já recusa argv fora do contrato). Esforço P. Dono: autor da E1.545.

A2. Evidência: `PR_NA_PROVA` exige o número logo após a ação. Caminho: nenhum atacante ganha (sem o PR, a prova também não era conferida); é cobertura. Correção: aceitar opções entre a ação e o número e a URL `/pull/<n>` do próprio repositório. Esforço P. Dono: autor da E1.545, por cartão.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, testes do módulo, sondas locais com gh falso. Varredura de segredos e de workflows não se aplica ao diff (sem workflow, dependência nem segredo).
