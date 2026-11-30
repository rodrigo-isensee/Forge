---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-gerador-diagnostico-excecao
commit: 4d72669b5e49d374e5b16b9f984c75a1beea491b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-28
---
# Review de segurança: v048, diagnóstico da exceção do gerador em gerar-derivados (E14.76), 1ª rodada

Gatilhos: CI/CD (conferência dos derivados que roda no envio e no CI; falha fechada)

Escopo lido: `8c29c299..4d72669b` inteiro (4 arquivos): `scripts/gerar-derivados.py`, `tests/test_gerar_derivados.py`, a spec `tests/mutantes/v048-gerador-diagnostico-excecao.json` e o fragmento do changelog.

## Conferência
- Falha fechada mantida: `scripts/gerar-derivados.py:66-71`. Os três ramos com `rc != 0` (exceção, desatualizado e vermelho) põem `codigo = 1`, e nenhum ramo novo leva rc diferente de 0 a "em dia" ou a `codigo` 0. A exceção só é reconhecida com `rc != 0` (`:49`), então um gerador que cita o texto do traceback e sai 0 não muda de classe (`test_traceback_citado_com_rc_0_nao_e_excecao`). O caso inverso, um `--conferir` com rc 1 cuja saída cita um traceback, vira "gerador vermelho" no lugar de "desatualizado". Continua rc 1, então não há bypass, só um rótulo diferente.
- Vazamento na linha da exceção: `:51` mostra só a última linha da saída, cortada em 300 caracteres. Antes a exceção caía no ramo `saida[-300:]` (`:71`), que mostrava os últimos 300 caracteres do traceback, com as linhas `File "<caminho absoluto>"`. A mudança reduz o que sai: os quadros do traceback não aparecem mais (o teste confere `assertNotIn("Traceback")`). Sobra o que a própria mensagem da exceção traz. Exemplo verificado: um `FileNotFoundError` mostra o caminho que o gerador abriu, como já mostrava antes. Os geradores são uma lista fechada do repositório (`GERADORES`), rodam com `-I`, sem `GIT_*` e com stdin fechado. A saída vai para o terminal de quem envia ou para o log do CI, o mesmo destino de antes, e nenhum dos geradores lê segredo. Não há caminho de ataque.
- Mutantes: `bin/forge-mutante` no head matou M1, M2 e M3 (`:49`, `:49` e `:66`). Os 12 testes de `tests.test_gerar_derivados` passam neste head.
- ci: 4d72669b5e49d374e5b16b9f984c75a1beea491b verde

## Detalhe dos achados
Sem achado. Nota de diagnóstico, sem efeito na segurança: exceção com mensagem de várias linhas mostra só a última linha (sondado: `ValueError: a\nlinha2` vira `linha2`). Fica para o review, se valer.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática, sonda local de `excecao()` (caminho absoluto na mensagem, mensagem de 1000 caracteres cortada em 300, mensagem de várias linhas, rc 0), `bin/forge-mutante` e os testes do arquivo. O varredor de segredos e o SAST não estão no PATH. Isso não muda o parecer: o PR não traz dependência nova, workflow nem segredo.
