---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-conformidade-leitura-variavel
commit: 2bf5a23e1c5c5a933cc093f9f9b727509b4b040b
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 HOOK-LEITURA-COM-VARIAVEL (E14.511, PR 1036, volta 1, E14.601)

- ci: 2bf5a23e1c5c5a933cc093f9f9b727509b4b040b verde

`gh pr checks 1036` no head (run 46325612905, headSha igual ao `commit:`): suíte 1/5 a 5/5, passos, pareceres, python 3.14, verificações longas, instalação, teto de pulados, árvore já provada e catraca (conferência e espera rótulo) `pass`; fora do critério só `bateria` e `bateria (pareceres)`, que esperam parecer (PARECER-LE-O-CI).

## Delta (be407ceb até 2bf5a23e)
Domínio do QA: `tests/test_hooks.py`, 13 fixtures `tests/hooks/conformidade/leitura-variavel-*`, 2 specs de mutantes. Código: `VARIAVEL_LIDA` agora `\$\?|^\$(?:TMPDIR\b|\{TMPDIR\})` e a recusa de `<` junto de crase, quebra de linha e `#`.

## Achados do parecer anterior
| Achado | Caso de ataque | Resultado no head (função direta) |
|---|---|---|
| A1 (`$IFS`) | `HEAD$IFS--output=F` | recusa (False) |
| A1 (`$_`) | `echo -- --output=F && git log $_` | recusa (False) |
| A2 heredoc | `cat <<$X` | recusa (False) |
| A2 entrada | `cat $F<$G` | recusa (False) |
| A2 caminho sensível | `cat ~/.ssh/$F` | recusa (False) |
| controle (libera) | `git log $TMPDIR/x`, `git log $? `, `git log ${TMPDIR}/a >/dev/null`, `git log "$TMPDIR/x"` | liberam (True) |
| A3 (recomendado, mutante da origem do valor) | M11 a M14 novos | todos morrem |

## Provas locais (ordem do dono 29/11 20:51)
- `python3 -m unittest` nos 3 testes do tema em `tests.test_hooks.Hooks` (fixtures, recusa por guarda, sublinhado): `Ran 3 tests ... OK`.
- `bin/forge-mutante` das 2 specs com `--base be407ceb --processos 2`: `base=be407cebf94c638b0e45a45ca07cbc76b70037c1 ... rev=2bf5a23e1c5c5a933cc093f9f9b727509b4b040b`, M1 a M14 `morreu` (M2 por erro, herdado da volta anterior), rc=0. Toda linha de guarda mudada no diff (`VARIAVEL_LIDA` e o filtro `<`) tem mutante (M11 a M14).
- Vermelho: não rerrodado com `forge-testes --vermelho`; M11 e M14 voltam a guarda à forma da base e os testes novos caem, o que mostra que falham sem a correção.
- Suíte inteira, teste de custo e catraca: no CI do head, verdes acima.

## Resultado
Os cinco casos de ataque do A1 e do A2 agora são recusados e a lista fechada libera só `$?` e `$TMPDIR` no início da palavra. Nenhum bug novo.
