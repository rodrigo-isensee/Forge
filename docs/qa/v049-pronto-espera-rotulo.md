---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-pronto-espera-rotulo
commit: ecad8fd06a7ccf1d5e257f0ecc18ae06797867ef
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-20
---
# QA: v049 (PR 1612, E1.3030)

Escopo testado: diff `9fc80bf2d..ecad8fd06` (`bin/forge_pronto.py`, `tests/test_forge_pronto.py`, a spec nova de mutantes, o realinhamento de 3 specs `v0481-d2-resto*`, o fragmento do changelog). Sem especificação de UX nem contrato de API: a obrigação é a regra CI-PRONTO-ESPERA-ROTULO da E1.3026 (o passo `testes` que sai 3 espera o rótulo do dono; o pronto sai 3, nunca 0).

- ci: ecad8fd06a7ccf1d5e257f0ecc18ae06797867ef verde

CI lido com `gh pr checks 1612` e `gh run list`: no `ecad8fd0` os runs CI, Catraca e Obsoletas concluíram `success`; no head atual (`528f17b2`, só commits de parecer) 26 checks `pass`, 5 `skipping` e só `bateria (espera parecer)` pendente, que é a espera deste parecer.

## Achados
- A1 (recomendado) bin/forge-check:1326 · docstring de `cmd_pronto` ("Saída 0 ou 1; 2") não cita a saída 3; já registrado no review (A1 dele), cartão depois do merge, sem duplicar.
- A2 (recomendado) tests/test_forge_pronto.py:333 · `prova_do_pronto` com o pronto em rc 3 não tem teste; provei à mão que segue reprovando (pendente D2 vermelho, rc 3). Teste de 1 caso no cartão do A1.

## Afrouxamento
Não há afrouxamento real. A saída 3 continua diferente de 0: o `prova_do_pronto` (D2) a trata como vermelho, a espera perde para reprovada (1) e para não verificável (2), e outro passo que sai 3 segue reprovando. Muda o rótulo e o código de saída (1 para 3) só no caso em que a catraca pede o rótulo do dono, que o dono aplica no PR.

## Critério → teste → resultado
| Critério (regra) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CI-PRONTO-ESPERA-ROTULO: `testes` rc 3 mostra espera e o pronto sai 3, sem "reprovado" nem "tudo passou" | `Agregador.test_testes_que_saem_3_esperam_o_rotulo_e_o_pronto_sai_3` | rc 3 exato; arquivo protegido no stderr (I-158) | passou; vermelho na base |
| `testes` rc 1 segue reprovando | `Agregador.test_testes_que_saem_1_seguem_reprovando` | rc 1 (vizinho de 3) | passou (guarda de não regressão, passa na base) |
| só o passo `testes` espera; outro passo rc 3 reprova | `Agregador.test_outro_passo_que_sai_3_segue_reprovando` | nome do passo | passou (guarda de não regressão) |
| reprovada e não verificável vencem a espera | `Agregador.test_reprovada_e_nao_verificavel_vencem_a_espera` | precedência 1 > 2 > 3 | passou; vermelho na base |
| espera nunca vira 0 | mesmo teste da 1.ª linha (rc 3 afirmado) | n/a | passou |
| borda extra (minha, fora dos testes do autor): `testes` rc 4, 255 e morto por sinal | script avulso, copia em `$TMPDIR` | rc fora de {0,2,3} | rc 1 nos três: reprova |
| borda extra: espera com corpo do PR não verificável (gh em erro) | script avulso | espera x não verificável | rc 2 (não verificável vence), como a docstring diz |
| borda extra: consumidor D2 com o pronto em rc 3 | script avulso sobre `prova_do_pronto` | rc 3 não vira prova | `pendente: D2 vermelho ... rc 3` (reprova) |

## Cenários e resultado real
Vermelho antes do verde (`bin/forge-testes --vermelho 9fc80bf2d5c94a2abbbe8d1143a93349658169c3 --modulos tests.test_forge_pronto`, rc 0):
```
vermelho: base=9fc80bf2d5c9 head=ecad8fd06a7c módulos=test_forge_pronto (restrito por --modulos)
tests.test_forge_pronto.Agregador.test_reprovada_e_nao_verificavel_vencem_a_espera · H=ok · B=falha · prova (asserção)
tests.test_forge_pronto.Agregador.test_testes_que_saem_3_esperam_o_rotulo_e_o_pronto_sai_3 · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=45; prova (asserção)=2
```
Os outros 2 testes novos são guardas de não regressão (descrevem o que a base já fazia e a mudança não pode quebrar); a saída 0 do `--vermelho` vale: nenhum cai no head.

Mutantes (a spec `tests/mutantes/v049-pronto-espera-rotulo.json`, 8 mutantes, um por linha de guarda mudada; `bin/forge-mutante --cobertura --base 9fc80bf2d` lista as 5 linhas de guarda (97, 99, 103, 117, 118) como cobertas pela spec). O `bin/forge-mutante` recusou rodar duas vezes por carga da máquina acima do teto (rc 2, nada executado); rodei então os 8 à mão, cada um numa cópia em `$TMPDIR` com o teste declarado: 8 de 8 morreram, e o controle (módulo inteiro sem mutante) saiu `OK`. É evidência manual, não a saída do `forge-mutante`; o job `mutação (specs do diff)` do CI passou para esta spec e para as 3 `v0481-d2-resto*` realinhadas (as âncoras `de` achadas 1 vez cada no código novo, 23 de 23).

Janela de carga (cgroup, `cpu.stat`; sem `cpu.pressure` no kernel): início usage_usec 137725308918, nr_throttled 243040, throttled_usec 25355456631; fim usage_usec 141614710196, nr_throttled 252060, throttled_usec 26244059253. Os testes tocados são unitários e deterministas (sem tempo nem rede), então a carga não os afeta; ela só atrasou o `forge-mutante`.

Suíte inteira: não rerrodada aqui; vale o check-run do CI do mesmo sha (acima). Acessibilidade e E2E: não se aplicam (ferramenta de linha de comando, sem tela).
