---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-par-promocao-motivo
commit: 60a07ac863308aeb0495e960f3fcd02e111ae284
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-12
---
# Review de segurança: v049-fechar-par-promocao-motivo (PR 1418, E1.1655)

- ci: 60a07ac863308aeb0495e960f3fcd02e111ae284 verde

Escopo: `git diff c47babc8...60a07ac8` (bin/forge-fechar `par_de_promocao` e o P1 do `promover_marca`, o teste `FecharPromoverP1Motivo`, os mutantes M1 a M3, o alinhamento do IL-M69/IL-M71 e o fragmento do changelog). Primeira rodada: sem parecer anterior (`forge-check parecer delta` não achou o arquivo).

## Gatilhos
Gatilhos: controle (catraca da promoção para a homolog), script de fechamento que envia ao remoto (R-FLUXO, R-MAIN)

## Achados
- A1 (recomendado) bin/forge-fechar:1816 · não explorável: o stderr que a catraca escreve fora da exceção entra inteiro no motivo_par (sem o corte de 300 nem a troca da quebra de linha) e forja linha na mensagem do P1 (sonda S8); só roda a catraca de blob conferido com a develop

## Sondas

## Detalhe dos achados
Ataques do brief, cada um sondado numa cópia descartável (`h.sh` montado com as linhas 133, 473-485, 1808-1818 e 1834-1838 do head, mais `echo SEGUE_P2` depois do bloco do P1). Todos param no P1 com rc 1, antes de qualquer `git push` (o primeiro é o do P4, bin/forge-fechar:1857); só rc 0 segue.

| Sonda | Entrada | Resultado |
|---|---|---|
| S0 | catraca real, blob certo, 0.9.0 / 0.9.0-rc1 | rc 0 `SEGUE_P2` / rc 1 "não está na tabela" (controle) |
| S1 | blob esperado `0000…` | rc 1, "não consegui ler… (rc 2: SystemExit: … recusado … nada rodou dele)"; não explorável |
| S2 | blob esperado `ausente` | rc 1, mesma recusa; não explorável |
| S3 | arquivo ausente | rc 1, "rc 2: FileNotFoundError"; não explorável |
| S4 | exceção com `\n`, `\r`, ESC, `$(touch …)`, crase, `%s`, 400 caracteres | rc 1; nada executou (sem o arquivo-alvo), `\n` vira espaço, corte em 300; `\r` e ESC passam (ver abaixo); não explorável |
| S5 | `sys.exit(0)` no import e `raise SystemExit(0)` em `linha_de_promocao` | rc 1, "rc 2: SystemExit: 0"; não explorável |
| S6 | `BaseException`, `KeyboardInterrupt` | rc 1, rc 2 no motivo; não explorável |
| S7 | `linha_de_promocao` devolve None com 100 kB no stderr | rc 1 "não está na tabela"; o stderr não muda o rc; não explorável |
| S7b | `sys.exit(1)` no import com 100 kB no stderr | rc 2 (o `SystemExit` é pego), para no P1; não explorável |
| S8 | catraca que escreve `a\n[P2] FALSA\n` no stderr e levanta | rc 1; o motivo traz a linha `[P2] FALSA` (A1) |
| S9 | `os._exit(0)` sem blob esperado / com blob diferente | rc 0 `SEGUE_P2` / rc 1 recusa sem rodar |

A1: evidência bin/forge-fechar:1814 (o corte e a troca valem só para o texto da exceção) e :1816 (`2>&1` leva todo o stderr do processo ao `motivo_par`, impresso por `die` em :1836). Caminho de ataque: nenhum realista; o texto só vem do código da catraca que passou na conferência do blob com a origin/develop (S1, S2, S9b) ou, com a conferência desligada pelas variáveis dos testes, do próprio operador; quem escreve esse código já decide a catraca. O `\r` e o ESC de S4 têm a mesma origem, e o resto do texto (caminho da árvore do operador, hexadecimal do blob, versão casada por `[0-9A-Za-z.-]{1,40}` em :1832) não carrega controle. Severidade: informativa. Correção mínima: higienizar o `motivo_par` no shell depois da captura (trocar caracteres de controle por espaço e cortar em 300), cobrindo o stderr inteiro e não só a exceção. Esforço: P. Dono: o autor da E1.1647 (tech-lead).

S9 (`os._exit(0)` sem conferência) é anterior ao PR (a versão da base também saía 0) e só existe com `FORGE_FECHAR_TESTE=1` e `FORGE_FECHAR_COPIA_LIVRE=1`; com conferência, nada roda do arquivo que difere (S9b). O `|| rc=$?` dentro da função e o `r=$?` (local do `promover_marca`) leem o rc certo; o `set -e` não interfere (sondas acima, com `set -euo pipefail`). AR-5 (python sem -I) e AR-12 (spec de mutante desatualizada) conferidos: `-I` mantido, IL-M69 e IL-M71 alinhados ao texto novo.

Testes rodados no head: `python3 -m unittest tests.test_fechar_promover_dryrun.FecharPromoverP1Motivo tests.test_fechar_lote.Promover.test_versao_fora_da_tabela_de_promocoes_para_no_p1` (4 testes, OK). A suíte inteira e os mutantes: o CI do head (verde fora dos checks que esperam o parecer); o `forge-mutante` local recusou pela carga da máquina.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura do diff e sondas locais; as varreduras de segredo, de workflow e o SAST da skill não estão no PATH desta estação (lacuna; o PR não toca workflow nem dependência).
