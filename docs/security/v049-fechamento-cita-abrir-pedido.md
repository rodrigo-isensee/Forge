---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-fechamento-cita-abrir-pedido
commit: 675ddd48fa814efa3ccb5fda215ec63f93e9a882
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-09
---
# Review de segurança: v049 fechamento cita abrir-pedido-release (E1.1256, PR 1373, classe T)

- ci: 675ddd48fa814efa3ccb5fda215ec63f93e9a882 verde

`gh pr checks 1373`: o run CI do head 675ddd48 concluiu com sucesso (suíte 1/10 a 10/10, instalação, passos, catraca, teto de pulados, python 3.14, verificações longas); no head atual (7720132a, só pareceres de review e QA somados) falta só o check que espera este parecer. Suíte inteira não rodada aqui (PARECER-LE-O-CI).

## Gatilhos
Gatilhos: documentação de controle do fluxo de release (forge-fechar --corte, pedido da marca).

## O que foi lido
Diff de 675ddd48 contra a base ac420853: `docs/fechamento-integrador.md` (+1 linha, a 111, zero removidas) e `changelog.d/v049-fechamento-cita-abrir-pedido.md` (novo). `bin/`, `scripts/` e `tests/config.json` fora do diff (`git diff --quiet ac420853 675ddd48 -- tests/config.json bin scripts`: rc 0).

| Ataque do lote (corpo do PR) | Conferência | Resultado |
|---|---|---|
| 1. Pedido aberto à mão no lugar errado | o texto bate com `abrir_pedido_da_marca` (bin/forge-fechar:2036-2045: pasta `$quadro/docs/pedidos`, `--versao --pedidos`, rc 0 aberto, rc 1 `já existia`, outro código só aviso em stderr com o comando; `--dry-run` só imprime; chamadas em 2096, 2099 e 2114, com o ramo já no origin ou depois do PR) e com o `main` de scripts/abrir-pedido-release.py:133-148 (2 na recusa, 1 se existe, 0 gravado; `O_CREAT|O_EXCL|O_NOFOLLOW` em 125, nunca sobrescreve) | contido |
| 2. Texto que enfraquece o `--corte` | linhas 109 (CORTE-PELO-CONTADOR) e 110 (CORTE-MARCA-PRONTA) sem `+` nem `-`; a linha nova diz que a falha é só aviso e o `--corte` segue | contido |
| 3. Invariante de `tests/config.json` apagado | arquivo fora do diff | contido |

A mão "só se a ferramenta recusar (sai 2)" estreita o caminho manual e exige citar a saída no pedido: não afrouxa nenhum controle. A lista de recusas do texto omite `--depende-de` fora da forma, opção que o forge-fechar nunca passa; sem efeito na chamada documentada. Nenhum segredo, comando de rede ou permissão novos.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática e `git diff`; varreduras de segredo e de workflow não se aplicam (só documentação, sem workflow nem código no diff).
