---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-cobertura-por-operando
commit: fb05c21e10df2375997a3cb21324c550771f7870
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-10
---
# Review de segurança: v049-cobertura-por-operando (E1.1439, PR 1391)

Diff `add31a5d..fb05c21e` (P1b do MUTANTE-COBERTURA-POR-OPERANDO): `mutado`, `na_janela`, `sai` e `operandos_sem_credito` em `bin/forge-mutante:729-786` e `:854-874`, o agrupamento por `(spec, id)` e o crédito por operando em `analisar_com_textos` (`:899-923`), `nos_de_condicao` iterativa sem descer na condição achada (`:647-656`), testes em `tests/test_cobertura_por_operando.py`, specs `v049-cobertura-por-operando*.json` e ajustes de `de` em specs antigas (sem mutante removido; o `v048-mutante-trocas-lista` só ganha pedido próprio, com os mesmos 8 ids). Sem workflow, dependência nem segredo. Confere as travas dos ataques do E1.1366 (security-engineer-294).

## Gatilhos
Gatilhos: controle do Forge que decide o portão (`--cobertura`, PQ do autor, e a catraca, as duas por `analisar_com_textos`), analisador de entrada controlada pelo autor do PR (diff, spec, `de`/`para`).

## Travas dos ataques 294
- **A1 (par-escudo na mesma condição): fechado.** Os pares do mesmo `(spec, id)` vão juntos (`:902`), nas duas fontes; o `--cobertura`, que parte o mutante em um por par, volta a juntá-los. Testes: `ParEscudo.test_pares_em_dois_operandos_nao_cobrem_nenhum`, `test_cobertura_e_catraca_dao_as_mesmas_faltas`, guarda legítima `test_pares_no_mesmo_operando_cobrem_esse_operando`.
- **A1b (par-escudo entre condições): fechado.** O mutado só credita em C se o texto fora de [ini, fim] fica igual (`:864`) e a contagem de condições não muda (`:866`); senão `muda outra condição`. Sondas no código do head: a S-A1b dá `sem mutante` em `bbb_flag` (L2) e `ddd_flag` (L4); variantes com o 2.º par fora de qualquer condição (`y = 0`→`y = 1`) e de mesmo tamanho (`yy = 0`→`yy = 1`) também não creditam. Teste: `test_pares_em_duas_condicoes_nao_cobrem_operando` (com `pela_catraca` igual).
- **A6 (janela por toque deixa de fora o vizinho absorvido): fechado.** Só sai da comparação o filho fora das janelas do head (borda inclusiva, `:752-753`) com um filho **direto** do mutado no mesmo intervalo deslocado (`:767-768`). Sondas: S-A6a (`or bbb_flag or`→`or bbb_flag and`), `bbb_flag or`→`bbb_flag and`, `and bbb_flag or`→`or bbb_flag and`, `or (bbb_flag or ccc_flag)` e absorção dos dois lados: todas `tira 2+ operandos`, nenhum crédito ao operando absorvido. Teste: `TrocaLarga.test_troca_do_operador_que_absorve_o_vizinho_nao_cobre` (as duas variantes).
- **A7 (`x or x`): fechado.** 2+ filhos não pareados de mesmo `dump` não creditam (`:777-778`). Sonda S-A7: `sem mutante · operando aaa_flag` com `o operando tem outra cópia na janela da troca`. O uso legítimo segue creditando: 3 cópias com um mutante por cópia e `fila.pop() or fila.pop()` com um por cópia dão rc 0 (cada cópia pelo seu nó). Teste: `test_duas_trocas_na_segunda_copia_nao_cobrem_a_primeira`.

