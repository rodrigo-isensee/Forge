# Ataques antes do código: o marcador `[afrouxa-regra]` e o rótulo calam regra que não é R-CONFORMIDADE (v049 E1.222, I-230)

Documento de ataques antes do código, sem frontmatter (não é parecer de um commit; o parecer da construção vem depois, sobre o head final). Lido na develop `58124e9e881cc34374622e2aef913a74df8bada5`: `tests/catraca.py`, `.github/workflows/catraca.yml`, `bin/forge_pronto.py`, `bin/forge-abrir-pr`, `tests/test_catraca.py` (classe `EsperaNaoEVermelho`) e os logs dos runs 46824882216, 46825023928 e 46853581382 do #1129 (`gh run view --log`). Nada foi executado além da leitura e dos logs.

Gatilhos: controle do Forge (catraca, portão do merge), rótulo de exceção do dono.

## Como a decisão funciona hoje
- `tests/catraca.py:159` `TITULO_AFROUXA = re.compile(r"\[afrouxa-regra\b")`: casa a marca em qualquer lugar do título, com ou sem o que vem depois dos dois-pontos. O que o título declara (`R-CONFORMIDADE hooks/conformidade.py`) não é lido.
- `tests/catraca.py:2600`: só `R-CUSTO` e a falha do git (`NAO_LIBERAVEL`) ficam fora do rótulo. Todo o resto, inclusive `R-QA`, `R-NEUTRO`, `R-CONTRIB` e os testes afrouxados, é liberável.
- `tests/catraca.py:2602-2604` (`rotulo_liberado`, `:1485-1488`): o rótulo do dono posto depois do último push libera **todas** as violações da lista, sem olhar a regra.
- `tests/catraca.py:2619-2626`: com a marca no título, qualquer lista de violações liberáveis vira espera (rc 3); sem a marca, só a lista feita apenas de "mudança em <arquivo>" protegido (`so_protegido`).
- `.github/workflows/catraca.yml:66` e `:68-70`: com rc 3, a conferência sai verde e o agregador vira "catraca (conferência verde, falta rótulo)", amarelo. O check exigido segue barrando a junção.
- `tests/catraca.py:1069-1072` (`msg_guarda`): o próprio texto do R-QA de mutante faltante oferece "peça o rótulo `afrouxa-regra` ao dono". Liberar o R-QA pelo rótulo é, portanto, desenho e não descuido (docstring `:7`, "Exceção única das regras (menos `R-CUSTO`...)").
- Contradição de texto: o comentário `tests/catraca.py:154-156` diz que defeito "segue no rc 1" e que "só mudança em arquivo protegido é espera do rótulo". Já o código de `:2620` põe em espera qualquer regra quando o título traz a marca, e o teste `tests/test_catraca.py:5133-5137` confirma esse comportamento com uma violação `R-CONTRIB`.

## Evidência do #1129
- Run 46824882216 (título ainda sem a marca): a conferência lista `R-QA: guarda de hooks/conformidade.py mudada sem mutante declarado` (`hooks/conformidade.py:1596`, duas condições sem mutante e uma apagada em `:3136` da base) e `R-CONFORMIDADE: mudança em hooks/conformidade.py`. Resultado: exit code 1, vermelho.
- Run 46825023928 (título `... [afrouxa-regra: R-CONFORMIDADE hooks/conformidade.py] ...`): as **mesmas duas** violações, agora sob `catraca: espera (o título declara '[afrouxa-regra' e falta o rótulo do dono)`, e a conferência verde. Um defeito que o autor podia corrigir (o mutante faltante) passou a ser exibido como "só falta o dono", embora o título declarasse apenas R-CONFORMIDADE.
- Run 46853581382 (head final `c54e2ef1`, já com o rótulo): `1 violação(ões) liberada(s)`, só a `R-CONFORMIDADE: mudança em hooks/conformidade.py`. O R-QA tinha sido corrigido antes, em `e5c616bab` ("mutante para cada guarda..."). **No #1129 o furo não chegou à main**: o R-QA não foi liberado pelo rótulo. Se o dono tivesse rotulado no head do run 46825023928, porém, o rc seria 0 com o R-QA entre as "liberadas".

## Ataques
Atacante realista: o autor do PR (agente do time ou contribuidor). Ele controla o título e o código, mas não o rótulo, que só o `dono` de `tests/config.json` da base aplica (`rotulo_do_dono`, `:1474-1482`).

| # | Quem, como | O que passa sem revisão | Hoje |
|---|---|---|---|
| T1 | O autor muda a guarda de um hook sem mutante e põe `[afrouxa-regra: R-CONFORMIDADE <arquivo>]` no título. A catraca fica amarela, com "falta o rótulo do dono". | Nada sozinho: o check exigido segue pendente. O dano é o sinal enganoso, porque o defeito corrigível aparece como espera do dono. | **Real** (run 46825023928) |
| T2 | O mesmo de T1, e o dono, lendo no título que só R-CONFORMIDADE afrouxa, aplica o rótulo. | `rotulo_liberado` (`:2603`) libera também o R-QA de mutante faltante, ou um R-NEUTRO, um R-CONTRIB ou um teste afrouxado que o título não declarou. A guarda entra sem a prova de mutante. As linhas `catraca: liberada:` só aparecem no log e no resumo do job. | **Real e explorável**, mas depende do dono rotular sem ler a lista de liberadas. Severidade **média**. Não explorado no #1129. |
| T3 | Depois do rótulo, o autor edita o título (evento `edited`, sem push) para incluir mais regras. | Hoje nada muda, porque o título não restringe nada. Vira ataque **se** o conserto passar a ler o título sem amarrá-lo ao instante do rótulo (ver C2). | Ameaça ao conserto |
| T4 | Depois do rótulo, o autor faz um push que traz um R-QA novo. | Nada: o rótulo anterior ao último push não vale (`:2603`), e o caminho por conteúdo recusa violação nova (`violacoes_novas`, `:1534`; `:1591-1592`). | Fechado |
| T5 | Na promoção, o autor usa o rótulo de um PR já mesclado para cobrir o R-QA. | Nada: o caminho do PR mesclado só aceita "mudança em <arquivo>" com o mesmo blob (docstring `:9-12`). | Fechado |
| T6 | O autor usa a marca para transformar R-CUSTO ou falha do git em espera. | Nada: `custo` (`:2600`) tira os dois da espera e do rótulo (teste `test_custo_e_defeito_mesmo_com_o_titulo`, `tests/test_catraca.py:5162`). | Fechado |

