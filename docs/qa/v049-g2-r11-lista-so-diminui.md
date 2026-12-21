---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-g2-r11-lista-so-diminui
commit: 93ee1073bc3c4d2b93706b42eae845e55aae9b51
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-20
---
# QA: v049, G2 R11 (E1.3165, PR 1630, classe C)

Código testado: `93ee1073`. O commit acima dele (`35bf365b`) só traz o parecer de segurança. Passada única (`R-QA`), numa cópia própria da branch.

- ci: 93ee1073bc3c4d2b93706b42eae845e55aae9b51 verde
- CI do head (run 50703614021 no `93ee1073`): as 10 partes da suíte, `teto de pulados`, `instalação`, `bateria (passos)`, `bateria (pareceres)`, `bateria (verificações longas)`, as 3 de `mutação` e `catraca (conferência)` em success. `bateria` e `catraca` esperam parecer e rótulo. A suíte inteira não foi rerrodada aqui.

## Critério → teste → resultado
Obrigação: casos L1 a L11 do modelo de ameaças (`docs/security/ameacas/v049-g2-parecer-status-v0.md`, seção R11), 12 testes `test_e3_*` em `tests.test_catraca.ListaFechadaSoDiminui`.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| L1 acrescentar número reprova | `test_e3_lista_que_cresce_reprova` | conjunto maior que a base | passou |
| L1 rótulo não cala | `test_e3_rotulo_nao_cala` | rótulo do dono e dispensa | passou |
| L2 apagar | `test_e3_lista_apagada_reprova` | arquivo ausente | passou |
| L3 apaga e recria maior | `test_e3_apaga_e_recria_maior_reprova` | diff líquido `M` | passou |
| L4 renomear | `test_e3_lista_renomeada_reprova` | `D` mais `A` | passou |
| L5 link, submódulo, pasta | `test_e3_lista_link_ou_pasta_reprova` | modos 120000, 160000, pasta | passou |
| L6 modo 100755 | `test_e3_lista_modo_muda_reprova` | modo | passou |
| L7 forma (bool, float, texto, BOM, NaN, objeto, base fora da forma) | `test_e3_lista_fora_da_forma_reprova` | tipo dos itens | passou |
| L8 reordenada ou repetida passa | `test_e3_lista_reordenada_passa` | igualdade de conjunto | passou |
| L9 merge devolve número | `test_e3_merge_devolve_numero_reprova` | L_m contra L_b, L_h igual ao merge-base | passou |
| L10 criar a lista passa no R11 | `test_e3_lista_criada_passa` | base ausente | passou; o R14' fica no corte dele |
| L11 encolher até `[]` passa | `test_e3_lista_que_diminui_passa` | drenagem | passou |

Os 12 passam na cópia (`python3 -m unittest -v tests.test_catraca.ListaFechadaSoDiminui`: `Ran 12 tests ... OK`). Cada caso L1 a L11 tem teste e cada teste responde a um caso.

## Vermelho antes do verde
Comando: `bin/forge-testes --vermelho 1d6dff5bb --modulos test_catraca`. Fecho da saída:
```
contagem: não prova (passa na base)=541; prova (API ausente)=4; prova (asserção)=8
```
Provam 12 testes (4 por API ausente, 8 por asserção): o número dos 12 `test_e3_*`. Os 541 que passam na base são os já existentes do módulo.

## Mutantes
`bin/forge-mutante` com as duas specs `tests/mutantes/v049-g2-r11-lista-so-diminui.json` e `-2.json`, no `93ee1073` (11 mutantes), saída 0, todos morreram, sem sobrevivente. Guardas mortas em `tests/catraca.py`: 1355 (arquivo ausente), 1357 (modo 100644), 1360 (falha do `cat-file`), 1363 (forma, 2 mutantes), 1373 (a leitura é da base e não do head), 1374 (base ausente passa) e 1377 (`<=` trocado por `>=` nos dois lados, e `lm`/`lh` ausentes, 4 mutantes). Três deles morreram por erro do teste com o controle verde, que vale como morte.

`bin/forge-mutante --cobertura --base 1d6dff5bb` (base=1d6dff5bb51535b5c3d8b6b6072256ca4ebbad35, rev=93ee1073bc3c4d2b93706b42eae845e55aae9b51) lista todas as condições mudadas (1355, 1357, 1360, 1363, 1374, 1377) como `coberta`; nenhuma sem mutante. Os mutantes mínimos do modelo de ameaças (seção 6) estão incluídos: leitura em `HEAD` no lugar da base, `⊆` por `⊇`, modo `100755`.

## Bordas e limites
- Falha do git na leitura (`ErroDeGit`) falha fechada; a regra é lista positiva (AR-3, AR-15) e o `NAO_LIBERAVEL` vale para rótulo e dispensa (`test_e3_rotulo_nao_cala`).
- Janela de carga: não é teste de velocidade nem E2E; sem efeito no veredito. Sem interface: acessibilidade não se aplica.
- Fora desta regra, registrado no modelo de ameaças: o R14' (números de PR válidos na criação) e o detector em `push` na `develop` (cartão do devops).
