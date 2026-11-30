---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-f5-tamanho-hook
commit: d253cb46327ee7d9ea2f9f5e1c1a6cce85a4faa5
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: v048 E14.679, PR #1035 (F5 tamanho pela ferramenta, parte do hook), volta 1

Escopo: só o delta da volta 1, `8d2544a2...d253cb46`, em seis commits do autor (E14.576). Mudaram `hooks/parecer.py` (+95 −20), `bin/forge_tamanho.py` (+12, `recusa_curta`), `bin/forge-testes` (mapa de testes), `tests/apoio_volta_unica.py` (teto do corpus), a prova em `tests/provas/v0479-corpus-custo.md`, 9 fixtures novas `tamanho-*`, as specs `v048-f5-tamanho-hook{,-2,-3,-4,-5}.json` e o fragmento. Revalidação (H3): li só `forge-check parecer delta docs/reviews/v048-f5-tamanho-hook.md`, com intervalo `6782dcb1..d253cb46` e 27 arquivos no domínio. Bloqueantes novos fora do delta viram cartão.

## Delta lido: os achados da 1ª rodada
- A1 (base e corpo repetidos) **resolvido**. `opcoes_do_create` (`hooks/parecer.py:330`) lê as opções como o pflag: fica com a última, pula o valor de outra opção, entende o grupo de curtas e para no `--`. `--base`, `--head` e `--body-file` repetidas recusam (`:1037`), e a conta usa a última. Uma sonda com `analisar` confirma: `--base homolog --base develop` dá base `develop` com repetidas `('--base',)`, e `--title -B --base develop` dá base `develop` sem repetida. Fixtures `tamanho-base-repetida-151`, `tamanho-body-file-repetido-151` e `tamanho-repetida-150`.
- A2 (recusa cortada em 200) **resolvido**. `recusa_curta` reserva o espaço do comando `forge-check pr <pedido> --previo` e da exceção "no --body-file" e só corta o trecho dos PRs. Sondas: 151 linhas dão 187 caracteres; 99999 linhas com nomes de 80 caracteres dão exatamente 200 com o `R-REVIEW: `, e os dois ficam inteiros. Teste `RecusaCurta`.
- A3 (custo do corpus) **resolvido no código, pendente com o dono**. Os quatro `rev-parse` viraram um só `for-each-ref`. O teto novo, de 4675 subprocessos e 6123587 passos, bate com o que o CI mediu no run 46325628148 (a8f64b7e): 4675, e 6124047 na profundidade 3 do tmp, que dá 6123587 na profundidade 2. O total sobre 5897219 fica em +0,901%, acima do 0,5% que o time decide. **Isso vai ao dono e não reprova aqui por si**: sem a autorização dele, o item não entra na develop. O número muda depois do merge da develop (A6).
- A4 (FIFO) **resolvido**. Agora há um escritor aberto e o motivo escrito no FIFO. O teste afirma o retorno vazio e que o MOTIVO segue no FIFO sem ter sido lido (`tests/test_hook_parecer_tamanho.py:91`), e roda sem skip.
- A5 (head local antes do remoto) **resolvido**. Entra primeiro `origin/<head>`, depois o local (`hooks/parecer.py:1011` e as linhas seguintes). Fixture `tamanho-remoto-a-frente-151`.
- Pedido da segurança: `gh pr new`, o alias, entra no `PREFILTRO`, no `CRITICO` e no `analisar`. `--body`, `--fill`, `--template`, `--editor` e `--web` tiram a exceção. Testes em `LeituraDoCreate`.

## Como foi verificado
- ci: d253cb46327ee7d9ea2f9f5e1c1a6cce85a4faa5 sem run. `gh pr checks 1035` respondeu "no checks reported" (rc=1), e `gh run list --commit d253cb46` voltou vazio. O PR está `mergeable: CONFLICTING` (`mergeStateStatus: DIRTY`) contra a develop, e o `pull_request` não dispara com conflito (A6). O último CI, em a8f64b7e (run 46325628148), falhou na suíte parte 4/5 em `test_forge_mutante...fora_as_pendentes` (G18 e E14306-M1, corrigidos por d253cb46) e no corpus (teto, corrigido por ce541063).
- Ordem do dono de 29/11 às 20:51: no computador rodei só a catraca, o teste de custo e os testes do arquivo mudado.
  - `python3 tests/catraca.py --base 7c7c6929`: rc=1, com as duas linhas R-CONFORMIDADE de `bin/forge_tamanho.py` e `hooks/parecer.py` (código de controle; esperam o rótulo do dono depois do último push). Nenhuma outra regra.
  - `python3 -m unittest test_hooks_volta_corpus.CorpusDaVoltaUnica.test_corpus_nos_dois_hooks` (em `tests/`): OK, 40 s.
  - `env -i ... python3 -m unittest test_hook_parecer_tamanho` (em `tests/`): 13 testes, OK.
- `bin/forge-mutante --processos 1` das cinco specs: 32 mutantes, os 32 morreram, rc=0. `--cobertura --base 6782dcb1`: todas as guardas do delta cobertas, rc=0. `--conferir --base 7c7c6929`: o trecho de cada spec está no lugar.
- Tamanho: o delta soma cerca de 110 linhas de código, e o item todo fica abaixo do teto do H1, com um comportamento só (a recusa na abertura).

## Achados
- A6 (bloqueante) tests/apoio_volta_unica.py:250 · PR em conflito com a develop (bin/forge-testes, tests/apoio_volta_unica.py, prova do corpus): sem CI no head d253cb46. A develop subiu o interpretador a 6099786 (E14.511). Mesclar origin/develop, medir o corpus de novo, atualizar a prova e o pedido ao dono.
- A7 (recomendado) hooks/parecer.py:1011 · Com HEAD solto e sem `--head`, `atual` vem vazio e a recusa diz "branch `` não existe localmente". Falha fechada, mas o texto não diz o que fazer: "HEAD solto, passe --head <branch>".

## Parecer
Reprovado só pelo A6. Os cinco achados da 1ª rodada foram resolvidos no código, com teste, fixture e mutante. O que impede a aprovação é o CI do head, que não existe enquanto o PR está em conflito, e sem CI verde o review não aprova.

- **A6.** Problema: a develop avançou (#1036, E14.511 e E14.513) nos três arquivos que este delta mexe, e o GitHub não roda o `pull_request` num PR em conflito. O merge também muda a base da medida do corpus, de 6094490 para 6099786 passos, então o +0,901% que vai ao dono deixa de valer: passa a ser cerca de +0,99% sobre 5897219, a confirmar na medida nova. Sugestão: `git merge origin/develop` na branch, resolver os três arquivos, medir o corpus de novo no mesmo ambiente da prova, regravar `MEDIDA_DO_CORPUS` e a seção F5 da prova, e mandar o número novo ao dono pelo Jarvis. Depois, um push só, com o CI verde. Como o conflito resolvido muda o patch, quem revalida é quem o `forge-check pr v048` apontar. Severidade: bloqueia (sem CI verde no head).
- **Custo do corpus:** +0,901% no total, acima dos 0,5% do time. Fica registrado aqui para o dono decidir às 8h; não reprova por si.
- A7 é recomendado e vira cartão depois do merge.

Commits: seis, em Conventional Commits em português, com a etapa, e cada um com uma mudança coerente. Itens do Entregar do brief do autor (E14.576): os achados da 1ª rodada, o CI vermelho (custo e mapa de testes) e os mutantes no nó de cada condição têm commit; nenhum item sem commit.
