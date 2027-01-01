---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-entrega-check-homonimo
commit: 9914c9ab48867217a6b628f3f2b9cfbeac3cf711
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2027-01-01
---
# QA: v052 E900.1684 (PR 2084)

Aprovado. A conferência da entrega passa a contar o check homônimo de outro workflow, e o teste instável que deixava o CI vermelho no head anterior está consertado.

- ci: 9914c9ab48867217a6b628f3f2b9cfbeac3cf711 verde
<!-- Estavam pendentes só o que espera o parecer ou o rótulo: `bateria (pareceres)`, os dois status de espera e o status `pareceres`, que pedia o parecer de QA. -->

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Check de outro workflow, com cada nome não contado, vermelho ou pendente, segura a entrega | test_homonimo_de_outro_workflow_segura_a_entrega | cada nome, workflow diferente do da fábrica, fail e pending | passou |
| Workflow não lido segura | test_homonimo_de_workflow_nao_lido_segura_a_entrega | ausente, nulo, lista | passou |
| Check da fábrica segue fora da conta | test_o_check_da_fabrica_segue_fora_da_conta | cada par, fail e pending | passou |
| Homônimo verde ou pulado não segura | test_homonimo_verde_ou_pulado_nao_segura | pass e skipping | passou |
| A mensagem diz qual check segura | asserção de `workflow/nome (estado)` | n/a | passou |
| O merge não muda | test_o_merge_segue_contando_o_check_da_fabrica e a sonda sintética | sem `fora` | 0 diferenças |
| Nada que a base recusa passa a ser aceito | sonda sintética base x head | com e sem `fora`, com e sem exigidos, workflow nulo, bucket nulo | 1344 comparações, 0 afrouxou |
| PR real segue com a mesma resposta | sonda base x head em PRs reais | o 2084 e os PRs 2072 a 2083 | 13 lidos, iguais |
| O teste instável passa com a pasta fixada em `d2` | tests.test_pre_envio_brief com o sorteio fixado | pasta do teste com `-d2` no nome | 43 testes, 0 falhas |

## Cenários e resultado real
- `python3 -m unittest tests.test_entrega_check_homonimo tests.test_pre_envio_brief tests.test_catraca.FiltrosSobreFixtures`: 53 testes, OK, nenhum pulado.
- Teste instável: no head ceded99737e9 o log da parte 3/10 mostra a falha de `test_pasta_temporaria_com_d2_no_nome_nao_reprova_e_a_opcao_reprova`. Com o sorteio da pasta fixado em `d2`, os 43 testes do módulo passam; com a conferência antiga no lugar da nova, caem 2 (esse e o teste novo da pasta do próprio teste). A opção `-d2` no texto do brief segue reprovando.
- Do head ceded99737e9 ao 9914c9ab488 mudaram só `tests/test_pre_envio_brief.py` e a docstring de um teste em `tests/test_catraca.py`.
- `afrouxamento real:` não. Nenhum teste removido nem pulado no diff; a asserção invertida em `tests/test_catraca.py` passa a exigir a reprovação; a troca em `conferir_sem_d2` tira do texto conferido só o caminho da pasta do próprio teste.
- Mutação: check `mutação (specs do diff)` verde no head, 6 mutantes de `tests/mutantes/v052-entrega-check-homonimo.json`, os 6 mortos (log do job). `bin/forge-mutante --cobertura --base 404b935623a3fad5ce39f5243adba62f98c0c325`: a condição de `bin/forge-check:1870` coberta, um mutante por operando.
- Vermelho (`bin/forge-testes --vermelho 404b935623a3fad5ce39f5243adba62f98c0c325 --modulos test_entrega_check_homonimo`, rc=0, em cópia limpa no head):

```
vermelho: base=404b935623a3 head=9914c9ab4886 módulos=test_entrega_check_homonimo (restrito por --modulos)
revertidos à base: bin/forge-check, changelog.d/v052-entrega-check-homonimo.md
test_cada_nome_tem_um_par_e_o_workflow_existe · H=ok · B=erro · prova (API ausente)
test_homonimo_de_outro_workflow_segura_a_entrega · H=ok · B=falha · prova (asserção)
test_homonimo_de_workflow_nao_lido_segura_a_entrega · H=ok · B=falha · prova (asserção)
test_homonimo_verde_ou_pulado_nao_segura · H=ok · B=falha · prova (asserção)
test_o_check_da_fabrica_segue_fora_da_conta · H=ok · B=ok · não prova (passa na base)
test_o_merge_segue_contando_o_check_da_fabrica · H=ok · B=ok · não prova (passa na base)
```

Os dois que passam na base guardam o que não podia mudar.

- Acessibilidade e permissões de usuário: não se aplicam (ferramenta de linha de comando).
