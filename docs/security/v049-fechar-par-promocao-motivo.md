---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-par-promocao-motivo
commit: 9285a659d373754a433d0417b9d6351e82445b66
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-12
---
# Review de segurança: v049-fechar-par-promocao-motivo (PR 1418, E1.1682, revalidação)

- ci: 9285a659d373754a433d0417b9d6351e82445b66 verde

Volta por delta: `forge-check parecer delta` de 60a07ac8..9285a659. No domínio: bin/forge-fechar (:1817-1819, a higiene do `motivo_par`) e tests/test_fechar_promover_dryrun.py (dois testes novos); fora: tests/mutantes/v049-fechar-par-promocao-motivo.json (M4 a M6, que miram as linhas novas; AR-12 conferido). A rodada anterior (head 60a07ac8) fica no git.

## Gatilhos
Gatilhos: controle (catraca da promoção para a homolog), script de fechamento que envia ao remoto (R-FLUXO, R-MAIN)

## Detalhe dos achados
Achado anterior: A1 (recomendado, não explorável, bin/forge-fechar:1816, stderr da catraca fora do corte e da troca de quebra de linha): corrigido em bin/forge-fechar:1818-1819 (todo caractere de controle vira espaço, depois os últimos 300 caracteres); provado por `test_stderr_da_catraca_vira_uma_linha_com_os_ultimos_300` e pelos mutantes M5 e M6. O `rc` fica salvo antes da higiene e `return "$rc"` não muda.

Ataques do brief, sondados de novo no head (cópia descartável com as linhas 133, 473-485, 1808-1821 e 1837-1841 do head sob `set -euo pipefail`, mais `echo SEGUE_P2` depois do P1):

| Sonda | Entrada | Resultado |
|---|---|---|
| T1 | blob esperado diferente | rc 1, "rc 2: SystemExit: … recusado … nada rodou dele"; não explorável |
| T2 | arquivo ausente | rc 1, "rc 2: FileNotFoundError"; não explorável |
| T3 | stderr com 500 caracteres, `\n[P2] FALSA`, `\r`, ESC, DEL, bytes inválidos, `$(touch …)` e crase, depois exceção com `\n[P3] FALSA`; em C, C.UTF-8 e en_US.UTF-8 | rc 1, uma linha só, corte em 300 com `...`, `\r`, ESC, DEL e `\n` viram espaço, nada executou (sem os arquivos-alvo); não explorável |
| T4 | `sys.exit(0)` no import e em `linha_de_promocao`, `BaseException` com `\nSEGUE_P2`, `KeyboardInterrupt` | rc 1, rc 2 no motivo, nunca rc 0; não explorável |
| T5 | `linha_de_promocao` devolve None com 200 kB no stderr; `sys.exit(1)` no import com 200 kB | rc 1 "não está na tabela" / rc 2 com o motivo cortado; o stderr não muda o rc; não explorável |
| T6 | catraca válida que devolve verdadeiro e escreve no stderr (controle) | rc 0, `SEGUE_P2`: só o rc 0 segue |

A recusa segue no P1, antes de qualquer `git push` (o primeiro é o do P4). Resíduo informativo, sem achado: o `[[:cntrl:]]` do shell não cobre o C1 em UTF-8 (U+009B passa em T3); o texto só vem do código da catraca de blob conferido com a origin/develop (T1), a mesma origem já julgada não explorável na rodada anterior.

Testes rodados no head: `python3 -m unittest tests.test_fechar_promover_dryrun.FecharPromoverP1Motivo` (5 testes, OK). A suíte inteira e os mutantes: o CI do head, verde fora dos checks que esperam o parecer. AR-5 conferido: `python3 -I` mantido.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura do delta e sondas locais; as varreduras de segredo, de workflow e o SAST da skill não estão no PATH desta estação (lacuna; o delta não toca workflow nem dependência).
