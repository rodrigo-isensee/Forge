---
tipo: revisao-devops
contrato: 1
pedido: release-0.51.3
branch: melhoria/release-0.51.3
commit: 68f00fdcf5cc26dc48aef797b5ad97fe06c5e39c
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-30
---
# Review de devops: release-0.51.3

afrouxamento real: não (nenhum workflow, gancho do git, `hooks/hooks.json`, modelo de projeto, regra com ID ou `tests/config.json` mudou contra a `main`; a catraca acusa só mudança em arquivo de controle e um valor esperado trocado, que pedem o rótulo do dono sem tirar exigência)

- ci: 68f00fdcf5cc26dc48aef797b5ad97fe06c5e39c verde

## Achados

- A1 (recomendado) docs/kanban/fechamento-0513.md:219 · o passo 32 reconhece a rodada cancelada pela cobertura, mas não dá o comando: o push na main tem duas rodadas (Release, que tem de ser success, e CI). Acrescentar `gh run list --branch main --commit <sha> --event push` e a conferência por job.
- A2 (recomendado) .github/workflows/ci.yml:217 · a cobertura informativa estourou os 45 min nas 6 últimas rodadas do CI na main e não entrega o número. Anterior a esta leva: cartão para dar prazo, dividir ou tirar.
- A3 (recomendado) docs/kanban/fechamento-0513.md:37 · a volta escrita cobre os projetos atualizados; não diz como voltar a main para quem instala depois do merge. Dizer que é nova versão patch pelo fluxo, revertendo a leva, sem reescrever a main.

## Detalhes

Aprovado. Julguei o conjunto `origin/main..68f00fdcf5cc26dc48aef797b5ad97fe06c5e39c` (PR 2001, main em `34e4738024341f094a1da0c98208dae54402b073`). Nada achado que quebre quem atualiza ou perca dado.

### A versão publica sozinha neste head
Sim, depois do merge do dono na main, por leitura e simulação:
- `release.yml` é o mesmo da main; o manifesto e o manifesto de desenvolvimento dizem 0.51.3; a tag `v0.51.3` não existe no remoto.
- `## [0.51.3]` está no `CHANGELOG.md`, `changelog.d/` sem fragmento; as notas extraídas pelo mesmo `awk` têm 10588 caracteres.
- A primeira linha das notas não é `Guarda: não`, então não sai marca `sem-guarda`, o esperado para uma leva que toca controles.
- `git merge-tree` do head com a homolog e com a main dá a árvore do próprio head (`12106264de73ebde30858015dd346cf4a3f0af12`); a prova da árvore vale enquanto a rodada do push na develop terminar verde. Sem a prova, a suíte roda inteira e a release sai do mesmo jeito.

### O que os PRs da leva mudam em CI, publicação e instalação
- CI: nenhum workflow. `tests/catraca.py` só ganha mensagens (arquivo fora do UTF-8 e regra não declarada no título), com o mesmo código de saída.
- Publicação: `scripts/promover-homolog.py` fica mais estrito (cabeçalho do parecer, nomes de arquivo, cópia parcial, endereço do `origin`). `release.yml` não o usa.
- Contribuição: `scripts/verificar-contribuicao.sh` recusa mais formas de arquivo de ambiente.
- Instalação e atualização: `bin/forge-atualizar` e `bin/forge_sempre_atual.py` passam a buscar com a rede do usuário; a importação nova (`forge_pareceres`) existe em `bin/` e carrega. Quem guarda credencial só na config do projeto recebe a mensagem com o que mover; o roteiro e o `CHANGELOG.md` dizem. `hooks/hooks.json` e `templates/` sem mudança.
- Stacks: só a forma do comando da prova da entrega nos dois `pronto.md`.

### Regras afrouxadas da versão
Nenhuma. O que a catraca contra a main acusa (rodada aqui, rc 1, 8 violações, todas `R-CONFORMIDADE`):

| Violação | PRs | Afrouxa? |
|---|---|---|
| `bin/forge-check` | 1975, 1978 | não |
| `bin/forge-mutante` | 1989 | não |
| `bin/forge_pareceres.py` | 1986 | não |
| `hooks/_comum.py` | 1985 | não |
| `hooks/conformidade.py` | 1979 | não |
| `hooks/parecer.py` | 1986 | não |
| `tests/catraca.py` | 1983 | não |
| valor esperado trocado em `tests/test_isencoes.py` | 1978 | não (a asserção nova exige a classe e que a frase antiga não volte) |

A atribuição de PR a cada arquivo é a da seção 1.3 do roteiro; a lista de violações é a da minha rodada.

### Roteiro e volta
- Passos da promoção: conferidos por leitura o `--conferir-ref`, o `--ref` e o `--dry-run` do `forge-fechar`, o par `promocao/<versão>` para a homolog, a prova da árvore e os gatilhos dos workflows. Sem correção de passo obrigatória.
- Rodada da main cancelada só pela cobertura: o passo 32 reconhece (A1 pede o comando). Na 0.51.2 a anotação do job foi o estouro dos 45 min; a rodada Release do mesmo commit saiu `success`.
- Volta para a 0.51.2 nos projetos: `forge voltar-versao` não muda na leva, a tag `v0.51.2` existe e o roteiro diz a condição (o passo 6 antes de abrir o Jarvis). O Jarvis do Forge sem volta pronta está dito.

### Ferramentas e limites
`gh`, `git merge-tree`, `tests/catraca.py --modo regras`. Sem suíte nem mutação locais (valem as do CI). `actionlint` e `zizmor` não se aplicam: nenhum workflow mudou. Não ensaiados: a promoção, a junção, a release e o `forge atualizar` de 0.51.2 para 0.51.3 de ponta a ponta.

## Custo e rollback
Nenhum recurso novo nem serviço pago (`R-CUSTO`). No head, as dez partes da suíte levaram de 5m37s a 8m36s (limite de 20 min no PR e de 15 min na release e no push da develop). A cobertura na main gasta 45 min por versão sem resultado (A2). Volta: nos projetos, `forge voltar-versao`; na main, nova versão pelo fluxo (A3).
