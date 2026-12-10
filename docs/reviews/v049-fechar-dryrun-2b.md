---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-dryrun-2b
commit: cfb47498602ea9ae7d2d843909f1e47a316dce10
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (E1.443, PR 1217, fechar --dry-run no 2b; revalidação por delta)

- ci: cfb47498602ea9ae7d2d843909f1e47a316dce10 verde
- `gh pr checks 1217` no head cfb47498: todos `pass` ou `skipping`, fora `bateria (espera parecer)` (pendente, espera o parecer); `catraca` e `catraca (conferência)` em `pass`.
- Testes afetados, rodados aqui: `LC_ALL=C.UTF-8 python3 -m unittest tests.test_fechar_rotulo_perdido` · 13 testes, OK. Nenhum mutante rodado nesta máquina (brief; os da spec rodam no CI).

## Achados
- A2 (recomendado) bin/forge-fechar:1411 · Mantido da rodada 1: o ensaio_2b não repete a recusa do real com mais de um PR aberto, fork ou outra base (:1390, sonda S3). Já é a D3 do PR2 do desenho v049-fechar-dryrun-diverge; não devolve.

## Parecer
Aprovado. Delta lido: `forge-check parecer delta docs/reviews/v049-fechar-dryrun-2b.md` (intervalo 8752c68d..cfb47498). No domínio, só `tests/mutantes/v049-fechar-dryrun-2b.json` e `tests/test_fechar_rotulo_perdido.py`. Do autor, 3a1483b7..cfb47498, vieram os commits 8ba18b70 e cfb47498. O `bin/forge-fechar` não muda no delta (`git diff --quiet 3a1483b7..cfb47498 -- bin/`).

- **A1 resolvido.** Cada guarda do ensaio_2b tem um mutante: D2B-M5 em :1413 (`!=` para `=`), D2B-M6 em :1416 (lista de PRs, `return 1` para `return 0`) e D2B-M7 em :1417 (contagem da base). O :1419 segue com o D2B-M2. Cada `de` aparece uma vez só no `bin/forge-fechar`. Testes novos do ramo de falha: `test_dry_run_lista_de_prs_que_falha_para` (S1) e `test_dry_run_contagem_da_base_que_falha_para` (S2). Ambos pedem rc 1, a frase do ensaio, nenhum `[2b]` e nada criado nem mesclado. Lido contra o código: com o M6 ou o M7, o ensaio segue com a lista vazia, `rotulo_no_pr_aberto` devolve 1 sem ler nada, o `[2b]` sai e o rc é 0. Os dois testes matam o mutante pelo rc e pelo `[2b]`, não só pela frase. O D2B-M5 cai no teste da base andada com o rótulo.
- **A3 resolvido.** O D2B-M4 saiu da spec. O I013-M1 (`tests/mutantes/v049-fechar-i013.json`) segue com o mesmo `de`, `para` e teste.
- **S3 e A2.** A sonda S3 ficou só como comentário no teste, com o destino escrito, sem teste vermelho nem pulado. Isso bate com o desenho: a D3 do `docs/arquitetura/v049-fechar-dryrun-diverge.md` (o 2b com mais de um PR aberto, de fork ou de outra base) está no PR2, com o teste `test_dry_run_dois_prs_abertos_para`. O cartão FECHAR-DRYRUN-D2B-M4-DUPLICA já anota isso nas ideias.
- Teto H1: o delta só mexe em teste e spec, então o código não muda.

## Rodada 1 (histórico, 8752c68d, reprovado)

- ci (rodada 1): 8752c68d01167781988bf0934e00ca672c9c0428 verde, com `bateria (espera parecer)` pendente; 11 testes afetados, OK.

### Achados da rodada 1
- A1 (bloqueante) bin/forge-fechar:1416 · Guardas novas do ensaio_2b (:1413, :1416, :1417) sem mutante na spec; :1416 e :1417 sem teste do ramo de falha. Sem :1416, o gh pr list que falha deixa a lista vazia e o ensaio sai 0, o defeito que o PR corrige (AR-1, AR-2).
- A2 (recomendado) bin/forge-fechar:1411 · O ensaio_2b não repete a recusa do real com mais de um PR aberto, fork ou outra base (:1390): com 2 PRs abertos e a base andada, o --dry-run sai 0 e o real para no 2b (sonda S3). Mesma classe do FECHAR-DRYRUN-DIVERGE-DO-REAL; vira cartão.
- A3 (recomendado) tests/mutantes/v049-fechar-dryrun-2b.json:5 · D2B-M4 repete o I013-M1 (mesmo de, para e teste) realinhado em v049-fechar-i013.json:2; um dos dois basta.

### Sondas da rodada 1
- S1 · dry-run melhoria/x, base andada, falha_lista=9 no gh falso · espera: rc 1 e não conferi o 2b (PRs) · obtido: rc 1, parou no passo 2b do --dry-run: não conferi o 2b (não consegui ler os PRs de melhoria/x)
- S2 · dry-run melhoria/x, base andada, revlist_falha no git falso · espera: rc 1 e não conferi o 2b (contagem) · obtido: rc 1, parou no passo 2b do --dry-run: não conferi o 2b (não consegui contar os commits da base)
- S3 · aberto 7 develop mais lista_extra 8 OPEN main, base andada, sem rótulo · espera: dry-run igual ao real (rc 1) · obtido: dry-run rc 0; real rc 1, parou no passo 2b: mais de um PR aberto

### Parecer da rodada 1
Reprovado por A1. O resto está correto e no escopo de E1.420.

- **O 2b real não mudou de comportamento.** O `rotulo_no_pr_aberto && die ...` virou `parada="$(motivo_parada_2b "$msg")" || exit 1` mais `[ -z "$parada" ] || die`. Sem PR aberto, ou sem o rótulo, o predicado não imprime nada e o 2b traz a base como antes. Com o rótulo, a frase é a mesma (o `$base` e o `$ref` são os mesmos globais) e sai com 1. Se a leitura falha, o `die` do `rotulo_no_pr_aberto` roda na subshell: a mensagem vai ao stderr, a subshell sai com 1 e o `|| exit 1` sai com 1, como antes. A subshell não herda o trap EXIT; ele roda uma vez só, no `exit` do pai. O `case melhoria/*` do predicado repete o do `conferir_base` no caminho real, sem efeito. Ele vale no ensaio. A suíte do CI e o `RotuloNo2b` estão verdes.
- **Ensaio.** Ele lê com o mesmo `ler` do real e para com a frase do real e o código 1. A leitura que falha sai com 1. O comentário de :69 e o `docs/fechamento-integrador.md` (preâmbulo e passo 2b) descrevem a exceção do `gh`. O fragmento do changelog está presente. O código fica em cerca de 28 linhas, dentro do teto H1.
- **As três guardas sem mutante cabem neste PR (A1).** São três linhas do próprio diff. O conserto são três mutantes na spec, cada um com um teste: o de :1413 (`!=` para `=`) já cai em `test_dry_run_com_rotulo_e_base_andada_para_como_o_real`. Faltam dois testes de comportamento, que o falso já permite (`falha_lista` e `revlist_falha`, sondas S1 e S2). Isso não conta no teto. O ramo de :1416 é o mais importante: sem ele, uma falha do `gh` repõe em silêncio a divergência que o PR fecha. O ramo de :1417 quase não acontece em uso real, porque o merge do 1c já leu a base. Mesmo assim, ganha mutante pela regra de um mutante por linha de guarda.
- A2 e A3 não bloqueiam e viram cartão depois do merge.
