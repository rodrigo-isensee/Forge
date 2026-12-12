---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-publicar-ancestral
commit: 026342417049bd15c5a46dce6607b37cc50c5a2f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-12
---
# Review de segurança: v049-publicar-ancestral (PR 1412, E1.1601)

- ci: 026342417049bd15c5a46dce6607b37cc50c5a2f verde

Escopo: `gh pr diff 1412` no head 02634241 (Base-sha 711643cd): `bin/forge_pareceres.py` (`pr_aberto` e `publicar` com `aceito`), `bin/forge-check` (`fora_de_parecer`, `so_pareceres_depois`, `aceito_no_publicar`, `cmd_parecer_publicar`), `bin/forge-testes` (só a entrada do mapa), ADR 0019 (seção 3 e CA3), `tests/test_publicar_ancestral.py` (11 testes, rodados aqui: OK) e a spec de mutantes `tests/mutantes/v049-publicar-ancestral.json`. CI do head: todos os checks verdes fora os que esperam o parecer e o rótulo (run 48879509514 e 48879509493, `headSha` 02634241 conferido).

Gatilhos: controle da fábrica (publicação do parecer como status, ADR 0019 seção 3 e CA3, afrouxada), comando externo com argumento vindo de texto do parecer (`git fetch`).

## Achados
- A1 (recomendado) bin/forge-check:3984 · o `branch:` do parecer (texto livre, sem forma conferida) vai cru ao argv do `git fetch -q origin <branch>`; nome começando com `-` vira opção (sonda: `--upload-pack=...` executou com origin local). Validar a forma `melhoria/...` e passar `--end-of-options` antes da branch.

## Sondas

## Detalhe dos achados
**A1.** Evidência: `bin/forge-check:3984` (`pareceres.git_lido(raiz, "fetch", "-q", "origin", branch)`), `branch` vem de `campos["branch"]` em `bin/forge-check:4734`, e `recusa_do_publicar` (`bin/forge-check:4693`) e `validar_documento` não conferem a forma do campo. Sonda em repositório descartável, chamando o `aceito_no_publicar` real: com `origin` num caminho local e a branch `--upload-pack=touch <tmp>/PWN2;git-upload-pack`, o comando injetado rodou (`PWN2` criado) e o publicar recusou depois (falha fechada no veredito, mas o efeito já aconteceu). Com `--end-of-options` antes do valor, o mesmo `git fetch` responde `fatal: invalid refspec` e nada roda (git 2.53). Caminho de ataque: quem escreve o `branch:` do parecer local (o próprio portão, a partir do brief) e consegue um PR aberto no GitHub cuja `headRefName` é igual a esse texto e um `origin` de transporte local; com o `origin` https da cópia (o `forge-copia` a cria assim e o `.git/config` é protegido pelo sandbox), o transporte ignora `--upload-pack` e o ganho some, por isso não é bloqueante. É superfície nova deste PR (a única busca anterior, em `lista_fechada`, usa a constante `develop`). Severidade: baixa. Correção mínima: em `aceito_no_publicar`, recusar (`Recusa`) a `branch` fora de `BRANCH_DO_ITEM` (`bin/forge-check:9630`) e chamar `git_lido(raiz, "fetch", "-q", "origin", "--end-of-options", branch)`; opcional, no mesmo lugar, recusar o `head` fora de 40 hex antes do `tem_commit`. Teste: branch com `-` inicial recusa sem chamar o `fetch` (o log do `git` falso de `tests/test_publicar_ancestral.py` fica vazio). Esforço: P. Dono: tech-lead (autor do PR 1412).

**Ataques ao intervalo `X..head` pedidos pelo brief** (sondas em repositório descartável, `fora_de_parecer` e `aceito_no_publicar` reais do head 02634241):
- commit que mistura parecer e código: recusa (motivo com o sha). Não explorável.
- renomeia código para dentro de `docs/security/` e parecer para fora: recusa nos dois (o `--no-renames` lista o caminho de origem). Não explorável.
- apaga um parecer da raiz: aceito. Não explorável: o status fica no `commit:` X e a leitura da catraca (CA1) confere o texto pelo sha256 do comentário, não pela árvore.
- muda o modo: no parecer, aceito; no código, recusa. Código que vira link simbólico: recusa. Link simbólico novo na raiz da pasta de parecer e gitlink na raiz: aceitos; não explorável no código revisado (nada sob `bin/`, `hooks/` ou `tests/` muda; a leitura dos pareceres é por blob, sem seguir o link).
- merge no intervalo: recusa (um pai só). Commit vazio: recusa. Código entre dois commits de parecer: recusa no commit do meio.
- subpasta da pasta de parecer e `docs/security/aceites/`: recusa nos dois.
- autoria forjada (`--author` de outro): aceito; não explorável, a autoria do commit não prova nada (CA1) e o status exige a conta dona e o registro de autoria do papel.
- head com `-` inicial ou vazio: o `merge-base --is-ancestor` não o lê como ancestral e o `aceito` recusa; nada criado (`--output=` sondado). Head abreviado: aceito pelo predicado, mas o `headRefOid` vem do GitHub sempre em 40 hex; o `commit:` X passa antes pelo `[0-9a-f]{40}` de `publicar`.
- head que o `fetch` não alcança: `Recusa` com o motivo, nada gravado (falha fechada).
- `aceito=None` omitido: só `publicar` passa o `aceito` (`bin/forge_pareceres.py:390`); `ler` (`:223`) e `vigentes` (`:285`) e o `pr` do `forge-check` (`bin/forge-check:2377`) seguem com o head igual; a guarda de `bin/forge_pareceres.py:150` tem mutante na spec do PR.

Observação fora do delta (o predicado de E1.568 não mudou de regra neste PR, só passou a devolver o motivo): `.gitattributes`, link simbólico e gitlink na raiz de uma pasta de parecer passam como "só de parecer". Sem caminho de ataque hoje; vai ao Jarvis como ideia, não a este PR.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, sondas locais em repositório temporário, a suíte nova do PR rodada localmente; `gitleaks` e as varreduras de workflow não se aplicam (o PR não toca segredo nem workflow).
