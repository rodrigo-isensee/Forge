---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-trocas-a
commit: 9489fd588973a8a977bce98e3b35b9814fbeb24f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, trocas de texto nos testes (E900.790, PR 1958)

## Parecer
Aprovado, sem achados. As 231 trocas passam a acusar o trecho que sumiu, e o que os testes provam não mudou.

afrouxamento real: não. Nenhuma asserção, valor esperado, teste ou guarda sai; cada troca convertida só ganha uma falha a mais, a do trecho ausente. O diff não toca controle de produção, só testes e o fragmento do changelog.

- ci: 9489fd588973a8a977bce98e3b35b9814fbeb24f verde

### O que foi conferido
- **Árvore sintática, conta refeita com script próprio:** em cada um dos nove módulos, tirada a linha do `import` e devolvido cada `trocar(a, b, c[, n])` a `a.replace(b, c[, n])`, a árvore é igual à da `develop` em `ec310651e`. Total de 231: `test_catraca` 81, `test_etapa_do_brief` 39, `test_forge_dono` 24, `test_selo_e_entrega` 19, `test_volta_por_delta` 17, `test_selo_paralelo` 15, `test_brief_sonda_escrita` 14, `test_brief_ej34_sonda` 13, `test_erros_no_brief` 9.
- **Nada cala a troca:** nenhuma chamada tem argumento nomeado ou desempacotado; as 18 com limite usam `1`, o mesmo valor de antes; nenhuma tem o trecho igual ao novo; nenhuma está dentro de `assertRaises`, `suppress` ou `try` com `except`, que engoliriam o erro do apoio.
- **Nome repetido:** em `tests/test_selo_e_entrega.py:2165`, `mesclar` já tinha um parâmetro chamado `trocar`, que ali encobre o apoio. O corpo do método não chama o apoio, então não há efeito.
- **Substituição do PR 1953:** contra o head `4971f372c`, os testes são idênticos e o fragmento só muda de nome.
- **Testes rodados aqui:** `test_selo_paralelo` (36, OK) e `test_etapa_do_brief` (89, OK). Os outros sete módulos são prova do CI.

### O que ficou com `str.replace`
A conta do PR confere: 112 usos (49 na catraca, 36 nos de brief, 27 nos de selo, dono e volta; dois destes estão em código que roda em outro processo).
- As seis classes da catraca que o PR declara não têm nenhum uso restante.
- Os 12 usos de variante em `tests/test_volta_por_delta.py` foram lidos: sem a troca, o veredito esperado não sai e o teste cai. O motivo declarado procede.
- Há usos fora deste diff que passariam calados com o trecho ausente, porque o esperado é "sem violação": `tests/test_catraca.py:2044` e `:2045`, `tests/test_erros_no_brief.py:536` e `:545`. Nos quatro, o trecho existe hoje. O PR declara que as variantes restantes da catraca ficam para outro lote e que as de brief não foram conferidas uma a uma; por isso não é achado, e sim entrada para o próximo lote.

### Limites
- A falta do trecho não foi provocada troca a troca; a falha do apoio é provada por `tests/test_trocar_texto.py`, já na `develop`.
- Este PR não rodou junto com o dos lotes 4, 6 e 7: o segundo a entrar precisa do CI com o primeiro dentro, como o próprio PR diz.
