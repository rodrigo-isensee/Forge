---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-prepush-local-so-o-que-mudou
commit: 631b5ce5349b3ec56d4fb9882ed1e7c530dad785
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048, o pronto rápido das stacks confere só os arquivos mudados (PR 1106, E14.1107), 1.ª rodada

Diff contra a develop (Base-sha df18e74d4170c63fc18f889b75165b59415416b6), 5 commits, 6 arquivos: `stacks/python/pronto.md`, `stacks/node-react/pronto.md`, `tests/test_forge.py`, `tests/test_prepush_k152.py`, `tests/mutantes/v048-prepush-local-so-o-que-mudou.json` e o fragmento `changelog.d/v048-prepush-local-so-o-que-mudou.md`.

- ci: 631b5ce5349b3ec56d4fb9882ed1e7c530dad785 verde

## Achados
- A1 (recomendado) stacks/node-react/pronto.md:7 · o caminho só-mudados da stack node-react não tem teste nem mutante (M1 a M5 miram só a python); a sonda manual deu certo, mas uma regressão no comando do eslint ou do prettier passa verde; um teste espelho de PrePushLocalSoMudados para node-react resolve
- A2 (recomendado) stacks/python/pronto.md:7 · a expressão do merge-base se repete cerca de 20 vezes numa linha só, o que dificulta a leitura e o ajuste pelo projeto; uma variável no início do comando (por exemplo `b=$(git merge-base ... || git hash-object ...)`) encurta a linha sem mudar o comportamento

## Parecer
Aprovado. O comando faz o que o pedido pede: confere os arquivos mudados desde o merge-base com a `origin/develop`, sem os apagados; não roda a ferramenta com a lista vazia; e confere o projeto inteiro quando só houve arquivo apagado ou quando não há merge-base.

Pontos do brief:
- Teste restaurado: o trecho de `PreEnvioDoModelo.test_envio_que_apaga_codigo_roda_o_pronto_rapido` em `tests/test_forge.py` é idêntico ao da base (diff vazio contra df18e74d), e continua esperando `ruff check .`.
- Cinco valores esperados mudados: três em `tests/test_forge.py` (linhas 1498, 1534 e 1562) e dois em `tests/test_prepush_k152.py` (`test_com_as_ferramentas_o_pronto_rapido_roda` e `test_pronto_reprovado_barra_e_lembra_o_comando_de_instalar`). Todos trocam `.` pelo arquivo que o envio mudou, como o corpo do PR explica; nenhum afrouxa a asserção (a lista de chamadas continua comparada por igualdade).
- Envio que só apaga arquivo: confere o projeto inteiro. Provado pelo teste restaurado, por `PrePushLocalSoMudados.test_so_apagou_arquivo_confere_o_projeto_inteiro` e pelos mutantes M4 e M5, que morrem.
- Arquivo protegido: `templates/projeto/.githooks/pre-push.local` e `bin/` estão fora do diff (`git diff --stat` vazio). O comando roda em `bash -c`, então o `set -e` dele não vaza para o hook.

O que rodei: `python3 -m unittest tests.test_prepush_k152 tests.test_forge.PreEnvioDoModelo` deu 33 testes OK. `bin/forge-mutante tests/mutantes/v048-prepush-local-so-o-que-mudou.json` deu M1 a M5 mortos. Uma sonda manual do comando node-react com um `pnpm` falso (sem merge-base, um `.ts` mudado, só doc, só apagado) deu as chamadas esperadas, com o `tsc` sempre no projeto inteiro. O CI do head está verde fora os checks que esperam o parecer.

Tamanho (H1): duas linhas de comando mudadas, dentro do teto. Regras de leitura do `praticas.md` que alcançam o diff (nomes e duplicação; regras com ID): só o A2. Segurança fica com o parecer do `security-engineer`, que corre em paralelo.
