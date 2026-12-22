---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-vd3-repo-aninhado
commit: 3fb28763dabccb51c3c647aef88213263292a150
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-22
---
# Review: v049 (PR 1668, VD-3 no repositório git dentro do projeto)

Etapa E1.3421, sobre a entrega E1.3420. Base `develop` em 67aa9d5ca281aef2c8e942b13a1850bb63012382; head revisado 3fb28763dabccb51c3c647aef88213263292a150 (1 commit).

## Achados
- A1 (recomendado) bin/forge-check:13621 · Repositório dentro do clone ou da worktree em `.forge/wt` segue sem bloqueio com atraso provado: o marcador mais próximo é o da cópia, sem cache. Já era assim na 0.50.4 e o PR declara. Cartão: ler também as `copias_de_estado` da pasta marcada.
- A2 (recomendado) docs/hooks.md:21 · O texto cita só o "cache do doutor", sem dizer onde ele é procurado: nas cópias de estado e, agora, na primeira pasta com o marcador, e que o mais grave decide. A falta já estava no review do PR 1641.
- A3 (bloqueante) bin/forge-check:13621 · A lista testa todas as pastas acima antes do `[:1]`. Com a regra de `is_file` do Python 3.12, um `.forge` ilegível acima do projeto levanta erro e o bloqueio provado vira aviso; a 0.50.4 e a develop bloqueiam. Parar no 1.º marcador, com `next()`.

## Sondas
- S1 · avaliar_versao(cmd=pr) na raiz do projeto atrasado; `.forge` da pasta acima é link para nome de 300 letras; `is_file` na regra do 3.12 · espera: bloqueio (0.50.4 e develop) · obtido: aviso
- S2 · o mesmo arranjo, no repositório git sem marcador dentro do projeto · espera: bloqueio (0.50.4) · obtido: aviso

## Parecer
Reprovado, por A3. **Afrouxamento real: sim, neste head, por esse caminho.** Com A3 corrigido, a resposta passa a ser não.

**Correção deste parecer.** Publiquei antes um aprovado com "afrouxamento real: não", e estava errado. O argumento era que acrescentar um cache só mantém ou sobe a gravidade; ele vale para o valor lido, não para o erro levantado na procura. A minha grade rodou no Python 3.14, em que `is_file` engole o erro, e não tinha pasta ilegível. O ponto foi achado pelo `security-engineer` (E1.3422); li os pareceres dele e do QA depois de publicar o meu e reproduzi com sonda própria.

**A3.** A compreensão percorre `(raiz, *raiz.parents)` inteira. O erro sobe até `avaliar_versao`, que o transforma em `versão não conferida`. A 0.50.4 parava no primeiro marcador, e a develop só o procurava sem cache nenhum. Acontece também sem ataque, com um `.forge` de outro usuário numa pasta acima.
- Correção: `marcada = next(([pasta] for pasta in (raiz, *raiz.parents) if (pasta / ".forge" / "versao").is_file()), [])`. Numa cópia em memória do head, S1 e S2 voltam a bloquear.
- Teste pedido: S1 e S2 com um `is_file` que levanta erro acima do marcador, para morder em qualquer versão do Python, e um mutante que volte à lista com `[:1]`. As specs que citam a linha mudam junto.
- Limite da prova: não há Python 3.12 na estação; troquei `Path.is_file` pela regra dele (só quatro erros viram falso). Sem a troca, no 3.14, o head bloqueia.

**Medição dos arranjos de pastas.** Roteiro meu, sem usar a grade do autor: `forge-check pr` pela linha de comando de cada versão (árvores extraídas da tag v0.50.4, da base e do head), no Python 3.14, em projetos descartáveis com atraso provado. São 30 arranjos, com a verificação ligada e desligada. Sem pasta ilegível, nenhum que bloqueia na 0.50.4 ou na develop deixa de bloquear no head. Com a verificação ligada:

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

Os que seguem nas três versões com atraso provado são limites antigos, não regressão.

**Mensagem da verificação desligada (`FORGE_VERIFICAR_VERSAO=0`): não mudou.** Nos 30 arranjos, todo aviso do head traz o texto `verificação desligada`, como na develop; só os que voltaram a bloquear trocam o aviso pelo bloqueio, igual à 0.50.4. Sem marcador e sem cache, segue calado.

**Mínimo:** sim no tamanho (6 linhas a mais e 5 a menos em `bin/forge-check`, uma função, um comportamento); a troca de A3 cabe na mesma linha.

**Docstring:** confere com o código quanto a onde se lê e a que o mais grave decide; não precisa mudar com A3.

**Testes e mutantes.** `python3 -m unittest tests.test_vd3_sem_marca`: 48 testes, OK no head. Com o `bin/forge-check` da base, falham 6 dos 7 testes novos; o sétimo confere que não há bloqueio a mais. Nenhum cobre o erro de leitura acima do projeto. `forge-mutante --conferir` acha no lugar o trecho de cada spec do diff. A mutação não foi rodada por mim: li os três jobs do CI, verdes no head.

- ci: 3fb28763dabccb51c3c647aef88213263292a150 verde
Lido em `gh pr checks 1668` (run 51194115279, success) antes dos pareceres: pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.