## Veredito
**O furo é real.** O rótulo não tem escopo: libera toda regra, menos R-CUSTO e a falha do git (`tests/catraca.py:2600`, `:2602-2604`), e a marca no título põe qualquer regra em espera (`:2620`), contra o comentário `:154-156`. É explorável hoje por T2, com o autor como atacante e o dono como instrumento (rotular pelo título sem ler a lista de liberadas), com severidade média. O caso do #1129 mostrou o mascaramento (T1), mas o R-QA foi corrigido antes do rótulo (run 46853581382). A barreira que resta, os pareceres de review, QA e segurança (`--modo pareceres`), é independente do rótulo e continua exigida.

## Conserto mínimo proposto (dono: `tech-lead`; passa pelo rótulo do dono, porque `tests/catraca.py` é protegido)
- **C1 (escopo pelo título), `tests/catraca.py`, em `_main` (`:2598-2626`):**
  - Uma função `fora_do_declarado(viol, titulo)` devolve as violações cujo ID inicial (`R-XXX:`) não está entre os IDs `R-[A-Z]+(?:-[A-Z]+)*` escritos dentro de `[afrouxa-regra: ...]`.
  - A marca sem nenhum ID declara só `R-CONFORMIDADE`, o caso do protegido.
  - Essas violações entram no mesmo papel que `custo` tem em `:2600`: não abrem a espera de `:2620` e não são liberadas por `rotulo_liberado` nem por `rotulo_vale_pelo_conteudo`. O caminho do PR mesclado (`liberado_por_pr_mesclado_ou_none`) fica como está, porque já se restringe a "mudança em <arquivo>".
  - O comentário `:154-156` passa a dizer a regra nova, e `msg_guarda` (`:1072`) passa a dizer "declare `R-QA` no `[afrouxa-regra: ...]` do título e peça o rótulo".
- **C2 (título preso ao rótulo, contra T3), mesma função:** um evento `renamed` em `/issues/<n>/events` (a mesma lista que `eventos_do_github` já traz, `:1665`) posterior ao `labeled` do dono invalida o rótulo, com falha fechada. O dono rotula de novo após ler o título novo.
- **Testes que provam**, em `tests/test_catraca.py`, junto de `EsperaNaoEVermelho` (`cli` em `:5014`):
  - (a) guarda de hook sem mutante, protegido mudado e título `[afrouxa-regra: R-CONFORMIDADE x]`, sem rótulo: rc 1, não 3, com `R-QA:` na saída;
  - (b) o mesmo com o rótulo do dono depois do último push: rc 1, sem `liberada: R-QA`;
  - (c) título `[afrouxa-regra: R-CONFORMIDADE R-QA x]` com rótulo: rc 0 (corpus legítimo);
  - (d) rótulo e depois um `renamed` que acrescenta `R-QA`: rc 1;
  - (e) `[afrouxa-regra]` sem ID, só protegido e com rótulo: rc 0 (compatível).
  - O teste existente `:5133-5137` passa a declarar `R-CONTRIB` no título. É uma troca de literal de entrada e não afrouxa nenhuma asserção, mas `regra_testes_afrouxados` pode pedir o rótulo.
- **Tamanho:** cerca de 30 linhas de código e 70 de teste, dentro das 150.
- **Decisão do dono (`R-DECISAO`), fora do conserto:** se o R-QA de mutante faltante deve ser liberável pelo rótulo, mesmo declarado. Hoje `msg_guarda` diz que sim.

## A pr-texto local e a catraca (conferência) do CI sobre `hooks/`
- **Não há divergência de código no #1129.** As duas `pr-texto`, a local e a do CI, deram verde: no run 46825023928 o passo `--modo pr-texto` terminou sem violação. O R-QA de mutante e o "mudança em hooks/conformidade.py" vêm do `--modo regras` (`violacoes_das_regras`, `tests/catraca.py:1330-1346`), que a `pr-texto` nunca roda. O brief da E14.1283 mandava rodar só a `pr-texto`.
- **R1 (recomendado, informativo), `bin/forge_pronto.py:78`:** o `pronto` local roda só `--modo pr-texto`, e o resultado pode parecer "igual ao CI" (a mensagem `:81` diz "o CI reprova igual") enquanto o `regras` do CI fica vermelho. O `bin/forge-abrir-pr:218` já roda os dois modos. Conserto: o `pronto` roda também `--modo regras`, ou a linha diz que a `pr-texto` não cobre as regras. Dono: `tech-lead`.
- **R2 (informativo), `.github/workflows/catraca.yml:56-60`:** o CI roda a catraca, o `bin/forge-check` e o `bin/forge-mutante` da **base**, e o local roda os do head. Num PR que muda esses arquivos, os resultados podem diferir. O erro vai para o lado fechado, porque a base é a autoridade e o head não afrouxa a própria regra. Não é furo.

## Ferramentas
Leitura estática e `gh run view --log`. Nenhuma varredura nem suíte foi rodada (o brief veda teste pesado).
