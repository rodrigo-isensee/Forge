---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-vd3-repo-aninhado
commit: ea38145f60e41e61e61de871b1b49d87c5880f8e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-22
---
# Review: v049 (PR 1668, VD-3 no repositório git dentro do projeto)

Revalidação E1.3425, sobre a volta 1 da entrega E1.3420. Base `develop` em 67aa9d5ca281aef2c8e942b13a1850bb63012382; head revisado ea38145f60e41e61e61de871b1b49d87c5880f8e. Delta lido: `9863f11c..ea38145f` (1 commit, 6 arquivos). A 1.ª rodada (E1.3421, head 3fb28763dabccb51c3c647aef88213263292a150, reprovado) está no fim, com o que ela mediu.

## Achados
- A1 (recomendado) bin/forge-check:13622 · Repositório dentro do clone ou da worktree em `.forge/wt` segue sem bloqueio com atraso provado: o marcador mais próximo é o da cópia, sem cache. Já era assim na 0.50.4 e o PR declara. Cartão: ler também as `copias_de_estado` da pasta marcada.
- A2 (recomendado) docs/hooks.md:21 · O texto cita só o "cache do doutor", sem dizer onde ele é procurado: nas cópias de estado e, agora, na primeira pasta com o marcador, e que o mais grave decide. A falta já estava no review do PR 1641.

## Sondas
- S1 · avaliar_versao(cmd=pr) na raiz do projeto atrasado; `.forge` da pasta acima é link para nome de 300 letras; `is_file` na regra do 3.12 · espera: bloqueio (0.50.4 e develop) · obtido: bloqueio
- S2 · o mesmo arranjo, no repositório git sem marcador dentro do projeto · espera: bloqueio (0.50.4) · obtido: bloqueio

## Parecer
Aprovado. O A3, único bloqueante, está fechado. **Afrouxamento real: não.** A1 e A2 seguem recomendados e viram cartão.

**A3 fechou.** `bin/forge-check:13622` usa `next()` e para no primeiro marcador. S1 e S2 davam aviso no head anterior e bloqueiam neste. Antes desta função, `avaliar_versao` já chama `e_o_forge`, que percorre as mesmas pastas na mesma ordem e também para no primeiro marcador; por isso o `next()` não traz erro de leitura novo.

**As duas trocas de `is_file` por `arquivo_existe` são parte do conserto.** As duas só agem quando a leitura levanta erro; com `is_file` nativo no 3.14 e no 3.15, nenhum veredito mudou entre o head anterior e este.
- `ler_o_cache` (linha 13633): necessária. Este PR passou a ler mais de um cache, e o erro num deles descartava a prova do outro. Com o cache da worktree ilegível, a develop bloqueia e o head anterior avisava, uma segunda perda que a 1.ª rodada não viu. Agora bloqueia. Só com o cache ilegível, segue aviso.
- `copias_de_estado` (linha 2925): só acrescenta bloqueio. Com o marcador do projeto ilegível, o clone em `.forge/wt` com cache próprio atrasado bloqueava na 0.50.4 e só avisava na develop. Agora bloqueia.
- Outro efeito da segunda: `autorias`, que também usa `copias_de_estado`. Com o marcador do projeto ilegível e na regra do 3.12, a develop parava com erro; o head lê o registro do projeto se há o cache do doutor e, sem ele, o do clone. É o que a develop já faz com o marcador apagado, ou no 3.14 e no 3.15: não abre caminho novo.

**Medição.** Sonda minha, sem a grade do autor: `avaliar_versao` com `cmd=pr` da 0.50.4, da develop (67aa9d5c), do head anterior e deste. São 7 pastas de onde se roda, 7 estados de leitura (nenhum ilegível, ou um entre `.forge` acima, marcador e cache), projeto atrasado ou em dia, verificação ligada ou desligada, `is_file` nativo e na regra do 3.12: 392 casos, repetidos no Python 3.14 e no 3.15.
- Nenhum caso perde o bloqueio que a 0.50.4 ou a develop dão.
- Em 14 casos o head bloqueia e nenhuma das duas bloqueava. Todos são clone em `.forge/wt` de projeto com atraso provado e um arquivo ilegível; sem o arquivo ilegível, o mesmo clone já bloqueia na develop. Não é bloqueio à toa.

Com `is_file` na regra do 3.12 e a verificação ligada:

