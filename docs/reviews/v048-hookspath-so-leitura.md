---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-hookspath-so-leitura
commit: a915648ea0ac07f98ac918818fc4083936a2a4ee
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-02
---
# Review: v048 (E14.1293, PR 1129, 1ª rodada no head a915648e)

Escopo lido: `git diff 89858b87..a915648e` (Base-sha do brief): `hooks/conformidade.py`, `bin/forge-testes`, `tests/test_hookspath_so_leitura.py`, `tests/mutantes/v048-hookspath-so-leitura.json`, `changelog.d/v048-hookspath-so-leitura.md`. Item da etapa E14.1282 (HOOKSPATH-SO-LEITURA).

## Verificação
- ci: a915648ea0ac07f98ac918818fc4083936a2a4ee verde
- Fonte do CI: `gh run list --commit a915648e` · CI, Catraca e Obsoletas `completed success`; `gh pr checks 1129` já mostra o head a8a57ec3 (parecer de QA, só `docs/qa/`).
- Teste do diff, à mão: `python3 -m unittest tests.test_hookspath_so_leitura` · 6 testes, OK.
- Mutantes declarados: `bin/forge-mutante --processos 1 tests/mutantes/v048-hookspath-so-leitura.json` · M1 a M6 morreram (linhas 1596, 1597, 1598, 3146, 3148).
- Cobertura das guardas: `bin/forge-mutante --cobertura --base 89858b87` · linhas 1596, 1597, 3146 e 3148 cobertas.
- Tamanho (H1): cerca de 14 linhas de código em `hooks/conformidade.py` e 1 em `bin/forge-testes`, um comportamento; dentro do teto.

## Leitura (checklist)
1. Pedido: liberar só a leitura de `core.hooksPath` e manter recusada toda escrita, também misturada a uma leitura. A leitura passa (`--get`, `--get-all`, `--list`, `--show-origin`, `--file=x --get`), a ativação `git config core.hooksPath .githooks` segue passando (sondada na branch: rc 0), e `-c` antes do `config` segue recusado (`palavras[:i]`).
2. `config_so_le`: exige uma única ação de leitura (soma == 1) e todas as opções nas duas listas; abreviada (`--unset-a`), agrupada (`-le`), `--type=` e segunda ação caem fora e recusam. Falha: o valor de `-f`/`--file` (forma separada) entra na lista de opções; `-f --get` conta `--get` como a ação, mas para o git `--get` é o nome do arquivo e o comando grava (A1).
3. Realinhamento: o commit e5c616ba só trocou a ordem das linhas `leitura =` e `ativacao =`, deixando `ativacao` idêntica à da base para o `forge-mutante` não a ver como guarda apagada; as duas atribuições são independentes, sem efeito no comportamento.
4. Mutantes: um por linha de guarda mudada (M1 a M6), cada um com teste de comportamento por subprocesso; nenhum lê a fonte.
9. Commits: `feat` e três `test`, coerentes.

## Achados
- A1 (bloqueante) hooks/conformidade.py:1596 · `git config -f --get core.hooksPath /tmp/v048-hookspath-h` passa no hook (rc 0; na base, rc 2), e o git grava a chave no arquivo `--get`; com um link `--get` para `.git/config` a escrita chega ao repositório (sondado). Pule o valor de `-f`/`--file` e teste a recusa.

## Sondas
- S1 · hook da branch, `git config -f --get core.hooksPath /tmp/v048-hookspath-h` · espera: rc 2, R-VERIFY core.hooksPath · obtido: rc 0 (o mesmo com `--file --list` e `-f -l`; a base dá rc 2)
- S2 · `git config -f --get core.hooksPath /tmp/v048-hookspath-h` num repositório com o link `--get` para `.git/config` · espera: chave do repositório intacta · obtido: rc 0, `git config --get core.hooksPath` devolve `/tmp/v048-hookspath-h`

## Parecer
Reprovado. A leitura e a ativação passam e os mutantes M1 a M6 morrem, mas `config_so_le` trata o valor do `-f`/`--file` como opção: a escrita `git config -f --get core.hooksPath <x>` passa como leitura, e a base a recusava (regressão de R-VERIFY). hooks/conformidade.py:1596 · o valor de `-f`/`--file` separado conta como ação · ao montar `opcoes`, pule a palavra depois de `-f`/`--file` sem `=` (como o `git_config` faz com `CONFIG_COM_VALOR`), com teste de recusa de `-f --get`, `--file --list` e `-f -l` e mutante da linha nova · severidade: bloqueia.
