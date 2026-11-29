---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-faixa-forge-testes
commit: e75d6d3fc256f32fa53f9efd91af5c077b26f4d4
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 E14.388 (AFETADOS-LOCAIS), revalidação da volta 1 no e75d6d3f

## Gatilhos
Gatilhos: controle do Forge (bin/forge-testes, plano de testes consumido pelo forge-mutante e pelo conferir-reversao)

- ci: e75d6d3fc256f32fa53f9efd91af5c077b26f4d4 verde (run 46263657303: suíte partes 1-5/5, bateria, instalação, teto de pulados e catraca verdes)

## Detalhe dos achados
Delta lido com `forge-check parecer delta` (7b2b563b..e75d6d3f): no domínio, só `bin/forge-testes:436-445` (`citam_o_nome` e `cita_o_nome`). Fora do domínio, mas lidos porque provam os achados anteriores: `tests/test_afetados_catraca_custo.py:121`, `tests/test_forge_testes.py:56`, `tests/test_testes_tocados.py:948` e os mutantes M7 e M8 em `tests/mutantes/v048-faixa-forge-testes.json`.

- **A1 (1ª rodada, bloqueante): resolvido.** A asserção de `tests/test_afetados_catraca_custo.py:121` espera `{test_testes_tocados, test_forge_testes}`, com o comentário da convenção. O CI do head está verde na parte 5/5, onde o teste falhava, e local o módulo passa.
- **A2 (1ª rodada, recomendado): resolvido.** `bin/forge-testes:437` soma `citam_o_nome` à união do plano. Nada sai: o retorno continua sendo uma união que só cresce. Conferi em todos os módulos de `tests/`, comparando `modulos_do_teste` na base (7b2b563b) e no head: nenhum plano perdeu módulo e 13 planos ganharam (por exemplo, `test_fechar_pr_numero` agora leva `test_fechar_tmp`, o caso da 1ª rodada). A falha fechada fica igual (os retornos None não mudaram). A expressão de `bin/forge-testes:445` é linear (lookbehind fixo, sem quantificador aninhado). Logo, sem risco de travar com entrada longa. Os testes `test_quem_roda_o_modulo_pelo_nome_entra` (palavra inteira; `test_ab.`, `o_test_a.` e `test_a.py` ficam de fora) e `test_todo_teste_rodado_pelo_nome_leva_quem_o_roda_ao_plano` (corpus real) passam local. Os mutantes M7 e M8 apontam para eles.
- **Correção da sonda S2 da 1ª rodada:** o `--listar` com o caminho explícito segue `modulos_sem_mapa` (`bin/forge-testes:694`, FORGE-TESTES-SEM-MAPA: pedir o módulo é dizer qual rodar), que não muda e não passa por `modulos_do_teste`. O plano do diff segue `planejar`: na base, ele deu 12 módulos sem `test_fechar_tmp`; no head, deu 13, com ele. A2 valia por esse caminho. A S2 tinha exercitado o outro.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usei git, a biblioteca padrão (comparação dos planos base × head e a chamada direta de `planejar`) e o `gh` só para ler os checks. O delta não traz segredo nem workflow: não rodei o detector de segredos nem o auditor de workflows.
