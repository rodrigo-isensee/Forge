---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-atualizar-tolera-correcao
commit: bbf18e450d7f9b754a7f1167152fd2232b93892a
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 · atualizar tolera uma versão de correção (E14.1228, PR 1125)

- ci: bbf18e450d7f9b754a7f1167152fd2232b93892a verde

## Critério → teste → resultado
Obrigação: E14.1226 (cópia do forge-check uma correção abaixo da marcada em `.forge/run/versao-nova` segue com aviso; o resto segue recusado).

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| igual segue sem aviso (`pr`, `brief gerar`, `entrega`) | `test_igual_segue_sem_aviso` | Z igual | passou |
| uma abaixo segue com aviso | `test_uma_correcao_abaixo_segue_com_aviso` | Z-1, limite da tolerância | passou |
| duas abaixo recusa e diz a tolerância | `test_duas_correcoes_abaixo_recusa_com_a_tolerancia_dita` | Z-2, logo fora do limite | passou |
| menor ou maior diferente recusa | `test_menor_diferente_recusa` (0.21.0, 0.21.3, 0.21.4, 1.20.4) | Y e X diferentes | passou |
| o cache antigo (`test_qa_doutor_034`) segue lendo o atraso | `test_o_forge_check_le_o_atraso_do_cache_mesmo_calado` | duas abaixo | passou |

## Cenários e resultado real
- Vermelho antes do verde: `bin/forge-testes --vermelho origin/develop --modulos test_atualizar_tolera_correcao` deu `vermelho: base=bac0f029ce25 head=bbf18e450d7f`; `uma_correcao_abaixo` e `duas_correcoes_abaixo` provam (asserção, falham na base); `igual` e `menor_diferente` passam na base (guardas de não regressão, mortos pelos mutantes M1 e M2).
- Mutantes (`bin/forge-mutante tests/mutantes/v048-atualizar-tolera-correcao.json`, spec a03b63a8): M1 morreu (bin/forge-check:11824), M2 morreu (:11826), M3 morreu (:11826), M4 morreu (:11852). Um mutante por linha de guarda mudada no diff (4 condições novas); sem sobrevivente.
- Bordas, sonda própria no head (projeto temporário, `brief gerar`): Z=0 marcado 0.20.0 contra 0.20.1 tolera com aviso; 0.20.9 contra 0.21.0 e 0.20.0 contra 0.21.0 recusam (Z=0 na `ultima` não vira "uma abaixo"); `ultima` menor que a cópia segue sem aviso.
- Malformada: `ultima` `0.20`, `abc`, `0.20.4.1`, `0.20.4-rc1`, inteiro, e cache com JSON inválido dão `aviso: versão não conferida`, sem recusa e sem tolerância dita. Cache ausente: segue calado. Comportamento do ramo `erro` já existente, não alterado pelo diff (fora do escopo).
- CI (`gh pr checks 1125`, head bbf18e45): suíte 1/10 a 10/10, python 3.14, instalação, verificações longas, pareceres e passos `pass`; `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes, que esperam parecer e rótulo. A suíte inteira não foi rerrodada.
- Acessibilidade e permissões: não se aplicam (CLI).
