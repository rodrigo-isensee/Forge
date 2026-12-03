---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-semaforo-agentes
commit: 84e18d4f277a8a037bcfc4ef7009731269d6c755
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-03
---
# Review de segurança: v048 (E14.1481, O7-SEMAFORO-PESADO, PR 1143), revalidação

Volta por delta: a rodada anterior (head 8aa3f0a7, aprovado, sem achado) fica no git.

- ci: 84e18d4f277a8a037bcfc4ef7009731269d6c755 verde (`gh pr checks 1143`, run 47105071862: bateria, catraca, instalação, suíte 1/10 a 10/10, teto de pulados e árvore já provada em `pass`; os `skipping` são os jobs de push na develop e a cobertura informativa)
- delta lido (`forge-check parecer delta`, 8aa3f0a7..84e18d4f): no domínio só `hooks/pesado.py`; fora dele `tests/test_semaforo_rodada.py` e `tests/mutantes/v048-semaforo-agentes.json`, conferidos como prova.
- achados anteriores: nenhum deste parecer; o A1 do review (o `--rodada` esperava a vez da própria sessão) está corrigido em `hooks/pesado.py:432`.

## Gatilhos
Gatilhos: controle do Forge (hook `pesado`, R-TETO), sem credencial, dependência nem workflow.

## Detalhe dos achados
Sem achado. O que sustenta a revalidação:
- O atalho novo (`hooks/pesado.py:432`) só dispensa a espera quando a vez gravada é viva (`vez_viva`, pid e início conferidos) e o pid dela é ancestral do processo (`e_ancestral`, `hooks/pesado.py:249`); não grava nem solta a vez, então não toma a fila de outra sessão. A trava vem do próprio hook (arquivo negado ao Bash) e quem chama é o mesmo usuário: sem fronteira nova.
- `e_ancestral` falha fechado: `/proc` ilegível ou de outro namespace (o sandbox) devolve False e o `--rodada` volta a esperar, com o teto do `timeout` que já existia; a cadeia tem limite de 64 passos e para no init. Sonda local no sandbox: `e_ancestral` com o ppid, 999999, None, '1' e 1 deu False em todos, sem exceção.
- `RODADA` (`hooks/pesado.py:510`) é o mesmo casamento exato do argv de antes, só movido para variável de módulo.
- Testes: a S1 roda sem `skip` (`test_rodada_sob_a_vez_da_sessao_que_a_lancou_nao_espera`, com o controle da outra sessão, que espera) e `test_ancestral_segue_os_pais_do_proc`; os mutantes SR-M11 a SR-M14 cobrem as guardas novas e morreram.
- `tests/test_testes_tocados.py` (o valor esperado com `test_semaforo_rodada`): bate com o `MAPA` de `bin/forge-testes:225`, que dá `bin/forge-mutante` a `test_semaforo_rodada`; os dois testes passam.

Rodado aqui no head 84e18d4f: `python3 -m unittest tests.test_semaforo_rodada` (12 testes, OK); os dois testes do mapa em `tests.test_testes_tocados` (OK); `bin/forge-mutante tests/mutantes/v048-semaforo-agentes.json` (SR-M1 a SR-M14 morreram).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do delta, os testes do item, os mutantes declarados e a sonda local de `e_ancestral`; sem varredor de segredos nem SAST no PATH (lacuna do ambiente; o delta não traz credencial).
