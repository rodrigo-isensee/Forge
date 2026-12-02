---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-ambiente-caminhos-do-isolamento
commit: 8d7a5d71554dc773643704aadc320666fa1eee08
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-02
---
# Review: v048, defeito AMBIENTE-CAMINHOS-DO-ISOLAMENTO (E14.1383, do E14.1373)

Base `351dd093` (develop), head `8d7a5d71`, 2 commits: `51c43025` fix e `8d7a5d71` test. Classe C (`forge-check pr`: sensível da catraca, `scripts/jarvis`).

## Achados
- A1 (bloqueante) scripts/jarvis:60 · H1: `forge-check pr v048 --previo` sai 1 com 195 linhas de código, teto 150; o corte é viável (PR 1: preparar-estacao.sh 149, verde sozinho com `--prova-isolamento` e seus testes; PR 2: jarvis e jarvis-forge 46, que só dependem do PR 1). Corte em duas branches.
- A2 (recomendado) scripts/preparar-estacao.sh:31 · `/*)` aceita caminho absoluto em qualquer modo, não só com `--prova-isolamento`; `preparar-estacao.sh /x` roda o preparo completo calado. Recuse caminho sem `--prova-isolamento`.
- A3 (recomendado) scripts/preparar-estacao.sh:471 · arquivo ou pasta pelo nome (`"." in base`, sufixo `credentials`): `~/.npmrc` ou `~/.netrc` na lista nasceriam pasta. Hoje as duas listas só têm `.ssh`, `.config/gh`, `.claude/gh` e `.git-credentials`; vale um tipo explícito na lista ou o caminho ausente fora da criação.
- A4 (recomendado) scripts/preparar-estacao.sh:498 · as guardas de tipo trocado (498) e de dono (500, 519) não têm teste do ramo de falha nem mutante; a `--cobertura` não alcança shell (`não coberto`), então nada as confere.
- A5 (recomendado) scripts/jarvis-forge:291 · `provar_isolamento` repetida igual em `jarvis:60` e `jarvis-forge:291` (e homônima da de `preparar-estacao.sh:537`); um nome distinto e um só trecho evitam deriva entre as duas aberturas.

## Sondas

## Parecer
Reprovado só por A1 (H1, decisão do dono): o mérito está certo. O pedido (linha do E14.1373) é atendido: a lista vem só dos settings (`caminhos_isolamento`, fonte única), só sob o home; pasta nasce 0700 e arquivo 0600 mesmo com umask 0; atalho sem destino ganha o destino; atalho cujo destino sai do home e da área persistente vira `conflito` sem criar nada; nada sai da lista de leitura negada, então nada se afrouxa. A prova roda um comando no bwrap com os caminhos escondidos e só dá verde com a marca exata de volta e o escondido vazio por dentro (dois testes contra verde falso). A abertura do `jarvis` (só com sandbox ligado e na primeira passada) e do `jarvis-forge` para com rc 1 e o comando de conserto, sem chamar o `claude`.

Limite aceito: o bwrap dos testes é falso (o real não aninha no sandbox); a prova real fica para o CI e o dono, como o autor declarou.

Ferramentas (citadas, não refeitas pela leitura):
- testes do item: `python3 -m unittest tests.test_isolamento_caminhos tests.test_preparar_estacao`: 27 testes, OK.
- mutantes: `bin/forge-mutante --processos 1` em cada spec: 6/6 e 6/6 `morreu` (as duas specs juntas recusam por id repetido M1..M6; rodadas em separado).
- `bin/forge-mutante --cobertura --base 351dd093`: `não coberto` nos três arquivos (shell, fora do alcance da ferramenta), daí A4.
- `shellcheck` nos três scripts: sem aviso.
- `forge-check pr v048 --previo --base develop`: rc 1, a linha `tamanho: 195 linhas` (A1).
- ci: sem PR para a branch; a suíte inteira fica para o CI do PR, e este parecer não afirma CI verde.

Commits: Conventional Commits em português, um fix e um test coerentes; fragmento em `changelog.d/` presente. Nomes e funções legíveis; a duplicação está em A5.

Volta: A1 é corte, não mudança de lógica; o PR 1 pode seguir com este mesmo mérito, e o PR 2 traz `scripts/jarvis`, `scripts/jarvis-forge`, `tests/test_isolamento_caminhos.py` e os mutantes M5 e M6 da spec `-2`.
