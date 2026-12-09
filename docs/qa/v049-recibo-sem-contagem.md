---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-recibo-sem-contagem
commit: 4cdfaebdec9f16a76184bc5aa0f905c91e320899
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-08
---
# QA: v049 recibo sem contagem (E1.1058, PR 1339)

- ci: 4cdfaebdec9f16a76184bc5aa0f905c91e320899 verde

## Escopo e leitura do diff
Delta contra a base 0320e61a: `hooks/recibo.py` (N = `(?:\d+|sem contagem)` em LINHA e DO_CONTADOR), `tests/test_hook_recibo.py` (ataques 1 a 4 mais um guarda do caso comum), `tests/mutantes/v049-recibo-sem-contagem.json` (2 mutantes), `bin/forge-testes` (uma linha do MAPA) e o fragmento do changelog.

## Hook de trava do dono: não afrouxa
- A comparação da fala final com a linha do contador segue exata (versão, N, T, P): `sem contagem` só vale quando é o texto que o contador imprimiu. Número inventado no lugar (`0 de 20`, `7 de 20`), T trocado (`de 21`) e versão trocada (`0.0.2`) voltam (`test_projeto_novo_numero_inventado_no_lugar_de_sem_contagem_volta`).
- Num projeto com contagem, `sem contagem` inventado volta (`test_caso_comum_com_n_nao_aceita_sem_contagem`).
- Observação sem bloqueio: LINHA (forma, usada no recibo e no quadro sem cartões) passa a aceitar `sem contagem` em qualquer projeto. Antes já aceitava qualquer número nesses dois pontos, então a forma não ficou mais frouxa em substância; a exatidão está no ponto que dita a linha.

## Linha de bin/forge-testes (fora da lista do brief)
Julgado dentro do escopo: só soma `test_hook_recibo` ao mapa de `bin/forge-contador`, porque o teste novo roda o contador real. Não toca guarda de código nem afrouxa mapa; o CI do head passou.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Ataque 1: linha com `sem contagem` cala (quadro sem cartões) | test_projeto_novo_sem_contagem_com_a_linha_cala | quadro vazio, recibo antes do agente | passou |
| Ataque 2: com cartões, o P é imposto | test_projeto_novo_sem_contagem_com_cartoes_impoe_o_para_fazer | P exato (3 e 2) | passou |
| Ataque 3: sem a linha, volta | test_projeto_novo_sem_contagem_sem_a_linha_volta | fala sem linha, recibo sem linha | passou |
| Ataque 4: número, T ou versão inventados voltam | test_projeto_novo_numero_inventado_no_lugar_de_sem_contagem_volta | 4 variações exatas | passou |
| Caso comum não aceita `sem contagem` | test_caso_comum_com_n_nao_aceita_sem_contagem | N numérico | passou |

## Provas executadas
- `FORGE_SUITE_PROCS=1 python3 -m unittest tests.test_hook_recibo`: Ran 58 tests, OK.
- Vermelho (`bin/forge-testes --vermelho origin/develop --modulos test_hook_recibo`): `vermelho: base=0320e61a3a7a head=4cdfaebdec9f módulos=test_hook_recibo`; `prova (asserção)=4` (os quatro ataques falham na base e passam no head); `não prova (passa na base)=54`, entre eles o guarda do caso comum, que é de regra mantida e não de correção.
- Mutantes: `bin/forge-mutante tests/mutantes/v049-recibo-sem-contagem.json`: `M1 · morreu · hooks/recibo.py:26`, `M2 · morreu · hooks/recibo.py:25`. Cobertura (`--cobertura --base 0320e61a`): nenhuma condição mudada sem mutante.
- Projeto novo real: o teste roda o `bin/forge-contador` verdadeiro e confere a saída `0.0.1: sem contagem de 20 (`.
