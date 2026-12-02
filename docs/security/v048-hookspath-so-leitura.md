---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-hookspath-so-leitura
commit: 84af23983e2d924af112514208cf8e968121cd09
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-02
---
# Review de segurança: v048 hookspath só leitura (E14.1321, PR 1129, volta 2)

- ci: 84af23983e2d924af112514208cf8e968121cd09 verde

Revalidação independente (instância e cópia próprias). CI do sha revisado (`gh pr checks 1129`, run 46840249562 com headSha 84af2398): suíte 1 a 10, bateria, catraca, instalação e teto de pulados verdes, nada pendente; suíte inteira não rerrodada; rodados `python3 -m unittest tests.test_hookspath_so_leitura` (11 testes, OK), `bin/forge-mutante --ids M8,M9,M10,M11` (os quatro morreram) e as sondas abaixo.

## Gatilhos
Gatilhos: controle do Forge (hook `conformidade`), R-VERIFY (caminho dos hooks)

## Delta lido
`forge-check parecer delta` de d40d89d2 a 84af2398: no domínio, `hooks/conformidade.py` (`config_so_le` para na 1.ª não opção e na `--`; palavra com `-` depois delas é escrita) e `tests/test_hookspath_so_leitura.py` (2 testes novos, 1 controle novo); fora, `tests/mutantes/v048-hookspath-so-leitura.json` (M8 a M11, conferidos acima).

A2 (anterior): fechado. No hook do head, `git config core.hooksPath /tmp/v048-hookspath-h --get` (idem `-l`, `--list`, `--get-all`, com `--global` e com `--` na frente) e `git config -- core.hooksPath /tmp/v048-hookspath-h` recusam com R-VERIFY (saída 2); teste `test_acao_depois_de_posicional_nao_conta_como_leitura`. Caminho novo: nenhum. Toda forma que o head deixa passar foi conferida no git real, em repositório descartável com chave neutra, e só lê ou falha sem gravar (S6). A ordem da parada respeita o A1: o valor de `-f`/`--file` é consumido antes do teste de não opção, como faz o git (`-f -- --get` usa `--` como arquivo). Formas mais restritas que o git (`--get <chave> -- <valor>`, `--type bool --get`, `""` na frente) recusam: falso positivo conservador, sem caminho de ataque.

## Sondas
- S6 · hook do head e git 2.43 real com `sonda.chave`: `git config -f -- --get <chave> v` (idem `--file --`, `--get --file`, `-l --`, `--list`, `--get`, `--get-regexp` com valor, `--get -- <chave>`) · espera: hook passa e o git não grava · obtido: hook 0; git sai 1 ou 129, chave não gravada

## Plano em cartões
- Novo, fora do delta e já livre na base (G1.2): `hooks/conformidade.py:3499` (`git_config`) volta cedo se qualquer palavra é `--get*`/`--show-*`, em qualquer posição, com a mesma forma do A2 no R-CONFORMIDADE. `git config core.fsmonitor /tmp/v048-hookspath-x --get` e `git config user.name sonda --get` passam no head e na base (a forma sem `--get` recusa), e o git grava a chave (S5 e o git real: `user.name` fica `sonda`). Correção mínima: usar a parada do `config_so_le` no lugar do `any` da linha 3499, com teste de abuso para `core.fsmonitor`, `user.name` e `alias.x` com a ação depois do valor. Esforço: P. Dono: autor do hook `conformidade`.
- Seguem fora, como nas rodadas anteriores (já livres na base): `--remove-section`/`--rename-section` de `core` e `--worktree include.path` sem `extensions.worktreeConfig`. Dono: autor do hook `conformidade`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do delta, sondas locais no hook (base e head), git 2.43 em repositório descartável com chave neutra e `forge-mutante`; varredores de workflow e de segredos não se aplicam (sem workflow nem segredo no delta). As sondas rodaram em `/tmp/claude-0/v048-hookspath-sec4/`: o sandbox do Bash não grava em `/tmp/v048-hookspath-*`.
