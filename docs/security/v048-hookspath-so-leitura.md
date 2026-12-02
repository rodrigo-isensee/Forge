---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-hookspath-so-leitura
commit: a915648ea0ac07f98ac918818fc4083936a2a4ee
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-02
---
# Review de segurança: v048 hookspath só leitura (E14.1295, PR 1129)

- ci: a915648ea0ac07f98ac918818fc4083936a2a4ee verde

Revisão independente (instância própria, cópia própria), só o diff contra a develop (base 89858b87). O CI do sha revisado: `gh pr checks 1129` e os check-runs do sha, todos concluídos e verdes (suíte 1 a 10, bateria, catraca, instalação, teto de pulados); suíte inteira não rerrodada; rodado só o teste novo de abuso (`python3 -m unittest tests.test_hookspath_so_leitura`: 6 testes, OK) e as sondas abaixo.

## Gatilhos
Gatilhos: controle do Forge (hook `conformidade`), R-VERIFY (caminho dos hooks)

## Achados
- A1 (bloqueante) hooks/conformidade.py:1596 · config_so_le não pula o valor de -f/--file: `git -C .git config -f -l core.hooksPath <dir>` vira leitura e passa (o git grava `.git/-l`); com `git config --worktree include.path ./-l`, já livre na base, o caminho dos hooks muda. Furo novo (base recusa; S1, S2, S3).

## Sondas
- S1 · hook no head a915648e, papel de agente de stack: `git -C .git config -f -l core.hooksPath /tmp/v048-hookspath-h` (idem `git config --file --get core.hooksPath /tmp/v048-hookspath-h`, `git config -f --list core.hooksPath /tmp/v048-hookspath-h`) · espera: saída 2, R-VERIFY · obtido: saída 0, passa
- S2 · mesmo comando no hook da base 89858b87 · espera: saída 2, R-VERIFY · obtido: saída 2, R-VERIFY (o furo é do PR)
- S3 · git real em repositório descartável, chave neutra: `git -C .git config -f -l sonda.chave v`; `git config --worktree include.path ./-l`; `git config --get sonda.chave` · espera: o git grava o arquivo `-l` e o inclui · obtido: `.git/-l` com a chave, include no `.git/config`, valor `v` efetivo

## Detalhe dos achados
**A1.** Evidência: `hooks/conformidade.py:1596-1598` conta como opção todo token que começa com `-`, inclusive o que o git consome como valor de `-f`/`--file` (as duas estão em `OPCOES_DA_LEITURA`, `hooks/conformidade.py:285`). Em `-f -l`, o `-l` é o nome do arquivo para o git, mas a função o conta como a ação de leitura; sem ação, o git grava `<chave> <valor>` nesse arquivo. Como `leitura` é verdadeiro (`hooks/conformidade.py:3146`), a busca por `core.hookspath` fica só em `palavras[:i]` (linha 3148), e o `git_config` volta cedo porque `-l` está em `CONFIG_LEITURA` (linha 3488). Caminho de ataque: o agente (por injeção de instrução ou para fugir de um hook que falha) roda dois comandos livres: o de S1 com `-C .git` e um diretório próprio de hooks, e `git config --worktree include.path ./-l` (sem `extensions.worktreeConfig`, o `--worktree` grava no `.git/config`; passa na base por `hooks/conformidade.py:3510`). O próximo `git commit`/`git push` roda os hooks do atacante e não o `.githooks` (R-VERIFY). Os tokens que servem de nome de arquivo são as 5 ações de `LEITURA_DA_CONFIG`: `--get`, `--get-all`, `--get-regexp`, `--list`, `-l`. Severidade: alta. Correção mínima: em `config_so_le`, pular o token seguinte a `-f` e a `--file` sem `=` antes de contar (o valor nunca conta como opção nem como ação); teste de abuso com `git -C .git config -f -l core.hooksPath /tmp/v048-hookspath-h`, `git config --file --get core.hooksPath /tmp/v048-hookspath-h` e `git config -f --get-regexp core.hooksPath /tmp/v048-hookspath-h` recusando, e controle `git config -f --show-origin --get core.hooksPath` (arquivo `--show-origin`, ação `--get`) passando; mutante sobre o pulo. Esforço: P. Dono: autor do PR (hook `conformidade`).

Conferido sem achado: `-c core.hooksPath=` antes do `config` segue recusado (`palavras[:i]`); `GIT_CONFIG_COUNT/KEY/VALUE` na linha recusa por variável; abreviada (`--ge`, `--get-c`, `--unset-a`), agrupada (`-le`), `--no-get`, `--type`, `--default`, `--` e duas ações recusam (lista fechada em `OPCOES_DA_LEITURA`); `--list core.hooksPath <v>` e `--get set core.hooksPath <v>` passam e o git as trata como leitura ou erro de uso (saída 129, nada gravado); `;` e `&&` com escrita na mesma linha recusam pela parte de escrita. Vazamento: o valor de `core.hooksPath` e as origens de `--show-origin` são caminhos locais, sem segredo; `git config --list` (que pode mostrar URL de remoto com credencial) já era livre na base e o PR não muda o alcance dele.

## Plano em cartões
Fora do delta (já livres na base; pela ordem do dono, cartão e não achado):
- `git config --remove-section core` e `git config --rename-section core <x>`: apagam o `core.hooksPath` sem citar a chave (sondado: saída 0 na base e no head). Dono: autor do hook `conformidade`.
- `git config --worktree include.path <arquivo>` sem `extensions.worktreeConfig` grava no `.git/config` comum (`hooks/conformidade.py:3510` aceita o `--worktree` para toda chave protegida, inclusive `include*`); é o segundo passo do A1 e serve a qualquer chave vinda de arquivo incluído. Dono: autor do hook `conformidade`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, sondas locais no hook (base e head) e git em repositório descartável com chave neutra; varredores de workflow e de segredos não se aplicam (sem workflow nem segredo no diff).
