---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mescla-automatica-c3
commit: c433908118aadbc2831bdd0807019ac715c5c303
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-18
---
# Review de segurança: v049-mescla-automatica-c3 (E1.2736, PR 1586, rodada 1)

Escopo: `549cf8cf..c4339081`, um commit; no domínio, `bin/forge-fechar` (`campo_fm` e `parecer_aprovado_puro`, chamada no 3c) e `tests/test_fechar_automatico.py`. Conferido contra o RB5 e CA8/CA9 da lista de ataques da E1.2575 (`docs/security/ataques-mescla-automatica-develop.md`, commit 2c62d5ad).

Afrouxamento real: não. O delta só acrescenta paradas ao `--disparo` no 3c; nada sai, e sem a opção nada muda (`test_sem_o_disparo_o_parecer_riscos_aceitos_segue_o_caminho_manual`).

Gatilhos: controle da fábrica (portão de merge em `bin/forge-fechar`), mescla automática na develop.

## Achados
- A1 (bloqueante) bin/forge-fechar:2640 · RB5 lê pelo nome do arquivo e, sem o da branch, cai em docs/<pasta>/<pedido>.md sem conferir `branch:`: hoje docs/{reviews,qa,security}/v049.md são aprovados de outras branches; o parecer real da branch noutro nome (o que o forge-check pr usa) não é lido. Exigir `branch:` único igual a $ref (S1).
- A2 (bloqueante) bin/forge-fechar:2633 · campo_fm só casa `chave: ` com espaço; o forge-check lê `chave: ?valor` com espaço opcional. `aceite_usuario:sim` e `bugs_medios:1` valem para o forge-check e saem como ausentes no RB5, que mescla (S2). Ler como o forge-check (espaço opcional, valor aparado).

## Sondas
- S1 · teste no harness de tests/test_fechar_automatico.py: sem docs/<pasta>/x.md; docs/<pasta>/p1.md aprovado com branch melhoria/outro-corte e commit 000..0; docs/qa/x-volta.md da branch com aceite_usuario sim e bugs_medios 1; rodar --disparo · espera: rc=1 passo 3c, sem merge · obtido: rc=0, 1 merge
- S2 · mesmo harness, QA docs/qa/x.md com as linhas `aceite_usuario:sim` e `bugs_medios:1` (sem espaço) e parecer aprovado; rodar --disparo · espera: rc=1 aceite do dono, sem merge · obtido: rc=0, 1 merge; ler_frontmatter do forge-check lê aceite_usuario=sim, bugs_medios=1

## Detalhe dos achados
**A1.** Evidência: `bin/forge-fechar:2638-2642` (o laço `for cand in "$nome" "$pedido"` com `git show "$remoto_sha:docs/$pasta/$cand.md"`) e nenhuma conferência de `branch:` nem de `pedido:` em `:2643-2655`. O `forge-check pr` (`bin/forge-check:2386-2397`) escolhe o vigente entre **todos** os arquivos da pasta com `pedido:` e `branch:` iguais, por (data, nome), sem exigir o nome da branch. No head revisado, `docs/reviews/v049.md`, `docs/qa/v049.md` e `docs/security/v049.md` existem, todos `aprovado`, das branches `melhoria/v049-varredura-teste-declarado` e `melhoria/v049-teste-janela-sem-relogio`. Caminho: um portão (por engano ou um agente sob injeção) grava o parecer desta branch fora do nome da convenção, por exemplo o QA com `bugs_medios: 1` e `aceite_usuario: sim`, ou a segurança `riscos-aceitos` com o aceite do dono; o passo 1 aceita (é o parecer da branch) e o RB5 lê o `v049.md` antigo de outro corte e segue: mescla automática do que o dono mandou ao merge manual (RB5, CA8, CA9). Severidade: média (fura o portão do dono na develop; homolog e main seguem com o dono). Correção mínima: em `parecer_aprovado_puro`, depois de ler o frontmatter, `[ "$(campo_fm "$fm" branch)" = "$ref" ] || die "parou no passo 3c: ... não é da branch $ref (RB5) ..."` e o mesmo para `pedido:` igual a `$pedido`; com isso o recuo ao nome do pedido só vale quando o arquivo é desta branch, e o de outro corte para (falha fechada). Testes: o atual `test_parecer_com_o_nome_do_pedido_vale_quando_o_da_branch_nao_existe` passa a gravar `branch: melhoria/x`, e um novo com o `p1.md` de `branch: melhoria/outro` para; um mutante pela guarda. Esforço P. Dono: `devops-engineer`.

**A2.** Evidência: `bin/forge-fechar:2633`, `index($0, k": ") == 1`; o leitor do contrato, `bin/forge-check:276`, é `^([a-z_][a-z0-9_]*): ?(.*)$` com o valor aparado (`:280`). Para `parecer` a diferença fecha (sem espaço vira `#0` e para), mas em `aceite_usuario`, `bugs_medios` e `bugs_baixos` o ausente (`#0`) é o caso que passa (`:2650`, `:2653`). Caminho: o QA grava `bugs_medios:1` e `aceite_usuario:sim`; o `forge-check pr` lê o aceite e o bug, o RB5 lê ausência e mescla (CA9). Severidade: média. Correção mínima: `campo_fm` com o mesmo casamento do `ler_frontmatter` (chave exata seguida de `:` e espaço opcional, valor sem espaços nas pontas), contando a chave nesse formato para a repetição; teste com as três chaves sem espaço, cada uma parando, e mutante pela guarda. Esforço P. Dono: `devops-engineer`.

Conferido sem achado: o nome da branch passa pela regex antes de virar caminho (`:2639`, sem `/` nem `..`), e o caminho é lido do objeto do `remoto_sha` já conferido no passo 2, não da árvore; o frontmatter é o do topo (linha 1 `---` e fechamento exatos, mais estrito que o contrato, falha fechada); o veredito só no corpo não conta; chave repetida para; os três pareceres são exigidos mesmo quando a classe dispensa um (falha fechada, só custo de disponibilidade); a leitura acontece depois do `snap_pareceres` e a releitura do status no passo 6 segue (RB3).

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI do head `c4339081`: todos os checks verdes (suíte 10/10, mutação das duas specs do diff, instalação, catraca), 5 pulados de push, só `bateria (espera parecer)` pendente, à espera do parecer. Rodado localmente: `tests/test_fechar_automatico.py` (50 verdes, mais as duas sondas, que passam por mesclar). shellcheck sem aviso novo. Varredura de segredos e de workflow ausentes do PATH (lacuna; o delta não toca workflow nem segredo).
