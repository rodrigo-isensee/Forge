---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-branch-padrao
commit: 0b0694ab4eda0a640b7267c5c97c9757a886e6f2
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049 (PR 1313, clone --branch igual à branch padrão, lote F1, E1.929)

1ª rodada no head 0b0694ab (base 436483d2). Lido o delta inteiro: `bin/forge-copia` (arquivo de controle; `seguir_a_branch` `:212-221` e o ramo do clone em `main` `:792-801`), `bin/forge-testes` (uma linha do mapa, só amplia o que roda), `tests/test_forge_copia.py` (`Cria.test_switch_que_falha_apaga_a_copia` passa a `--branch develop/x`, que segue provando o switch -c que falha), `tests/test_forge_copia_branch_padrao.py` (novo), as três specs de mutante e o fragmento do changelog. CI do head: todos os checks da suíte, a instalação e a catraca verdes (`gh pr checks`); só `bateria (espera parecer)` pendente, que espera este parecer. Testes do delta, um por vez (`FORGE_SUITE_PROCS=1`): `tests.test_forge_copia_branch_padrao` 6 OK; `tests.test_forge_copia` 144 OK.

## Gatilhos
Gatilhos: arquivo de controle (bin/forge-copia), remoção de pasta (rmtree da cópia na falha), git sobre a cópia (config de upstream)

## Achados

## Sondas

## Detalhe dos achados
**A cópia que fica nunca segue branch de outro commit.** `:215` compara o sha de `refs/heads/<b>` com o do ponto de partida (`ponto_de_partida`, que no caso de branch existente é sempre `refs/remotes/origin/<b>`: a branch padrão do clone está no remoto por construção); diferente, sai com "diverge" e a cópia é apagada. Provado por `test_branch_que_diverge_do_head_remoto_falha_sem_culpar_o_ponto` (falso do git que faz a branch local andar depois do clone), com o mutante da guarda `:215` em `tests/mutantes/v049-copia-branch-padrao.json`. Falha de leitura nos dois lados cai no switch, que falha: falha fechada.

**Sem upstream.** `:219` tira `branch.<b>.remote` e `.merge` com `--unset-upstream` só na cópia (`-C copia`/`cwd=copia`); falha nisso sai 1. Provado por `test_branch_padrao_fica_sem_upstream` (que também confere o `.git/config` da origem byte a byte) e `test_upstream_que_nao_sai_falha_com_1`, com os mutantes das duas metades da guarda `:219` na mesma spec. Sondei o caminho `--revisao` com `--branch` igual à padrão (fora dos testes): rc 0, HEAD no head remoto e `git config --get-regexp` das chaves `branch.*` vazio (rc 1), o que cumpre COPIA-REVISAO.

**Nenhum caminho de falha novo deixa cópia pela metade.** Os três motivos novos (diverge, switch, upstream) e os antigos desaguam no mesmo `if falha:` (`:798-801`), que apaga a cópia e sai 1; a spec nova tem o mutante que tira essa remoção (`:798`). O ramo novo só entra com `a.branch` (o `--d2` segue no switch `--detach`) e com `refs/heads/<b>` já presente no clone recém-criado, o que só a branch padrão da origem satisfaz. `<b>` já passou pelo `check-ref-format` e pela recusa de `-` antes (`:762-764`); nenhum valor do usuário entra como opção do git.

**Ataques do lote F1.** 1: `test_branch_padrao_do_clone_segue_nela_no_head_remoto` (mutante da guarda `:794`). 2: `test_branch_padrao_fica_sem_upstream`. 3: `test_branch_que_diverge_...` (apaga, como o lote mandou deixar ao desenho). 4: `test_branch_nova_segue_o_caminho_de_sempre` (linha "criei" igual). 5: suítes `D2` e `Revisao` de `tests/test_forge_copia.py` verdes sem edição, mais a sonda acima. 6: `Cria.test_clone_com_base_que_nao_existe_falha_com_1` verde; o mutante dele em `tests/mutantes/v0481-copia-base.json` e o do switch que falha em `tests/mutantes/v048-forge-copia-origem-3.json` foram reancorados na linha nova com o mesmo efeito (o switch roda sem ponto; o switch que falha deixa de falhar).

**Privilégio novo:** nenhum. Antes, `--branch main` com a origem na develop já dava cópia numa branch protegida pelo switch -c; agora a branch padrão também, sem upstream, e o envio a ela segue barrado pelo pre-push e pela proteção do remoto. Não há afrouxamento: as recusas de destino tomado, de nome e de base inexistente não mudam.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do delta, os dois módulos de teste acima e uma sonda local (`clone --revisao --branch develop` numa origem de teste no scratchpad). Faltam no PATH gitleaks, zizmor, semgrep e osv-scanner (lacuna). O delta não traz segredo, dependência nem workflow.
