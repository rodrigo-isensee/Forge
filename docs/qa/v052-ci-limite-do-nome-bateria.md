---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-ci-limite-do-nome-bateria
commit: e26361380c1e0d440bc59c2fea640fe48629bdfd
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2027-01-01
---
# QA: v052, comentário sobre o limite do nome `bateria` (PR 2079, E900.1646)

- ci: e26361380c1e0d440bc59c2fea640fe48629bdfd verde

Lido com `gh pr checks 2079` no head: concluídos e verdes, fora os que esperam o parecer ou o rótulo.

## Escopo
Diff contra a base `7835ebbd6a145c1593ebcd3af8b795a42c6c515e`: 2 linhas de comentário em `.github/workflows/ci.yml` e o fragmento `changelog.d/v052-ci-limite-do-nome-bateria.md`. Conferência do tamanho do diff.

Afrouxamento real: não. Nenhuma linha executada muda.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Nenhuma linha executada muda | CT-01 | workflow igual à base | passou |
| O comentário diz até onde vai a proteção do nome | CT-02 | head sem o commit que a criou | passou |
| O fragmento diz o mesmo | CT-03 | n/a | passou |
| O diff não desalinha os mutantes declarados do `ci.yml` | CT-04 | trecho `de` duplicado ou ausente | passou |

## Cenários e resultado real
- CT-01: o YAML carregado da base e o do head são iguais; as linhas que não são comentário também.
- CT-02: `55d2b07f9` é ancestral do head e o diff dele acrescenta o prefixo ` (fora de PR)` ao nome do agregador; no pai dele o `ci.yml` já declara `workflow_dispatch` e o nome do agregador não distingue o evento.
- CT-03: o fragmento traz o mesmo limite, o mesmo commit e o mesmo item de origem, e diz que o comportamento do CI não muda.
- CT-04: 189 mutantes declarados sobre o `ci.yml`, nenhum com contagem de ocorrências diferente entre base e head.
- `forge-check docs --base develop`: `docs: ok`.

Sem teste novo nem linha de guarda mudada: vermelho antes do verde e mutação não se aplicam.
