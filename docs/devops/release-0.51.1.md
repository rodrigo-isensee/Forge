---
tipo: revisao-devops
contrato: 1
pedido: release-0.51.1
branch: melhoria/release-0.51.1
commit: be6c4a0480fb10ed7af41774134a60caabc7d30c
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-29
---
# Review de devops: release-0.51.1

Leva da 0.51.1 contra a `main` (`origin/main..be6c4a048`, PR 1933): 34 PRs depois da marca da 0.51.0 e a marca desta versão. Instância revisora, não a autora. Etapa E2.3.

afrouxamento real: não (nenhum workflow, ruleset, check exigido ou `tests/config.json` mudou contra a `main`; a catraca ganha recusas e itens protegidos; a exceção `R-QA` do #1904 é declarada à parte e espera o dono na promoção e na `main`)

- ci: be6c4a0480fb10ed7af41774134a60caabc7d30c verde

## Achados

- A1 (recomendado) hooks/salvar.py:35 · voltando à 0.51.0, o salvamento automático dela deixa de salvar as cópias que a 0.51.1 criou com os hooks ligados. A cópia fica no disco. Dizer em "Como voltar": tirar `core.hooksPath` da cópia.
- A2 (recomendado) docs/kanban/fechamento-0511.md:243 · os corpos da promoção e da `main` ainda dizem que a catraca rodou com 32 dos 34 PRs na develop antiga. O texto não é marcador e o `grep` do passo 11 não o pega. Trocar pela medida do corpo da marca.
- A3 (recomendado) docs/kanban/fechamento-0511.md:295 · o passo D6 atualiza a cópia em uso para a `develop`, não para a tag v0.51.1, e a volta dessa cópia para a 0.51.0 não está dita. Dizer as duas coisas.
- A4 (recomendado) scripts/preparar-estacao.sh:1 · `actionlint` e `zizmor` não estão na estação. Nenhum workflow mudou contra a `main`; instalar.

## Detalhes

Aprovado: não achei defeito que quebre quem atualiza ou perca dado na publicação, na promoção ou na volta.

CI do head (`gh pr checks 1933`, run 52481836758): concluídos e verdes, fora o status pendente de parecer. Os jobs que não se aplicam a PR aparecem como pulados. Suíte e mutação não rodaram aqui.

### Os 34 PRs juntos
- Contados 34 PRs entre a `main` e o head, mais o commit da marca.
- Merge simulado com `origin/main` e com `origin/homolog`: limpo, com a árvore igual à do head. A `main` e a `homolog` têm a mesma árvore.
- Contra a `main` não mudam `.github/`, `Dockerfile*`, `compose*`, IaC nem `templates/projeto/.github`. Em `templates/projeto/` mudam só dois modelos de parecer.
- As várias mudanças em `bin/forge-copia`, `hooks/` e `bin/forge_pareceres.py` têm como prova da combinação a suíte do CI neste head.
- Proteção lida (rulesets de `homolog` e `main`): exigem `bateria`, `bateria (python 3.14)` e `catraca`. Nada a alterar pelo dono na proteção.
- Partes da suíte no run deste head: de 4 min 14 s a 7 min 37 s. Na 0.51.0 (parecer anterior): de 4 min 1 s a 9 min 6 s. Sem alta.

### Regras afrouxadas na versão
| Regra | PR | Afrouxamento |
|---|---|---|
| nenhuma | - | nenhum dos 34 PRs afrouxa, pelo que li do conjunto e pelos pareceres de cada um |

À parte, sem contar como afrouxamento:

| Item | PRs | Situação |
|---|---|---|
| Exceção `R-QA` (duas condições apagadas em `hooks/conformidade.py`, sem mutante) | #1904 | o corpo a declara certo: autorizada só no título daquele PR; na promoção e na `main` espera o dono. Não a trato como aceita nem como falta, e ela não trava a marca |
| Arquivos protegidos mudados | #1897, #1902, #1904, #1910, #1915, #1922, #1935 | pedem o rótulo do dono na `homolog` e na `main` |

A catraca desta árvore, contra `origin/main`, rodada aqui: uma `R-QA` (#1904) e sete `R-CONFORMIDADE` (`bin/forge-check`, `bin/forge-mutante`, `bin/forge_pareceres.py`, `hooks/_autoria.py`, `hooks/_comum.py`, `hooks/conformidade.py`, `tests/catraca.py`), mais cinco testes com valor trocado. Bate com o corpo do PR 1933. A catraca da base, a que o CI usa, não rodou aqui.

### A versão publica sozinha neste head
Não neste head: o PR é para a `develop`, e o `release.yml` só roda no push da `main`. Depois do merge do dono na `main`, publica sozinha: os dois `plugin.json` em 0.51.1, seção `## [0.51.1]` presente (cerca de 11 mil bytes), sem fragmento pendente, tag `v0.51.1` ausente no remoto e `release.yml` sem mudança. `scripts/conferir-release.py --base origin/main`: passa. As notas começam por `### Adicionado`, então a release sai sem a marca "sem guarda".

O `release.yml` dispensa a suíte só com o job de prova do push da `develop` verde na mesma árvore. Sem essa prova, roda as dez partes (limite de 15 min cada) e publica depois delas. Custo zero nos dois casos.

### Promoção
Os passos do roteiro estão certos: `promocao/0.51.1` no commit do merge do PR 1933 na `develop`, PR para a `homolog`, depois `homolog` para a `main`, com rótulo e merges do dono. A promoção depende da resposta do dono sobre a exceção do #1904 nos dois títulos, e o roteiro diz isso (seções 1.1 e 4). Os corpos ainda têm marcadores a preencher e o trecho do A2.

`scripts/promover-homolog.py --conferir-ref` no head, só leitura: passam os pareceres já trazidos (102), a versão, o `CHANGELOG` e a retro dos erros. Para no que ainda falta: os pareceres desta leva e a linha de entrega conferida do pedido.

### Volta para a 0.51.0
- Uma máquina: `forge voltar-versao`, na pasta de um projeto e fora do Claude Code. O corpo do PR da `main` diz isso certo. A tag `v0.51.0` existe no remoto.
- Todos: reverter na `main` pelo fluxo e publicar a versão seguinte. O `release.yml` pula tag que já existe, então a versão nova é obrigatória.
- Sem migração nova e sem mudança nos arquivos de `.forge/` dos modelos: não vi dado gravado pela 0.51.1 que a 0.51.0 precise desfazer.
- A1, ensaiado em repositórios locais descartáveis, sem envio: a conferência de configuração do salvamento da 0.51.0 aceita a cópia sem `core.hooksPath`, recusa com `core.hooksPath=.githooks` e volta a aceitar depois do `--unset`. A da 0.51.1 aceita os três.

### Limites
Não ensaiados de ponta a ponta: `forge atualizar`, `forge voltar-versao`, a promoção e a publicação. Nenhuma promoção, tag ou release foi feita.
