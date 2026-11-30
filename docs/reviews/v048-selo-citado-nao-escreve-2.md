---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-selo-citado-nao-escreve-2
commit: 4fc58df3480d93601872273cb0d4f054665ca006
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: v048, BRIEF-SONDA-ESCRITA-FALSA, selo isenta só a cópia fiel (PR #1054), 1ª rodada

E14.742 (tech-lead): [branch melhoria/v048-selo-citado-nao-escreve-2] review da 1ª rodada do PR 1054 (E14.726, selo isenta só a cópia fiel), head 4fc58df3 (E14.742).

1ª rodada: lido o diff inteiro `cb885d9a..4fc58df3` (um commit; `bin/forge-check`, o teste, o JSON de mutantes e o fragmento do changelog).

- ci: 4fc58df3480d93601872273cb0d4f054665ca006 verde

## Leitura
- Faz o pedido (E14.726): `linhas_citadas` monta, das etapas do pedido, a linha exata que o `brief gerar` escreve (`- "<sem_controle(texto)>" (<id>)`, mesma função na escrita e na conferência) e a `LINHA_DO_GITHOOKS`; `caminhos_do_entregar` tira da escrita só a linha inteira igual a uma delas. Nada isenta pelo formato: um caractere a mais, outra etapa, `\r` no fim ou aspas gulosas deixam a linha conferida.
- As citações entram como strings no mesmo conjunto `sondas`, cujos outros leitores (`sem_texto_de_achado`, `sem_entrada_de_sonda`) comparam tuplas: sem colisão, e o isento de achado e sonda segue só o relido do parecer (`sondas_conferidas`, sem mudança).
- Tamanho: 10 linhas de código, um comportamento (H1).

## Achados das três revisões do PR 1043
- Review A1, QA A2 e segurança A1 (isenção pelo formato): fechados; só a cópia fiel sai, e `test_linha_com_o_formato_e_outro_texto_segue_barrada` (S1, etapa inexistente, aspas gulosas) barra.
- Review A2 (achado e sonda sem origem conferida): fechado; o diff não traz isenção nova, e S2 e S3 sem `Volta-de` seguem barradas no mesmo teste.
- QA A1 (decisão do recomendado some): fechado; `sem_texto_de_achado` intacto.
- QA A3 (teste "não barra" sem rc): fechado; os 4 testes afirmam `rc` e `escrita: barrada` ou a âncora `escrita: ok "bin/app"`.

## Verificadores
- Teste novo rodado aqui: `tests.test_brief_sonda_escrita` 17 OK no head; com o `bin/forge-check` da base, `test_k252_gerado_pelo_brief_gerar_nao_barra_o_selo` e `test_etapa_com_o_texto_do_pedido_nao_barra_o_selo` falham (falha antes, passa depois).
- `bin/forge-mutante tests/mutantes/v048-selo-citado-nao-escreve-2.json`: M1 a M5 `morreu` (rev 4fc58df3480d); um mutante por guarda mudada, o M2 é o "pelo formato".
- `catraca` vermelha só pelo rótulo `afrouxa-regra` (muda `bin/forge-check`), que entra depois das três revisões; fora da conta do CI (PARECER-LE-O-CI).

## Riscos residuais
- Pelo escopo decidido, a etapa do pedido cujo próprio texto manda gravar caminho protegido deixa de ser barrada no selo quando citada fiel; a barreira segue no hook `conformidade` na hora da escrita e nas linhas do autor no Entregar.

## Achados
- A1 (recomendado) bin/forge-check:9348 · `caminhos_do_entregar` reatribui o parâmetro `secoes` a um dicionário novo só para a linha seguinte ler o Entregar; filtrar direto a lista na linha do `entregar` diz o mesmo em uma linha, sem esconder o parâmetro.

## Parecer
Aprovado no 4fc58df3: só a cópia fiel da etapa do pedido ou da K-252 sai da conferência de escrita, os achados das três revisões do PR 1043 estão fechados com teste e mutante, e o CI do head está verde (fora a catraca do rótulo). O A1 é legibilidade e vira cartão depois do merge.
