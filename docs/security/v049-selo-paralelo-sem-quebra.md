---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-selo-paralelo-sem-quebra
commit: 0ecd1b596ef287fcb62844a8d7a91a064d5a5afc
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-18
---
# Review de segurança: v049 (selo em paralelo sem quebra, PR 1581, E1.2803)

Primeira rodada. Li o diff inteiro contra a develop (1e30b979..0ecd1b59). Conferi S1, S2, S3, S5 e S6 e os ataques A8, A9 e A12 de `docs/security/ameacas/v049-selo-paralelo-sem-quebra.md` (commit a965e460) contra o código. Revisão estática, com sondas no scratchpad sobre o harness do `tests/test_selo_paralelo.py`. Nada externo.

Gatilhos: controles-do-forge (`brief selar`, corte M16, escrita do pedido sob trava, `selo_do_brief` lido pelo hook `agentes`).

Afrouxamento real: sim. O corte M16 do `R-BRIEF` deixa de reprovar a etapa de outro papel acrescentada depois do `gerar`. Isso está coberto pela DECISÃO DO DONO de 2026-12-16 10:17 (opção D, R1 a R6), e o PR tem o rótulo `afrouxa-regra`.

- ci: 0ecd1b596ef287fcb62844a8d7a91a064d5a5afc verde (fora `catraca`, `catraca (conferência)` e `bateria (espera parecer)`, que esperam o parecer ou o rótulo; suíte 1/10 a 10/10, mutação das 5 specs, bateria e instalação verdes)

## Gatilhos
Gatilhos: controles-do-forge

## Achados
- A1 (bloqueante) bin/forge-check:12711 · A12(b) incompleto: a releitura sob a trava compara o pedido sem o `## Histórico`, mas `linhas_de_decisao` (:9577) lê o pedido inteiro. Uma DECISÃO DO DONO gravada no Histórico durante o selo não reprova: sela com o hash velho e sem o E8 (S1). O v049 tem 13 dessas linhas no Histórico.
- A2 (bloqueante) bin/forge-check:9070 · A5 pede que o id fora de `[0-9]` reprove como hoje. Com o regex só ASCII, a linha `- E1.٤ (<papel do destino>): x` some de `etapas`, e o corte, que na base reprovava, passa sem nada (S2). Falha aberta: a etapa fica invisível a toda a ferramenta.
- A3 (recomendado) bin/forge-check:12732 · `briefs_selados` ainda aceita qualquer selo do nome. O conteúdo antigo, posto de volta no disco, conta como selado para a entrega e para as provas por critério (`briefs_selados_da_entrega`, `provas_por_criterio`), embora o hook o barre (A8). Use o `ultimo_selo` também ali.

## Sondas
- S1 · `brief selar` com `gravar_no_historico(arq, "DECISÃO DO DONO: nova regra sem conferência")` injetado antes da gravação (INJETOR do teste) · espera: `o pedido mudou durante o selo` · obtido: rc=0, `resultado: selado` com hash de 2 decisões; o selar do zero reprova (3 linhas, E8 sem `confere=`)
- S2 · `conferir_corte` do brief (Fora E1.2, E1.3) contra o pedido com `- E1.٤ (<papel do destino>): x`, com o destino nesse papel · espera: reprova como na base · obtido: base `(etapa do papel do destino fora do Entregar)`; head: etapas sem E1.٤ e nenhuma reprovação

## Detalhe dos achados
- **A1.** Evidência: `bin/forge-check:12711` compara `sem_o_historico(...)` (`:12634`). As decisões vêm de `linhas_de_decisao(pedido_txt)` sobre o texto inteiro (`:9577`, via `decisoes_cobradas` e `pendencias_da_conferencia`). A forma `- <data> <hora>: DECISÃO DO DONO ...` do Histórico abre a decisão (`ABRE_A_DECISAO`).
  - Caminho: o Jarvis grava uma decisão no Histórico (o v049 tem 13) enquanto um selo de 5 a 10 min roda em paralelo. O brief sai selado sem a decisão e sem a cobrança do E8 (`R-DECISAO`). O A12 do modelo pedia que o hash das decisões rodasse de novo sobre o texto relido, e o texto do PR afirma que a decisão gravada durante o selo reprova.
  - Severidade: média.
  - Correção mínima: no `conferir`, compare também `[l for _, l in linhas_de_decisao(...)]` e `mencoes_da_frase` do texto relido contra os da primeira leitura. O A12 também pede que uma leitura sem a seção `## Histórico` reprove, e isso falta no código.
  - Teste: um caso `dec_hist` no `test_pedido_mudou_entre_as_leituras_reprova`, que exige a reprovação. Esforço P. Dono: tech-lead.
- **A2.** Evidência: `ETAPA_DO_PEDIDO` (`:9070`) e `ID_INTEIRO` (`:9430`) agora só ASCII. Não há nenhuma conferência da linha de etapa com dígito Unicode. O `test_id_com_digito_unicode_nao_completa` prova só que ela não completa, e não que reprova.
  - Caminho: uma etapa do destino escrita com dígito de outra escrita, por cópia de texto externo ou por injeção, deixa de reprovar o corte. O destino não vê a etapa e nenhum portão a cobra.
  - Severidade: baixa. O requisito R5/A5 é explícito, e a base fechava.
  - Correção mínima: ao ler `## Etapas`, a linha que casa a forma antiga (`E\d+\.\d+...\(...\):`) e não a ASCII reprova no selo (`id de etapa com dígito não ASCII`). Aplicar a mesma paridade aos `\d` que restam em ids de etapa: `:9139`, `:9169`, `:9639`, `:9777`, `:9779` e `:9965`.
  - Teste: o caso do destino, que exige a reprovação no `brief selar`. Esforço P. Dono: tech-lead.
- **A3.** Evidência: `bin/forge-check:12732` (`reversed(selos_do_pedido)`, qualquer sha do nome).
  - Caminho: um brief selado v1 é editado e selado de novo como v2, e depois alguém põe o v1 de volta. O hook barra o acionamento, mas a entrega e o `provas_por_criterio` leem o v1 como selado.
  - Severidade: baixa.
  - Correção mínima: em `briefs_selados`, só passa o sha igual a `ultimo_selo(selos, rel)`. Esforço P. Dono: tech-lead.

Conferido sem achado:
- S1 e A0 a A6: `completar_fora` (`:12612`), coberto pelos testes do `Completar`.
- S2 e A11: `cmd_anotar` sob `pedido_travado` (`:7017`), sem trava aninhada no mesmo processo (o `propagar_decisao` grava só briefs).
- S3 e A8: `ultimo_selo` no `selo_do_brief` (`:12434`).
- S6 e A12(a): os quatro escritores do pedido no `bin/forge-check` gravam por temporário e `os.replace` sob a trava da pasta.
- A9: a releitura do brief em `:12709`, sob a trava, e dois selos do mesmo brief gravam uma linha só.

Rodei o `tests/test_selo_paralelo.py` (31 testes, OK). A suíte inteira fica com o CI do head.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do código, `git`, `gh pr checks` e sondas locais no scratchpad. Não usei varredura de segredos nem de dependências: o diff não toca nenhuma das duas.