| Arranjo, projeto atrasado | 0.50.4 | develop | head anterior | este head |
|---|---|---|---|---|
| `.forge` ilegível acima; raiz do projeto (S1) | bloqueia | bloqueia | avisa | bloqueia |
| `.forge` ilegível acima; repositório de dentro (S2) | bloqueia | segue | avisa | bloqueia |
| `.forge` ilegível acima; worktree ou clone em `.forge/wt` | segue | bloqueia | avisa | bloqueia |
| cache ilegível na worktree | avisa | bloqueia | avisa | bloqueia |
| cache ilegível no repositório de dentro | bloqueia | avisa | avisa | bloqueia |
| marcador do projeto ilegível; clone com cache próprio atrasado | bloqueia | avisa | avisa | bloqueia |

**Testes e mutantes.** `python3 -m unittest tests.test_vd3_sem_marca`: 53 testes, OK no 3.14 e no 3.15. Com o `bin/forge-check` do head anterior, os 5 testes novos falham. Há mutante declarado para a volta à lista com `[:1]` e para cada uma das duas trocas; `forge-mutante --conferir` acha cada trecho no lugar e `--cobertura` não aponta linha descoberta. A mutação não rodou na estação: o `forge-mutante` recusou duas vezes, com a máquina acima do teto de carga. A prova é o CI, com os quatro jobs de mutação verdes no head.

**Tamanho e textos.** O delta tem 6 linhas a mais e 5 a menos em `bin/forge-check`, um comportamento. As docstrings e o fragmento do changelog dizem o que o código faz.

**Limite da prova.** Não há Python 3.12 na estação: nas sondas, troquei `Path.is_file` pela regra dele (só quatro erros viram falso). A suíte do CI roda no 3.12 de verdade.

- ci: ea38145f60e41e61e61de871b1b49d87c5880f8e verde
Lido em `gh pr checks 1668` (run 51207488256, success): suíte 3.12 partes 1 a 10, teto de pulados, instalação, verificações longas e mutação em pass; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.

## 1.ª rodada (E1.3421, head 3fb28763, reprovado)
Registro do que o revisor anterior mediu; "head", aqui, é o 3fb28763. S1 e S2 deram aviso nele.

**A3, bloqueante, fechado em ea38145f** (`bin/forge-check:13621`). A lista testava todas as pastas acima antes do `[:1]`. Com a regra de `is_file` do Python 3.12, um `.forge` ilegível acima do projeto levantava erro e o bloqueio provado virava aviso; a 0.50.4 e a develop bloqueiam. O erro subia até `avaliar_versao`, que o transforma em `versão não conferida`. A 0.50.4 parava no primeiro marcador, e a develop só o procurava sem cache nenhum. Acontece também sem ataque, com um `.forge` de outro usuário numa pasta acima.
- Correção pedida: `next()` sobre o gerador, com S1 e S2 em teste que morda em qualquer versão do Python e um mutante que volte à lista com `[:1]`. Os três foram entregues.

**Correção feita naquela rodada.** O revisor publicou antes um aprovado com "afrouxamento real: não", e estava errado. O argumento era que acrescentar um cache só mantém ou sobe a gravidade; ele vale para o valor lido, não para o erro levantado na procura. A grade rodou no Python 3.14, em que `is_file` engole o erro, e não tinha pasta ilegível. O ponto foi achado pelo `security-engineer` (E1.3422) e reproduzido com sonda própria.

**Medição dos arranjos de pastas.** Roteiro do revisor, sem usar a grade do autor: `forge-check pr` pela linha de comando de cada versão (árvores extraídas da tag v0.50.4, da base e do head), no Python 3.14, em projetos descartáveis com atraso provado. São 30 arranjos, com a verificação ligada e desligada. Sem pasta ilegível, nenhum que bloqueia na 0.50.4 ou na develop deixa de bloquear no head. Com a verificação ligada:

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

**Tamanho:** 6 linhas a mais e 5 a menos em `bin/forge-check`, uma função, um comportamento.

**Testes e mutantes.** 48 testes, OK no head. Com o `bin/forge-check` da base, falham 6 dos 7 testes novos; o sétimo confere que não há bloqueio a mais. `forge-mutante --conferir` acha no lugar o trecho de cada spec do diff, e os três jobs de mutação do CI ficaram verdes. O CI daquele head foi lido verde no run 51194115279.
