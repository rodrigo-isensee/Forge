---
tipo: revisao-devops
contrato: 1
pedido: release-0.50.7
branch: melhoria/release-0.50.7
commit: 05eccffafe1ee353c71ec7807eeb389898ebf177
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-25
---
# Review de devops: release-0.50.7

Leva da 0.50.7 contra a `main` (74d493495..05eccffaf). Parti da leitura antecipada, feita em d4b561793, e li o que veio depois: os dez PRs juntados em 25/12 e a marca refeita.

afrouxamento real: sim (a versão contra a `main`; a marca contra a `develop`: não)

## Achados

- A1 (recomendado) .github/workflows/catraca.yml:67 · `actionlint` e `zizmor` não estão na estação; os três workflows mudados foram lidos à mão e rodaram no CI. Instalar por `scripts/preparar-estacao.sh`.

## Detalhes

Aprovado: a marca publica como a anterior, o `release.yml` não mudou e não há defeito de pipeline, de publicação ou de volta.

### O que veio depois de d4b561793
Os dez PRs não tocam `.github/`, `.githooks/`, `hooks/`, `scripts/` nem `tests/config.json`; o pipeline é o da leitura antecipada. Juntos, mudam `bin/`, inclusive o que o CI usa (`forge-testes`, `forge-mutante`) e o que faz a atualização e a volta (`bin/forge_versoes.py`). A primeira rodada da `develop` com os dez juntos (51846097123, em 489e496f1) passou, em 12 min. No head revisado, a rodada do PR passou; falta só a espera dos pareceres.

O defeito avisado na primeira marca, atualização recusada em projeto limpo com filtro do git na config, saiu com o #1776, e o aviso saiu do `CHANGELOG.md`. O ensaio de QA com os dez PRs atualizou com e sem o filtro (`docs/kanban/leva-0507-qa-2.md`, leitura, não parecer).

### A versão publica sozinha neste head
Sim, no push da `main`. `plugin.json` em 0.50.7, seção `## [0.50.7]` presente (cerca de 23 mil caracteres, que viram as notas), `changelog.d/` só com o `README.md`, tag `v0.50.7` ausente no remoto. O merge simulado com `origin/main` e com `origin/homolog` é limpo e a árvore é a do head (1f4bee03). A leva toca caminho de guarda, então a release sai sem a marca "sem guarda".

Com prova (run de push da `develop` verde e concluído, com a mesma árvore), o `release.yml` leva cerca de 40 s. Sem prova, roda a suíte em 10 partes. Para ter a prova, não mesclar outra coisa na `develop` até o run do merge deste PR terminar: um merge novo o cancela.

### Promoção e volta
O corpo do PR 1775 não descreve nenhuma das duas. Valem assim:
- **Promoção:** `promocao/0.50.7` no commit da `develop` que receber este PR com os pareceres. A branch tem de apontar um ancestral da `develop`; commit feito só nela reprova "Nada pula degrau". Os PRs para `homolog` e `main` pedem o título `[afrouxa-regra: R-CONFORMIDADE, R-QA ...]`, o rótulo do dono posto depois do último push e, na `main`, o corpo com a tabela dos rotulados.
- **Volta, por projeto:** `forge voltar-versao`, num terminal fora do Claude Code, com o ponto de retorno da atualização. Sem ele, recusa. Mudança não salva ou estado que não se lê também recusam: resolver a causa e repetir.
- **Volta para todos:** reverter na `main` pelo fluxo e publicar 0.50.8. Tag e release publicadas ficam. Sem migração nova, não há dado a desfazer.

### Catraca contra a main
Rodei o `tests/catraca.py` da `main` sobre o head, com o título que declara `R-CONFORMIDADE` e `R-QA`. O rc foi 1, esperado sem os eventos do rótulo, que só o CI lê. Tudo o que ela acusou está nas duas regras declaradas: os dois trechos da R-TETO, os arquivos protegidos, o teste renomeado, os valores esperados trocados, os pulos de 41 para 43 e a guarda apagada sem mutante em `bin/forge-check` (linha 7475 da `main`). O título basta; falta o rótulo.

O passo leva minutos nesta máquina e o corte do job é 10 min. Se o job estourar, repetir sem motivo de infraestrutura não adianta, e mudar o corte é mudança de workflow, enviada pelo dono.

### Regras afrouxadas na versão
| PR | Onde | O que muda | Decisão do dono |
|---|---|---|---|
| #1710 | `bin/forge-check`, `bin/forge_erros.py` | lê pedido até 2 MB; volta sozinho depois de 10/01/2027 | 21/12 08:36 |
| #1715 | `docs/regras/R-TETO.md`, `tests/config.json` | tarefa pesada deixa de ser "uma de cada vez" no texto | 05/12, por delegação |
| #1726 | `hooks/vigia.py` | o aviso diminui dentro de repositório aninhado | 24/12 |
| #1729 (um ponto) | `bin/forge-check` | `commit` e `push` da área de controle sem os ganchos dela | rótulo no PR de origem; achado na leitura da leva, sem decisão própria citada |
| #1737 (um ponto) | `bin/forge_apoio_testes.py` | mudança não gravada em submódulo vira aviso nas ferramentas de teste | 25/12 18:23 |

Além delas, a guarda apagada pelo #1744 sem mutante (`R-QA`) foi aceita pelo dono em 25/12 18:23. A base das linhas é o corpo do PR 1775 e a catraca; não reli o diff de cada PR. Em `.github/`, nada afrouxa: o log vai para anotação com o código de saída preservado, e o `obsoletas.yml` trata o parecer de devops do ramo como os outros pareceres. Permissões e gatilhos não mudam.

O corpo do PR 1775 ainda diz que o ponto do #1737 espera a palavra do dono; a resposta veio às 18:23 e cabe nos corpos da `homolog` e da `main`.

### Ferramentas e limites
`shellcheck` limpo no `bin/forge-fechar`, o único script de shell mudado desde a leitura antecipada; `actionlint` e `zizmor` ausentes (A1). Suíte e mutação não rodaram aqui; a prova é o CI do head 05eccffaf. Não ensaiei a volta; o ensaio de QA com os dez PRs a fez em cópia descartável, pelas funções, sem o comando `forge voltar-versao` e sem a troca real do plugin.

## Custo e rollback
Nenhum recurso pago nem serviço novo (`R-CUSTO`); repositório público, runners padrão. Cada envio de parecer reinicia a rodada do CI. Volta: a descrita acima.
