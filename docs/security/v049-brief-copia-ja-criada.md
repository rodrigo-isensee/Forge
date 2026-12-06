---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-brief-copia-ja-criada
commit: 17142de1ceafecdcf2ff3d296a829a9853a66366
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-06
---
# Review de segurança: v049 (BRIEF-COPIA-JA-CRIADA, PR 1272, volta 2, E1.714)

Gatilhos: controle do Forge (`bin/forge-check`, `copia_ja_criada` e `repositorio_proprio`, a cópia que o brief manda o agente usar).

- ci: 17142de1ceafecdcf2ff3d296a829a9853a66366 com suíte 10/10, bateria, instalação, teto de pulados e catraca conferência verdes (`gh pr checks 1272`, rc=0); pendentes só "bateria (espera parecer)" e "catraca (espera rótulo)", que esperam este parecer e o rótulo do dono.
- rodado aqui: as sondas S1 a S7 e dois controles legítimos, importando `bin/forge-check` do head num HOME temporário (clones, worktrees, gitfile e links locais, sem rede); os testes novos `test_gitfile_para_o_git_de_outro_agente_nao_conta`, `test_worktree_do_clone_de_outro_agente_nao_conta` e `test_gitfile_para_a_worktree_de_outro_agente_no_pedido_nao_conta` (3 OK).

## Leitura (delta)
- `forge-check parecer delta`: 0e6da613..17142de1; no domínio só `bin/forge-check` (`repositorio_proprio` nova, `:11187-11196`, chamada em `copia_ja_criada`, `:11207`); testes e specs de mutante fora do domínio.
- `repositorio_proprio` roda pelo `git()` único (GIT_NEUTRO): `rev-parse --git-common-dir` e `worktree list` na candidata não executam hook nem fsmonitor dela.
- Falha fechada: erro do `rev-parse` ou do `worktree list` dá False; a raiz sem `--git-common-dir` deixa só o clone próprio passar.

## Achados anteriores
- A1 (link aceito): segue corrigido, S1 dá `-2`.
- A2 (outro origin): segue corrigido, S2 dá `-2`.
- A3 (gitfile e worktree do clone de outro agente): corrigido em `bin/forge-check:11192` (git-common-dir é `<cópia>/.git` ou o do pedido) e `:11196` (a cópia é worktree registrada nele); S3, S4, S5 e S7 dão `-2`; clone próprio e worktree do pedido seguem aceitos (C1, C2).

## Achados
- A4 (recomendado) bin/forge-check:11192 · não explorável: clone próprio com `.git/objects` e `.git/refs` trocados por links para o `.git` de outro agente passa (S6); exige montar à mão, por Bash, o que já escreve direto na cópia do outro (limite declarado do hook), sem ganho novo. Cartão.

## Sondas

## Detalhe dos achados
Sondas executadas (espera `-2` = não conta como já criada; controles esperam o nome sem sufixo):
- S1 link `wt/x-qa-engineer` para a cópia do developer: obtido `x-qa-engineer-2`.
- S2 clone de outro origin: obtido `x-devops-engineer-2`.
- S3 pasta com gitfile `gitdir: wt/x-developer/.git`: obtido `x-architect-2`.
- S4 worktree tirada do clone do outro (ele em `--detach`): obtido `x-designer-2`.
- S5 `.git` da candidata como link de pasta para o `.git` do outro: obtido `x-pm-2` (o `worktree list` dá o caminho real do principal, que não é a candidata).
- S6 clone próprio com `.git/objects` e `.git/refs` como links para os do outro: obtido `x-ux` (passa; A4).
- S7 gitfile para `proj/.git/worktrees/<worktree de outro agente no pedido>`: obtido `x-sre-2`.
- C1 clone próprio do mesmo origin: `x-analyst`; C2 worktree do repositório do pedido: `x-writer`.

**A4.** Evidência: `bin/forge-check:11192-11196` confere o git-common-dir e o registro da worktree, não o conteúdo interno do `.git`. Caminho: um agente com Bash apaga `objects` e `refs` do próprio clone e liga os do outro; os commits dele caem nos objetos e na ref do outro. Não explorável: nenhum erro de uso produz isso, e quem o monta já pode `git -C <cópia do outro> commit` pelo Bash, que o hook declara fora do que fecha (`hooks/conformidade.py:5212-5225`, só Write/Edit); a guarda não é a fronteira contra esse agente. Severidade: baixa. Correção mínima, se o cartão for aceito: recusar a candidata cujo `.git/objects`, `.git/refs` ou `.git/packed-refs` seja link (`os.path.islink`). Esforço: P. Dono: developer.

Com a correção do A3, não sobra outro jeito de dar a cópia de outro agente por já criada sem montar o `.git` à mão (A4) ou escrever direto nela.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do delta e sondas em Python da biblioteca padrão; nenhuma varredura externa (o delta não toca dependência, workflow nem segredo).
