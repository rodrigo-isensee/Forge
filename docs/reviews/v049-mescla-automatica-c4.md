---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mescla-automatica-c4
commit: 4d45642f179ea23bb6696a80527ecec5828bf9ca
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-19
---
# Review: v049, 4º corte da mescla automática (RB6, E1.2939)

Primeira rodada, PR 1599, head `4d45642f`. Diff do item contra a base real `dd93e13f1` (a merge-base com a `develop`; o Base-sha do brief é mais antigo): `bin/forge-fechar` (+32/-11), o fragmento do changelog, a spec de mutantes e o teste. Dentro do teto H1, um comportamento só.

## Leitura
- **Faz o que o cartão pede** (`docs/kanban/mescla-automatica-2935.md`, texto da etapa): a regra do `avancar_so_de_parecer` virou a função `so_commits_de_parecer`, chamada pelos dois caminhos, sem cópia; o `--disparo` confere, para review, QA e segurança, que o `commit:` tem 40 hex, aparece uma vez só, é ancestral do head e que depois dele só entraram commits de parecer do pedido (um pai, A ou M, 100644, nome exato). A mensagem do caminho `--esperar-pareceres` ficou igual (o `nome_de` padrão é `conferido`).
- **Falha fechada:** leitura que falha, `commit:` ausente, malformado, repetido, inexistente ou que não é ancestral param sem merge, cada um com teste de comportamento. Sem `--disparo` nada muda (o teste do caminho manual mescla).
- **O teste removido é aperto, não perda.** O teste antigo dava por válido, no `--disparo`, o parecer de outro nome. O cartão manda o contrário ("parecer de outro nome" para, AT8 e CA10). O caminho manual continua aceitando qualquer nome, como o `forge-check pr`. O teste novo para o outro nome cobre o mesmo cenário com o resultado invertido. **Afrouxamento real: não.** O corte só estreita, nenhum arquivo protegido muda e a catraca passou.
- `shellcheck -S info bin/forge-fechar`: limpo. Os pareceres do Forge já gravam `commit:` com 40 hex (3430 de 3507 em `docs/{reviews,qa,security}`), então a exigência não barra o fluxo normal.
- Teste do item no head: `python3 -I tests/test_fechar_automatico.py` com 77 testes OK. A mutação das specs do diff passou no CI.

## CI
O CI do head `4d45642f` (run 50497070960) está **vermelho** em duas partes da suíte, e as duas falhas vêm deste diff:
- parte 9: `test_forge_mutante.ConferirTodas.test_toda_spec_do_forge_confere_com_a_fonte_fora_as_pendentes`. Quatro mutantes de specs antigas têm o `de` fora da fonte. Na spec da espera dos pareceres, o mutante da guarda "head novo que não descende do conferido" ainda procura `não descende do conferido`, mas a linha agora diz `$nome_de`. Os três mutantes "o parecer de review, de QA e de segurança é conferido" da spec c3-2 procuram `for pasta in reviews qa security; do`, e essa linha agora aparece duas vezes (`bin/forge-fechar:2749` e `:2750`). Reproduzi localmente.
- parte 7: `test_reval_delta.Guarda.test_caminho_de_texto_so_e_citado_como_a_lista_conhece`. O teste novo cita `README.md` (um caminho de TEXTO), e a lista de citações conhecidas não o tem.

## Achados
- A1 (bloqueante) tests/mutantes/v049-merge-esperar-pareceres.json:16 · CI vermelho (suíte, parte 9): o `de` deste mutante e o dos três mutantes de pasta em tests/mutantes/v049-mescla-automatica-c3-2.json:47 não casam mais com bin/forge-fechar:2467 e :2749. Alinhe o `de` no mesmo commit (o dos três mutantes de pasta com `parecer_aprovado_puro`, para ficar único).
- A2 (bloqueante) tests/test_fechar_automatico.py:473 · CI vermelho (suíte, parte 7): `README.md` na lista do subTest é citação nova de caminho de TEXTO, e test_reval_delta a reprova. Troque por outro caminho fora de parecer (ex.: `docs/x.md`) em vez de aumentar a lista de citações conhecidas.
- A3 (recomendado) tests/test_fechar_automatico.py:465 · O teste dos aceites para no RB4 antes de chegar ao RB6 (o próprio PR diz isso), e o comentário diz que "o RB6 o pega". Ajuste o comentário para dizer que quem prova a guarda do RB6 são os outros arquivos.
