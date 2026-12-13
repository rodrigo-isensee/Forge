---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-fechamento-cita-abrir-pedido
commit: 675ddd48fa814efa3ccb5fda215ec63f93e9a882
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-09
---
# QA: v049 fechamento cita abrir-pedido-release (E1.1255, PR 1373, classe T)

- ci: 675ddd48fa814efa3ccb5fda215ec63f93e9a882 verde

`gh pr checks 1373` no head 675ddd48: todos os checks concluídos e verdes (suíte 1/10 a 10/10, instalação, pareceres, passos, catraca, teto de pulados, python 3.14, verificações longas); só pulam os de push na develop. Suíte inteira não rodada aqui (PARECER-LE-O-CI). O commit 501dd82e (head da branch) só soma o parecer do review em docs/reviews/.

## Critério → teste → resultado
Diff de 675ddd48 contra a base ac420853: 2 arquivos, 3 linhas acrescentadas, nenhuma removida (`changelog.d/v049-fechamento-cita-abrir-pedido.md`, `docs/fechamento-integrador.md`).

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Linha 111 acrescentada na seção do `--corte`, só acréscimo | `git diff ac420853 675ddd48`: 1 linha `+`, zero `-` | n/a | passou |
| Texto bate com `abrir_pedido_da_marca` (bin/forge-fechar:2036) | leitura: pasta `<quadro>/docs/pedidos`; comando `--versao --pedidos`; rc 1 imprime `já existia`; rc diferente de 0 e 1 só avisa em stderr com o comando; `--dry-run` só imprime; chamada com ramo já no origin e após o PR (linhas 2096, 2099, 2114) | falha só aviso | passou |
| Texto bate com o `main` de scripts/abrir-pedido-release.py | leitura: sai 2 por versão fora da forma, pasta inexistente ou simbólica, `Depende de:` sem origem, erro ao gravar; sai 1 se o pedido existe, nunca sobrescreve (`O_EXCL`) | nunca sobrescreve | passou |
| CORTE-PELO-CONTADOR e CORTE-MARCA-PRONTA iguais | diff: linhas 109 e 110 sem `+`/`-` | n/a | passou |
| `tests/config.json` não mudou | `git diff ac420853 675ddd48 -- tests/config.json`: 0 linhas | n/a | passou |
| Fragmento do changelog | `changelog.d/v049-fechamento-cita-abrir-pedido.md`, seção Alterado, uma entrada | n/a | passou |

Vermelho antes do verde e mutação: não se aplicam (classe T, só documentação, sem teste nem código novo; os testes que guardam o trecho existem e rodaram verdes no CI).

Observação sem efeito: a lista de recusas do texto não cita `--depende-de` fora da forma (também sai 2); o forge-fechar nunca passa essa opção, então a frase continua verdadeira para a chamada dele.
