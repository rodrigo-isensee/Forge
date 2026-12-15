---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-conformidade-atualizar-help
commit: 7096e2a5067ad8442c413c3d301ba7b1dd002d18
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-15
---
# Review de segurança: v049 (E1.2401, PR 1534, revalidação da volta E1.2393)

Gatilhos: hook de conformidade (guarda de comando do agente), R-CONFORMIDADE.

## Delta lido
`forge-check parecer delta` de 2637561e..7096e2a5: no domínio, `hooks/conformidade.py` (2976, 4244, 4263) e `tests/test_conformidade_verde.py` (ATUALIZACAO_AINDA_RECUSADA); fora, o fragmento do changelog e `tests/mutantes/v049-conformidade-atualizar-help.json`, que ganhou o mutante da condição nova em `hooks/conformidade.py:4263` (o job `mutação (specs do diff)` está verde).

## Achados anteriores
- A1 (bloqueante) hooks/conformidade.py:4263 · fechado. A ajuda só passa quando `escritas[:1] == palavras[:1]`, ou seja, quando o comando foi escrito sem lançador. Quem chama sem `escritas` (o applet em 2954 e o shell em 2974) cai no valor `()` e fica com a recusa: falha fechada.

## Conferência
Rodei o hook da base `e2259c84`, o da rodada anterior `2637561e` e o do head, no mesmo projeto descartável (rc da base/anterior/head):
- S1, S2 e as variantes `-I-h`, `-i--help`, `--replace=--help`, `-I--help forge-atualizar`, `-0 -I`, `-L1 -I`, `/usr/bin/xargs`, `env xargs`, `nohup xargs`, `timeout 9 xargs`, `xargs -I --help env forge`, dentro de `bash -c` e `eval`: 2/0/2. Fechado.
- `env`, `nohup`, `sudo`, `command`, `exec` e `xargs` sem `-I` antes de `forge atualizar --help`: 2/0/2. O comentário do hook agora bate com o comportamento.
- Legítimos: forma direta, `X=1` antes, caminho absoluto, aspas, `| head`, subshell, chaves, `bash -c` com só a ajuda, `forge voltar-versao -h`, `forge-atualizar --help` e `forge-voltar-versao -h`: 2/0/0, sem mudança.
- Argumento extra e encadeamento (`--help --sim`, `--help; forge atualizar`) e função com `forge` no corpo atrás do xargs: 2/2/2.
- A volta só aperta: nenhuma entrada passa no head e é recusada em `2637561e`. Nada novo foi aberto.
- O teste novo `tests.test_conformidade_verde.AjudaDaAtualizacao` passa localmente (2 testes, OK).

### Cartão fora do delta (já passava na base e2259c84)
- Uma função do shell como lançador, `f(){ "$@"; }; f forge atualizar --sim`, dá rc 0 na base e no head: o hook não lê o corpo chamado pelo nome da função. É da mesma família do alias e do script próprio, que já estão nos cartões da rodada anterior. Dono: quem mantém `hooks/conformidade.py`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do delta e execução local do hook nas três revisões, com entradas escritas à mão (sem executar o atualizar). Varreduras de segredo e de dependência não se aplicam: o delta é só código do hook e teste.

- ci: 7096e2a5067ad8442c413c3d301ba7b1dd002d18 verde
Checks do Revisar-sha concluídos e verdes (10 partes da suíte, instalação, mutação das specs do diff, bateria longa, passos e conferência da catraca), fora `catraca`, `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer ou o rótulo.
