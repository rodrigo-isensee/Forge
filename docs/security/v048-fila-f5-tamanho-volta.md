---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-fila-f5-tamanho-volta
commit: 7c0188c534b631af80f743d3e66c7b56a39ccc67
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-03
---
# Review de segurança: v048 (E14.1539, PR 1158, F5-TAMANHO-PELA-FERRAMENTA)

## Gatilhos
Gatilhos: controle do Forge (bin/forge-check)

- ci: 7c0188c534b631af80f743d3e66c7b56a39ccc67 verde

## Resumo
Diff `origin/develop...7c0188c5`: `tamanho_na_volta` (bin/forge-check:1590), o laço de aviso em `gerar_volta` (bin/forge-check:5402) e a junção numa linha dos shas ilegíveis no `pr` (bin/forge-check:2245). A pergunta do brief: a medida do tamanho pode ser contornada dividindo a volta ou trocando a base? Não pode.

- Dividir a volta: a medida é `base_sha...ref` (três pontos, bin/forge-check:1594), acumulada desde a base, e não só o delta da volta. N voltas pequenas somam no mesmo número. Teste: `test_item_acima_do_teto_avisa_na_volta_com_o_corte` (200 linhas avisa, 150 não).
- Trocar a base: o `sha_base` vem do `Base-sha` do brief anterior. Esse campo só aceita hex de 40 (bin/forge-check:3103) e só vale se for ancestral da ref (bin/forge-check:5387). Fora disso, vale o merge-base real com `origin/<base>` (bin/forge-check:10615). Não há injeção de opção no diff do git nem ref arbitrária. Um Base-sha dentro da branch encolheria só o aviso, que é informativo por desenho. As barreiras medem contra a base real: `tamanho_do_pr` (`base_da_entrega`, bin/forge-check:1545) e o modo `pr-texto` da catraca no CI (base do GitHub). Quem sela o brief é o Jarvis, não o autor.
- Falha do git: com `estrito=True`, sai o aviso "não conferido" em vez de silêncio (teste `test_diff_que_o_git_nao_le_avisa_nao_conferido`). O aviso não barra, o que bate com o contrato de aviso.
- Saída no stderr: os nomes de função do corte passam por `sem_controle` (bin/forge_tamanho.py:98) e pelo filtro de identificador (A1 de E38.11). A linha nova do `pr` imprime só `sha[:7]` e um inteiro.

Rodado: `python3 -m unittest tests.test_f5_tamanho_na_volta` (3 testes, OK, carga 4.66). A suíte inteira rodou só no CI, verde no head. O mutante não rodou (trabalho leve): os 4 mutantes da spec cobrem os ramos novos.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e git. O diff não traz segredo nem dependência nova, então não houve varredura de segredos nem de dependências.
