---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-pareia-por-posicao
commit: 783d3c349f0d791261a010c750ebebb49963caa2
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-07
---
# QA: v049-mutante-pareia-por-posicao (PR 1297, E1.839), head 783d3c34

- ci: 783d3c349f0d791261a010c750ebebb49963caa2 verde

Escopo: diff `399f3d81..783d3c34` (`bin/forge-mutante`: `parecidas` passa a contar, `descontar_editadas` pareia a velha com a nova de mais nomes em comum; 6 testes na classe `Cobertura`; spec `v049-mutante-pareia-por-posicao.json`; specs 7 e 9 ajustadas). A suíte inteira não foi rodada aqui: vale o CI do head.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| a editada pareia com a nova que a substitui, não por ordem (cartão) | `test_nova_sem_relacao_antes_da_editada_no_mesmo_hunk_nao_deixa_a_velha_apagada` | nova sem relação antes da editada | passou; vermelho na base |
| par de mais nomes em comum primeiro | `test_a_velha_pareia_primeiro_com_a_nova_mais_parecida_em_ordem_trocada` | ordem trocada | passou; vermelho na base |
| nova sem relação deixa a velha apagada | `test_nova_sem_relacao_deixa_a_velha_apagada` | zero nomes em comum | passou; guarda de regressão |
| cópias idênticas da velha não descontam abaixo de zero | `test_velhas_identicas_repetidas_nao_descontam_a_falta_duas_vezes` | cópias idênticas | passou; guarda (PP3) |
| cada velha pareia uma nova só | `test_cada_velha_pareia_com_uma_nova_so_e_a_outra_copia_apagada_segue_apagada` | duas cópias, uma nova a menos | passou; guarda (PP1, M47) |
| cada nova pareia uma velha só | `test_cada_nova_pareia_com_uma_velha_so` | duas velhas, uma nova | passou; guarda (PP2) |
| editada sozinha segue coberta | testes existentes da classe `Cobertura` (editada, reformatada) | hunk de um par | passou no CI |

## Vermelho antes do verde
`bin/forge-testes --vermelho 399f3d816b5861d63f280a956935f9a6ff335ad4 --modulos tests.test_forge_mutante`, rc 0:
```
vermelho: base=399f3d816b58 head=783d3c349f0d módulos=test_forge_mutante (restrito por --modulos)
revertidos à base: bin/forge-mutante, changelog.d/v049-mutante-pareia-por-posicao.md
tests.test_forge_mutante.Cobertura.test_a_velha_pareia_primeiro_com_a_nova_mais_parecida_em_ordem_trocada · H=ok · B=falha · prova (asserção)
tests.test_forge_mutante.Cobertura.test_nova_sem_relacao_antes_da_editada_no_mesmo_hunk_nao_deixa_a_velha_apagada · H=ok · B=falha · prova (asserção)
tests.test_forge_mutante.ConferirTodas.test_toda_spec_do_forge_confere_com_a_fonte_fora_as_pendentes · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=176; prova (asserção)=3
```
Os outros 4 testes novos passam na base (cobrem a pareagem um a um e a falta, que a ordem antiga já respeitava): guardas de regressão, mortos pelos mutantes abaixo. Nenhum teste cai no HEAD.

## Mutantes
`bin/forge-mutante tests/mutantes/v049-mutante-pareia-por-posicao.json`:
```
PP1 · morreu · bin/forge-mutante:727
PP2 · morreu · bin/forge-mutante:727
PP3 · morreu · bin/forge-mutante:727
PP4 · morreu · bin/forge-mutante:723
```
Mais M35 (spec 6, linha 728), M47 (spec 7, linha 751) e M63 (spec 9, linha 727), cada um com `--ids`: `morreu`. Zero sobreviventes.
`bin/forge-mutante --cobertura --base 399f3d816b5861d63f280a956935f9a6ff335ad4`: sem guarda descoberta (727 coberta por M63, PP1 a PP3; 751 por M47; a isenta de 739(base) tem motivo e a guarda foi para `descontar_editadas`). A linha 723 (chave de ordenação) não é condição e tem o PP4.

## Bordas
Nova antes da editada, ordem trocada, nova sem relação, cópias idênticas e a editada sozinha estão nos testes acima; o PR não mexe em pergunta respondida, etapa ou subetapa (fora do código tocado).

## CI
`gh pr checks 1297`: todos os checks do head 783d3c34 verdes (suíte partes 1 a 10, bateria passos, pareceres, python 3.14, instalação, catraca, teto de pulados, árvore provada); `skipping` são de push na develop; `bateria (espera parecer)` pendente só por este parecer.
