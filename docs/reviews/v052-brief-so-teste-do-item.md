---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-brief-so-teste-do-item
commit: d4986c1c11ca11377f0570595ebee255623edcae
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-31
---
# Review: v052, E900.1516 (PR 2058)

## Rodada anterior: reprovado no head `a85c0cb4b30018ed78eb8cd9233170b742190f6e`
Reprovado só por dois textos. O código estava certo e tirava só o que o dono mandou tirar. Os achados eram:

1. **A1, bloqueante,** `skills/briefs-e-conferencia/autor-ate-o-merge.md:15`: ainda mandava o autor rodar `ConferirTodas` e os testes de tamanho de texto, que o brief já não pede.
2. **A2, bloqueante,** `skills/briefs-e-conferencia/conferencia-da-entrega.md:11`: ainda dizia "o autor roda só os testes afetados, para se guiar", o contrário da decisão do dono de 31/12 10:44.
3. **A3, recomendado,** `bin/forge-testes:138`: o comentário dizia que o `brief gerar` cobra a mesma lista de testes de texto.

O que aquela rodada conferiu e o delta não mudou:

- `pqs_de_pre_envio` perde três provas: testes afetados, tamanho de texto e `ConferirTodas`. As três rodam testes além do item. A da descrição do PR fica, nos briefs `codigo` e `pr`.
- Os briefs gerados pela base e por aquele head só diferiam nessas provas e na frase do `PQ_DO_CI`.
- O `entregar` sem efeito fica por causa de `tests/test_conformidade_verde.py:782`, que o passa pela posição.
- `test_os_afetados_trazem_a_linha_pronta` guardava só a linha de referências da prova dos afetados.
- `test_a_lista_do_brief_e_a_do_modo_de_texto` guardava só a igualdade com a constante apagada. A lista do `--texto` segue fixada por extenso em `test_roda_os_testes_de_texto_num_comando_so_com_rc_e_resumo`.
- `test_codigo_traz_descricao_texto_e_testes_afetados` foi trocado por `test_codigo_traz_a_descricao_e_so_o_teste_do_item`, que confere a descrição e a ausência das três provas.
- Os mutantes M3, M4 e M10 de `mp1311-pre-envio-fabrica` e PL-M2 de `v052-brief-pq-literal` só guardavam o que o dono mandou tirar.

## Revalidação no head `d4986c1c11ca11377f0570595ebee255623edcae`
Delta lido: de `a85c0cb4b30018ed78eb8cd9233170b742190f6e` a `d4986c1c11ca11377f0570595ebee255623edcae`, dois commits e sete arquivos, sem merge no intervalo.

- **A1, A2 e A3 fechados.** As três frases estão como o parecer pediu, e o resto de cada linha não mudou. O corpo do PR também foi atualizado.
- **Defeito novo:** nenhum achado.

### O filtro da volta
A volta copiava o `Pronto quando` do brief anterior e devolvia as três provas ao autor. A rodada anterior deste review não viu isso; o conserto o fecha.

- **Tira as 9 formas.** Rodei a `pqs_de_pre_envio` das versões antigas do `bin/forge-check` e passei cada linha pelo filtro novo: todas as formas das três provas saem, com número ou com `PQ-N`, e a da descrição do PR fica.
- **Mantém a escrita à mão.** Lido, sem escrever, contra os briefs já guardados: saem 2755 linhas, em 6 formas, todas do gerador. As variantes à mão do mesmo comando ficam.
- **Não quebra a conferência da volta.** Ela só exige iguais ao anterior os blocos `Objetivo` e `Relatório`; o `Pronto quando` não entra. Os números não mudam, e as provas novas seguem do maior número do brief anterior.

### Os dois pontos que o CI derrubou
- **O script citado no `bin/forge-check`: resolvido.** `test_nenhum_portao_cita_o_script` existe para o portão não chamar o script. O texto era só dado de comparação e nunca foi executado. Agora o nome não está no arquivo, nem partido em pedaços para escapar da busca, e o filtro de fato não depende dele. O teste não foi tocado.
- **O PL-M2: resolvido.** A catraca acusa mutante retirado com o trecho ainda no código. A guarda dele, a linha de referências que o gerador escrevia, saiu de verdade; o trecho tinha voltado só como texto do filtro. Agora não está no arquivo, e a parte nova que lê o formato tem mutantes próprios, ST-M10 e ST-M12. No head a catraca já não o acusa.

### O limite declarado
Não importa. Para sair por engano, a linha à mão precisa ter as mesmas opções, a mesma base e todo o texto do gerador, que manda rodar os testes afetados: é o pedido que o dono retirou, seja qual for o script. O mesmo vale para o formato das referências. Palavra a mais no comando, outra base ou texto a mais no fim fazem a linha ficar (S2 a S4).

Dois restos, sem ação neste PR: a volta de um brief antigo ainda copia, na prova do CI, a frase "rode só os testes afetados para se guiar", que o PR declara; e a prova dos afetados escrita à mão num brief antigo também segue na volta, que é o comportamento pedido.

### Os dois valores esperados trocados
- `test_branch_fora_da_forma_fica_com_o_marcador`: a linha onde o marcador `<branch>` aparecia saiu. O teste agora exige uma linha só, com o marcador `<corpo do PR>`, e segue exigindo que o texto da branch inválida não apareça. A proteção é a mesma.
- `test_codigo_do_forge_prova_pelo_ci_sem_o_d2_e_fora_do_forge_nao`: trocou a frase dos afetados pela nova, "aqui rode só o teste do próprio item; os outros ficam com o CI do PR". As conferências do `PQ_DO_CI`, da ausência do D2 e do caso fora do Forge ficaram.

As duas trocas acompanham a decisão do dono e não afrouxam outra coisa.

## Sondas
- S1 · linha dos afetados do gerador com outro nome de script, `bin/outro` · espera: sai, o limite declarado · obtido: sai
- S2 · a mesma linha com duas palavras no lugar do script, `python3 bin/outro` · espera: fica · obtido: fica
- S3 · a mesma linha com a base `origin/x` · espera: fica · obtido: fica
- S4 · a mesma linha com texto a mais no fim · espera: fica · obtido: fica
- S5 · duas linhas de 200 mil caracteres que começam como a do gerador · espera: resposta imediata · obtido: 3 ms nas duas

## Parecer
**Aprovado.** Os três achados estão fechados, o filtro faz o que promete e os dois consertos resolvem a causa.

- **Testes tocados:** `test_pre_envio_brief`, `test_brief_gerar_pq_literal`, `test_volta_por_delta` e `test_testes_tocados.NaoEPortao`: 176 testes, OK.
- **Mutação:** não rodei à mão; valem os cinco checks "mutação (specs do diff)" do CI, verdes neste head.
- **CI:** concluído neste head; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.
- **Não verificado:** nenhuma volta foi gerada com a ferramenta real; a prova é o teste, em pasta descartável.

afrouxamento real: sim. O autor deixa de rodar, antes do envio, os testes afetados, os de tamanho de texto e a conferência das specs de mutantes, agora também na volta, e a conferência da entrega deixa de repetir as duas últimas; erro em teste de outro item passa a aparecer só no CI do PR. É o que a decisão do dono de 31/12 10:44 autoriza, e a de 10:48 mantém a suíte inteira no CI. O PR tira só isso: `.github`, `.githooks`, `hooks`, `scripts`, `tests/config.json` e `tests/catraca.py` não têm diferença contra a base, e em `bin/forge-testes` só muda um comentário.

- ci: d4986c1c11ca11377f0570595ebee255623edcae verde
