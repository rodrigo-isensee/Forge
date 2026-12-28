---
tipo: revisao-devops
contrato: 1
pedido: release-0.51.0
branch: melhoria/release-0.51.0
commit: 1dff868d24aa99bd8509ee61fae140e1175b72ad
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-28
---
# Review de devops: release-0.51.0

Leva da 0.51.0 contra a `main` (`origin/main..1dff868d2`, PR 1905): os 20 PRs depois da marca da 0.50.9 e a marca desta versão. Instância revisora, não a autora. Etapa E2.3.

afrouxamento real: sim (só o #1844, num teste; a palavra do dono sobre ele ainda é esperada)

- ci: 1dff868d24aa99bd8509ee61fae140e1175b72ad verde

## Achados

- A1 (recomendado) bin/forge-voltar-versao:212 · o corpo do PR da main manda rodar `forge voltar-versao` num terminal, sem dizer que é na pasta de um projeto e que exige o ponto de retorno criado por `forge atualizar`. Dizer as duas coisas em "Como voltar".
- A2 (recomendado) bin/forge-copia:1816 · pela leitura do código, fora do root a limpeza automática não solta nenhuma cópia enquanto houver processo de outro usuário visível; o texto diz "comum". O disco cresce e nada se perde. Rever na versão seguinte.
- A3 (recomendado) .github/workflows/catraca.yml:1 · `actionlint` e `zizmor` não estão na estação. Os dois passaram no CI deste head, então nada ficou sem leitura; instalar por `scripts/preparar-estacao.sh`.

## Detalhes

Aprovado: não achei defeito que quebre quem atualiza ou perca dado na publicação, na promoção ou na volta. O A2 muda o comportamento da limpeza para quem não é root, mas está declarado no corpo e no `CHANGELOG`, e o `forge-copia limpar` segue removendo à mão.

CI do head (`gh pr checks 1905`): concluídos e verdes, fora o status pendente de parecer. Os jobs que não se aplicam a PR aparecem como pulados. Suíte e mutação não rodaram aqui.

### Os 20 PRs juntos
- Contados 20 merges entre a `main` e o head, mais o commit da marca, que só muda `CHANGELOG.md`, os dois `plugin.json` e apaga os fragmentos.
- Merge simulado com `origin/main`: limpo, com a árvore igual à do head. A `main` e a `homolog` (`47767ef93`) têm a mesma árvore, então nada foi feito direto nelas.
- O que o CI executa e mudou: só `.github/workflows/catraca.yml` (#1845), igual ao que o parecer do PR aprovou. Permissões, gatilhos e concorrência não mudam. Sem `Dockerfile*`, `compose*`, IaC nem arquivo de `templates/projeto/`.
- `bin/forge-copia` junta #1836, #1893 e #1895, e `bin/forge-check` junta #1841, #1892 e #1901. A prova da combinação é a suíte do CI neste head.
- Proteção lida (rulesets de `homolog` e `main`): os exigidos são `bateria`, `bateria (python 3.14)` e `catraca`, todos de rodada de PR, que é o que o passo P6 passou a exigir (#1889). Nada a alterar pelo dono na proteção.
- Partes da suíte no run 52363000286: de 4 min 1 s a 9 min 6 s. Na 0.50.9 (run 52113848133): de 4 min 31 s a 9 min 10 s. Sem alta.

### Regras afrouxadas na versão
| Regra | PR | Afrouxamento |
|---|---|---|
| Orçamento de CPU dos hooks, num teste | #1844 | deixa de reprovar a decisão com custo fixo ou linear entre 3 e 8 s de CPU, e um custo quadrático pequeno em textos de mil palavras; de 8 s em diante e no quadrático grande, segue reprovando |

Conferi o diff do #1844: muda só o teste, e os valores são os do corpo (teto de 8 s, crescimento menor que 3 vezes). O corpo declara certo que ele entrou sem rótulo e que a palavra do dono é esperada; não o trato como aceito nem como falta. Os demais PRs: valem os pareceres de cada um, sem releitura aqui.

### A versão publica sozinha neste head
Sim, no push da `main`. Os dois `plugin.json` em 0.51.0, seção `## [0.51.0]` presente (cerca de 7 mil caracteres), sem fragmento pendente, tag `v0.51.0` ausente no remoto e `release.yml` sem mudança. `scripts/conferir-release.py --base origin/main`: passa. As notas começam por `### Alterado`, então a release sai sem a marca "sem guarda".

O `release.yml` dispensa a suíte só com o job de prova do push da `develop` verde na mesma árvore. Sem essa prova, roda as dez partes (limite de 15 min cada) e publica depois delas. Custo zero nos dois casos.

### Promoção
`promocao/0.51.0` no commit do merge do #1905 na `develop`, depois `homolog` -> `main`. O par é aceito pelo passo "Nada pula degrau", e o roteiro da área de controle descreve certo o que o #1889 mudou: só conta o check da rodada do próprio PR, e a base e o head são relidos antes do merge. Os corpos preparados pedem o rótulo do dono nos dois PRs, com `R-CONFORMIDADE` no título. Eles ainda têm marcadores a preencher, inclusive o da ordem do dono sobre o #1844.

`scripts/promover-homolog.py --conferir-ref` no head: passam os pareceres já trazidos (61), a versão, o `CHANGELOG` e a retro dos erros. Para só no que ainda falta: os quatro pareceres desta leva e a linha de entrega conferida do pedido.

### Volta para a 0.50.9
- Uma máquina: `forge voltar-versao`, na pasta de um projeto e fora do Claude Code. Volta à versão de antes da última atualização, que é a 0.50.9 para quem veio dela. A tag `v0.50.9` existe no remoto. O plugin volta para todos os projetos da máquina (A1).
- Todos: reverter na `main` pelo fluxo e publicar a 0.51.1. O `release.yml` pula tag que já existe, então a versão nova é obrigatória.
- Sem migração e sem mudança em `templates/projeto/`: não vi dado gravado pela 0.51.0 que a 0.50.9 precise desfazer.
- `FORGE_LIMPEZA=0` desliga a limpeza automática dos lançadores, como o corpo diz.

### Ferramentas e limites
Não ensaiados de ponta a ponta: `forge atualizar`, `forge voltar-versao`, a promoção e a publicação. O A2 vem da leitura do código, sem execução como usuário sem root. A catraca de regras contra a `main` não rodou aqui; a lista dos corpos não foi conferida por mim.
