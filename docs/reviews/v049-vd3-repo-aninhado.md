---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-vd3-repo-aninhado
commit: 3fb28763dabccb51c3c647aef88213263292a150
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-22
---
# Review: v049 (PR 1668, VD-3 no repositório git dentro do projeto)

Etapa E1.3421, sobre a entrega E1.3420. Base `develop` em 67aa9d5ca281aef2c8e942b13a1850bb63012382; head revisado 3fb28763dabccb51c3c647aef88213263292a150 (1 commit).

## Achados
- A1 (recomendado) bin/forge-check:13621 · Repositório dentro do clone ou da worktree em `.forge/wt` segue sem bloqueio com atraso provado: o marcador mais próximo é o da cópia, sem cache. Já era assim na 0.50.4 e o PR declara. Cartão: ler também as `copias_de_estado` da pasta marcada.
- A2 (recomendado) docs/hooks.md:21 · O texto cita só o "cache do doutor", sem dizer onde ele é procurado: nas cópias de estado e, agora, na primeira pasta com o marcador, e que o mais grave decide. A falta já estava no review do PR 1641.

## Sondas

## Parecer
Aprovado. **Afrouxamento real: não.** O conserto devolve o bloqueio que o PR 1641 tirou e não tira nenhum.

**Por que não afrouxa (leitura).** O head lê os caches que a develop lê e acrescenta o da primeira pasta com o marcador, que é o único que a 0.50.4 lia. O resultado é o `max` por `GRAVIDADE_DO_CACHE`, e acrescentar um cache só mantém ou sobe a gravidade. O `e_o_forge` não mudou no diff.

**Medição própria.** Roteiro meu, sem usar a grade do autor: `forge-check pr` pela linha de comando de cada versão (árvores extraídas da tag v0.50.4, da base e do head), em projetos descartáveis com atraso provado. São 30 arranjos, com a verificação ligada e desligada. Nenhum que bloqueia na 0.50.4 ou na develop deixa de bloquear no head. Com a verificação ligada:

| Arranjo | 0.50.4 | develop | head |
|---|---|---|---|
| raiz; subpasta | bloqueia | bloqueia | bloqueia |
| worktree ligada em `.forge/wt`, em outra pasta do projeto e fora dele | segue | bloqueia | bloqueia |
| clone em `.forge/wt` | segue | bloqueia | bloqueia |
| clone em `.forge/wt` sem o marcador | bloqueia | bloqueia | bloqueia |
| projeto com o marcador tirado | segue | bloqueia | bloqueia |
| repositório de dentro sem marcador; a subpasta dele; a worktree dele no projeto | bloqueia | segue | bloqueia |
| repositório de dentro com cache próprio `{}` ou em dia | bloqueia | segue | bloqueia |
| repositório de dentro com o manifesto do Forge; com o marcador em link quebrado | bloqueia | segue | bloqueia |
| repositório dentro do repositório de dentro; submódulo | bloqueia | segue | bloqueia |
| marcador numa pasta acima, sem git | bloqueia | segue | bloqueia |
| repositório de dentro com marcador próprio (sem cache ou com cache em dia) | segue | segue | segue |
| clone com marcador em outra pasta do projeto | segue | segue | segue |
| repositório dentro do clone ou da worktree em `.forge/wt` | segue | segue | segue |
| worktree do repositório de dentro, fora do projeto | segue | segue | segue |
| repositório de dentro, com o marcador do projeto tirado | segue | segue | segue |
| legítimos: projeto em dia, sem cache, o repositório de dentro de cada um, repositório solto | segue | segue | segue |

Os que seguem nas três versões com atraso provado são limites antigos, não regressão. A grade do corpo do PR confere com a minha nos arranjos comuns; o clone com marcador fora de `.forge/wt`, a worktree do repositório de dentro fora do projeto e o repositório de dentro com o marcador do projeto tirado não estão nela.

**Mensagem da verificação desligada (`FORGE_VERIFICAR_VERSAO=0`): não mudou.** A constante é a mesma nas três versões. Nos 30 arranjos, todo aviso do head traz o texto `verificação desligada`, como na develop; só os que voltaram a bloquear trocam o aviso pelo bloqueio, igual à 0.50.4. Sem marcador e sem cache, segue calado.

**Mínimo:** sim. São 6 linhas a mais e 5 a menos em `bin/forge-check`, numa função e num comportamento. A lista `marcada` substitui o `any` que já percorria as mesmas pastas.

**Docstring:** diz a verdade. "Nunca só pelo `.forge/versao`", "a primeira pasta com o marcador, de `raiz` para cima" e "vale o mais grave" conferem com o código e com a grade.

**Testes e mutantes.** `python3 -m unittest tests.test_vd3_sem_marca`: 48 testes, OK no head. Com o `bin/forge-check` da base, falham 6 dos 7 testes novos, como o PR diz; o sétimo confere que não há bloqueio a mais. `forge-mutante --conferir` acha no lugar o trecho de cada spec do diff, e `--cobertura` dá as duas condições mudadas como cobertas. A mutação não foi rodada por mim: valem os três jobs do CI, verdes no head.

**Demais itens do checklist.** Commit e fragmento em `changelog.d/` conformes, `CHANGELOG.md` e versão intocados, critério de reversão no PR, `R-NEUTRO` e `R-CUSTO` respeitados. A avaliação de segurança é do `security-engineer`.

- ci: 3fb28763dabccb51c3c647aef88213263292a150 verde
Lido em `gh pr checks 1668` (run 51194115279, success): pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.
