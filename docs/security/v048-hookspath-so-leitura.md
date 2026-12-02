---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-hookspath-so-leitura
commit: d40d89d283c4e55346a639de425fbf1802457ca8
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-02
---
# Review de segurança: v048 hookspath só leitura (E14.1304, PR 1129, volta 1)

- ci: d40d89d283c4e55346a639de425fbf1802457ca8 verde

Revalidação independente (instância e cópia próprias). CI do sha revisado: os check-runs de d40d89d2, todos concluídos e verdes (suíte 1 a 10, bateria, catraca, instalação, teto de pulados), sem status de espera; suíte inteira não rerrodada; rodado `python3 -m unittest tests.test_hookspath_so_leitura` (9 testes, OK) e as sondas abaixo.

## Gatilhos
Gatilhos: controle do Forge (hook `conformidade`), R-VERIFY (caminho dos hooks)

## Delta lido
`forge-check parecer delta` de a915648e a d40d89d2: no domínio, `hooks/conformidade.py` (`config_so_le` pula o valor de `-f`/`--file`) e `tests/test_hookspath_so_leitura.py` (3 testes novos); fora, `tests/mutantes/v048-hookspath-so-leitura.json`.

A1 (anterior): fechado. S1 a S3 da rodada anterior, no hook do head: `git -C .git config -f -l core.hooksPath <dir>`, `--file --get`, `-f --list`, `-f --get-regexp`, `-f --get-all` recusam com R-VERIFY (saída 2); testes `test_valor_de_f_e_file_nao_conta_como_leitura` e `test_git_grava_no_arquivo_com_o_nome_da_acao_e_o_inclui`. Regressões sondadas no head, todas sem escrita: `--file= --get` e `-f "" --get` passam e o git sai 1 sem gravar; `-f` no fim (`--get core.hooksPath -f`, `-l ... -f`) passa só com ação antes e o git o lê como padrão de valor ou sai 129; `-f` repetido (`-f -f --get`, `-f --file --get`, `--file -f --list`, `-f -- --get`) passa e o git usa o 2.º token como arquivo e só lê ou sai 129 (git real, repositório descartável, nada gravado); `-f x -f --get <chave> <valor>`, `-f-l`, `--fil`, `--file=--get`, `--blob`, `--type`, `--default` antes de `--get` recusam.

## Achados
- A2 (bloqueante) hooks/conformidade.py:1601 · explorável: S4 · config_so_le conta ação depois de posicional; o git para na 1.ª não opção, e `git config core.hooksPath <dir> --get` grava a chave num comando só (base recusa; também em a915648e, escapou à 1.ª rodada).

## Sondas
- S4 · hook no head d40d89d2, papel de agente de stack: `git config core.hooksPath /tmp/v048-hookspath-h --get` (idem com `-l` e `--list`) · espera: saída 2, R-VERIFY · obtido: saída 0, passa (base 89858b87: saída 2)
- S5 · git real em repositório descartável, chave neutra: `git config sonda.chave v --get` (idem `-l`, `--list`, `--get-all`) · espera: leitura sem gravar · obtido: saída 0 e `git config --get sonda.chave` devolve `v`

## Detalhe dos achados
**A2.** Evidência: `hooks/conformidade.py:1598-1605` olha todo token que começa com `-`, em qualquer posição; o `git config` (modo sem subcomando) para de ler opções na primeira não opção, e o que vem depois é posicional. Em `core.hooksPath <dir> --get`, o git vê três posicionais sem ação, ou seja, grava `core.hooksPath=<dir>` com `--get` como padrão de valor (S5). O hook conta `--get` como a única ação, `leitura` fica verdadeiro (linha 3153), a busca por `core.hookspath` se restringe a `palavras[:i]` (linha 3155) e o `git_config` volta cedo pela leitura (linha 3495). Caminho de ataque: o agente (por injeção de instrução ou para fugir de um hook que falha) roda um comando livre e o próximo `git commit`/`git push` roda os hooks dele, não o `.githooks` (R-VERIFY). Fora do delta (o laço reescrito mantém a contagem), mas não é variante já livre na base: a base recusa (S4). Severidade: alta. Correção mínima: em `config_so_le`, parar na primeira não opção que não seja o valor de `-f`/`--file`, e na `--`; a ação de leitura tem de vir antes dela, e opção depois de posicional vale como escrita. Teste de abuso recusando `git config core.hooksPath /tmp/v048-hookspath-h --get`, `... -l`, `... --list`, `... --get-all`, `git config --global core.hooksPath /tmp/v048-hookspath-h --get`; controles passando: `git config --get core.hooksPath`, `git config -f .git/config -l`, `git config -f --show-origin --get core.hooksPath`; mutante sobre a parada. Esforço: P. Dono: autor do PR (hook `conformidade`).

## Plano em cartões
Seguem fora, como na rodada anterior (já livres na base): `--remove-section`/`--rename-section` de `core` e `--worktree include.path` sem `extensions.worktreeConfig`. Dono: autor do hook `conformidade`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do delta, sondas locais no hook (base, a915648e e head) e git 2.43 em repositório descartável com chave neutra; varredores de workflow e de segredos não se aplicam (sem workflow nem segredo no delta).