## As duas decisões do autor
- **Filtro do lado do mutado tirado no A6: concordo, é redundante.** O filho de h pareado está estritamente entre duas janelas do head (`na_janela` falso); o texto entre janelas é copiado byte a byte (`:741-745`) e o deslocamento `d` soma só as janelas que terminam antes dele, então o intervalo `(a+d, b+d)` cai estritamente entre as janelas correspondentes do mutado, nunca dentro de uma. Além disso, `por_posicao` só tem filhos diretos do `BoolOp` mutado: o vizinho absorvido num `And` novo não tem par e entra no multiconjunto (é o que fecha o A6). O filtro que eu pedi não muda nenhum resultado.
- **`de` repetido aplicado na 1.ª ocorrência: aceito, sem caminho de ataque.** O par que cobre já exige o `de` único (`:703-704`); o repetido só pode ser um par a mais. A rodada recusa o mutante inteiro (`mutar`, `:574-576`, `inválido`, rc 2), e o equivalente também (`linha_do_equivalente`, `:492-495`). Se a 1.ª ocorrência cai fora de C, o A1b já fecha (`muda outra condição`); se cai dentro, o crédito fica só declarado e nunca provado. Sonda: `bbb_flag`→`bbb_flag` com `bbb_flag` duas vezes credita (rc 0 no `--cobertura`), mas o mesmo mutante é recusado pela rodada. Devolver `None` em `mutado` com `count != 1` seria mais explícito, mas não fecha nada que a rodada não feche.

## OP4 e OP5 (mortos por erro do teste declarado)
Os dois morreram com `(erro) o teste declarado deu erro sob o mutante e passa sem ele` (`/root/.forge-contrib/mutante-1391-a.log`). A rodada só conta o erro como morte com o controle verde e o erro num teste declarado (`erro_que_mata`, `:360-362`). Nos dois casos, o teste prova o comportamento, e não só quebra: o único efeito observável do mutante é a exceção, sem valor errado que uma asserção pudesse pegar.
- **OP4 (`:664`, `if nos is None else nos`→`if False else nos`):** sem `nos`, a função itera `None` (`TypeError`). `Preparo.test_condicoes_usa_a_arvore_recebida` afirma o valor `[("aaa_flag", 1, 1, 3, 11)]` e `[]`; sob o mutante, a falha vem antes da asserção. Em produção, o efeito é o mesmo: `condicoes(texto)` sem `nos` em `:1130` (`linha_base_bate`, que só captura `ValueError` e `SyntaxError`) quebraria o `--cobertura` e a catraca com exceção, o que falha fechado (CI vermelho), nunca rc 0. O mutante oposto (`if True`) é equivalente no resultado (os mesmos nós, só mais um parse), sem efeito de segurança.
- **OP5 (`:720`, `is None`→`is not None`):** sem `cache`, `mutado` recebe `None` (`TypeError` em `pares not in None`); `test_troca_que_nao_muda_o_ast_e_mutante_de_fachada` espera `ValueError` e recebe `TypeError`, então o erro é a prova de que `casa` sem cache funciona. Fica sem teste o outro ramo do mutante: com cache recebido, `casa` passa a usar um `{}` novo e perde o compartilhamento com `operandos_sem_credito`. É só custo, sem efeito no veredito, e limitado: um parse do arquivo por par que cobre, igual ao da base (que fazia dois por par). Não é achado de segurança. Se o `tech-lead` quiser prendê-lo, o caminho é a contagem de `ast.parse` do `CustoECache.test_parse_do_mutado_uma_vez_por_troca_em_condicao_de_muitos_operandos` passada por `casa`.
- **O que mudaria:** só um teste que capturasse `TypeError` de propósito tornaria a morte "por asserção", e esse teste não prova nada além do que o atual já prova. Não peço mudança.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Residuais dos ataques 294 sem mudança: A5 (fora do `BoolOp`, cartão MUTANTE-OPERANDO-FORA-DO-BOOLOP, decisão do dono pendente) e a editada pelo piso até o P2. Mutação oficial no head (`fb05c21e10df`): 41 e 8 mortos, nenhum sobrevivente (`/root/.forge-contrib/mutante-1391-a.log`, `-b.log`). Rodei no head `TrocaLarga`, `ParEscudo`, `Preparo` e o teste do OP5: 18 testes OK. Suíte: CI do fb05c21e todo verde (suíte 1-10, bateria, catraca e conferência, instalação, teto de pulados); pendente só `bateria (espera parecer)`, que espera este parecer.
- ci: fb05c21e10df2375997a3cb21324c550771f7870 verde

Ferramentas: leitura estática do diff, sondas com o `analisar_com_textos` do head num script local (`python3 -I`), sem rede. Sem varredura de segredo nem de dependência: o diff não traz segredo, dependência nem workflow.
