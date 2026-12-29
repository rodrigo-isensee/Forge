---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-trocas-c
commit: 29cbaa2b86e6e0a76fd0f50d83b34e5cba8a2373
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, trocas de texto que falham quando o trecho some, em 13 módulos de teste (E900.829, PR 1966)

## Gatilhos
Gatilhos: controles do Forge (só os testes que os provam: hooks, catraca, pré-envio e passo do CI; o diff não toca `hooks/`, `.github/`, `.githooks/`, `bin/`, `tests/catraca.py` nem `tests/config.json`).

## Parecer
Aprovado, sem achado.

afrouxamento real: não. O diff só toca 13 módulos de teste e o fragmento do changelog; nenhum controle, asserção ou valor esperado saiu ou mudou, e a troca nova só acrescenta recusa (trecho ausente ou vazio).

1. **Mesma variante de antes.** Comparei a árvore sintática dos 13 módulos na base (`452dacc90991d94bc382e593d6355266ce1d77e5`) e no head: desfeitas as 47 conversões e tirado o `import` do apoio, as duas são iguais em todos. Com o trecho presente, o apoio devolve o mesmo `str.replace`, com os mesmos argumentos (`tests/trocar_texto.py:15`), e ele não muda neste PR. Nenhum teste de hook ou de controle exercita variante diferente.
2. **Trecho ausente.** O apoio levanta erro de asserção (`tests/trocar_texto.py:14`) em vez de devolver o original. O teste marcado como falha esperada em `tests/evals/test_erros_por_papel.py` engoliria esse erro, mas já engolia a falha da asserção antes: não há perda.
3. **Os 11 pulos de `tests/test_hooks.py`.** Nenhum vem do diff, que não toca condição de pulo. A conta fecha pela leitura do código e pela sonda das condições neste sandbox; não rodei o módulo:
   - 5 testes que exigem o `/proc` do próprio namespace, os de `PODEM_PULAR` (`tests/apoio_sandbox.py`);
   - 4 fixtures de pid e sessão, puladas sem leitura do namespace de pid do pai (`tests/test_hooks.py:748`);
   - 1 teste com a mesma condição (`tests/test_hooks.py:810`);
   - 1 teste de permissão de pasta, que o root ignora (`tests/test_hooks.py:1989`): vem do usuário do processo, não do isolamento.
   No CI, a falta do `/proc` reprova em vez de pular, e o check `teto de pulados` está verde no head.

## Provas
- `tests/test_criterios.py`: 10 testes, verde. `tests/test_selo_desenho_existente.py`: 18 testes, verde. A suíte inteira e a mutação ficam com o CI.
- ci: 29cbaa2b86e6e0a76fd0f50d83b34e5cba8a2373 verde

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura estática, comparação de árvore sintática e os dois módulos acima; nenhuma ferramenta faltou para este escopo.
