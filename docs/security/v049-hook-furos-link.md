---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-hook-furos-link
commit: 1b75dc9b18426a23c20758ebbfd310b3b4b93606
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049-hook-furos-link (PR 1278, E1.876)

Head revisado: 1b75dc9b (trecho do dono 46db08e0, aplicação confirmada pelo dono em 07/12; correção E1.849 em 373cbab7 e 1b75dc9b). Base 6783ca1b. Veredito: **aprovado** no head.

## Gatilhos
Gatilhos: hook de conformidade (analisador de comando), proteção do `.git` (HEAD, refs, `packed-refs`)

## Achados

## Sondas

## Detalhe dos achados
Sem achado no delta. O que foi conferido:

- **Trecho do dono** (`hooks/conformidade.py:569-571`, `:2412`, `:2415-2421`, `:2438`, `:2446`): no link físico (`ln`, `link`, `cp -l`, e `cp -sl` contado como físico) pela origem do `rev-parse`, o nome resolvido que cai em HEAD, `*_HEAD`, `AUTO_MERGE`, `refs/`, `packed-refs` e os mesmos em `worktrees/<n>/`, no `.git` da raiz ou no diretório comum, não se libera; com curinga, cada nome que o glob expande é conferido. Opção longa (`--symbolic`, `--link`) e `-t`/`-S` continuam sem liberação (falha fechada, `:2409`).
- **Sondas no head** (repositório temporário com worktree, harness do próprio `tests/test_hook_conformidade_furos.py`; papel `forge:tech-lead`): recusam (rc=2) o link físico a HEAD e às refs em todas as formas tentadas: `ln`, `ln --`, `cp -ls`, `objects/../HEAD`, `git -C <raiz> rev-parse --absolute-git-dir`, `--show-toplevel` com `.git`, `cd "$(git rev-parse --git-dir)" && ln HEAD ../h`, na worktree (`--git-dir`, `--absolute-git-dir`, `--git-common-dir` com refs) e com o cwd fora de qualquer cópia (`HEAD` e `HEA?`). O link simbólico (`ln -s`, `ln -sP`) segue livre (#512), e a escrita seguinte pelo link simbólico a HEAD, a `refs/` ou ao próprio gitdir é recusada: `echo > h`, `printf > r/heads/develop`, `echo > g/refs/heads/develop`, `cp /dev/null h`, `tee h` e a ferramenta Write nos três nomes (rc=2). Objeto do git por link físico também recusa (regra de objeto). Não sobra, no escopo do corte (HEAD e refs), caminho que grave o ponteiro do git sem passar pela conformidade. Ler objeto do git segue livre por desenho (a regra protege escrita; leitura para fora do `.git` é livre desde o #512).
- **Fixtures `-libera` passadas a `ln -s`** (`tests/hooks/conformidade/gitcomum-v3-curinga-head-libera.json`, `gitcomum-v3-fora-do-git-libera.json`, `gitcomum-v3-link-origem-gitdir-libera.json`): não escondem furo. O que elas provavam (origem do `rev-parse` só na regra genérica segue livre) continua valendo para o link simbólico, e o físico equivalente agora recusa (sondado). A de fora do `.git` não é defeito do trecho: com o cwd fora de cópia, o hook trata o `rev-parse` como o `.git` da raiz (falha fechada, a mesma de `-C` de outro repositório); o custo é um falso positivo num comando que, de verdade, não acha repositório. Fica sem fixture que fixe a recusa física fora do `.git`; o ramo é o mesmo de `ref_do_git` com `topo` vazio, morto pelo mutante que anula a comparação de `hooks/conformidade.py:2419`.
- **Mutantes**: os três de `tests/mutantes/v046-conformidade-caminho-git-4.json` e `-5.json` e o de `tests/mutantes/v048-git-objetos-vazios-2.json` foram realinhados ao texto novo sem perder a guarda (o de `hooks/conformidade.py:2446` agora troca só a metade genérica; o de objetos mantém a troca `not in` por `!=`). Os sete de `tests/mutantes/v049-hook-furos-link.json` cobrem cada condição nova (`:2412`, `:2418`, `:2419`, `:2438`, `:2446` e a chamada de `:2413`). A isenta do mesmo arquivo se sustenta: o trecho isento é a condição antiga editada (ganhou `fisico`), não apagada; a linha nova de `:2413` é morta pelo mutante que tira o `fisico` e pelos dois de v046 que a anulam.
- **Custo** (`tests/provas/v0479-corpus-custo.md`, LINK-FISICO-A-REF; `tests/apoio_volta_unica.py`): +1626 passos (+0,023%; +0,306% no acumulado), subprocessos iguais, dentro da alçada de +0,5%.

Testes rodados aqui, um por vez: `tests.test_hook_conformidade_furos` (5 OK) e `tests.test_hook_git_comum.HookGitComum.test_fixtures_gitcomum` (OK). Suíte inteira e mutação: CI do head (run 47883938018) todo verde, só o check que espera o parecer pendente.

### Fora do delta (viram cartão, não bloqueiam este PR)
- **Cartão 1 (média)**: o link físico pelo `rev-parse` a `worktrees/<n>/commondir` e `worktrees/<n>/gitdir` segue livre (`REF_DO_GIT`, `hooks/conformidade.py:569`, não os cita); sondado: `ln "$(git rev-parse --git-common-dir)"/worktrees/w/commondir c` rc=0 e depois `printf /nao/existe > c` rc=0 regravou o `commondir` da worktree. Caminho: o agente desvia o diretório comum da worktree para uma pasta sua (config, hooks e refs dele). Já existia na base (toda origem do `rev-parse` era livre). Correção mínima: incluir `commondir` e `gitdir` (e `worktrees/<n>/` inteiro) na lista do link físico. Esforço P. Dono: autor do hook (próximo corte de HOOK-FUROS-DE-LINK-E-GIT-CONFIG).
- **Cartão 2 (baixa)**: com curinga, a conferência só olha o que o glob expande no `.git` da raiz e no comum da pasta; `ln "$(git -C <outro> rev-parse --absolute-git-dir)"/worktrees/x/HEA? h` rc=0 quando só o outro repositório tem a worktree `x` (o mesmo vale para `packed-ref?` se a raiz não tiver `packed-refs`). Sem o curinga, recusa. Correção mínima: no link físico, recusar o curinga cujo padrão casa um nome de `REF_DO_GIT` (fnmatch do padrão contra HEAD, `packed-refs`, `worktrees/*/HEAD`), sem depender do disco. Esforço P. Dono: autor do hook.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática, sondas locais em repositórios temporários e os testes do diff; nenhuma varredura externa.
