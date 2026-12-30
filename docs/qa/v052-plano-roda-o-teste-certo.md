---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-plano-roda-o-teste-certo
commit: 395a35d81fde0cde82c42b9b9032413a4a5dd041
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-30
---
# QA: v052, o plano de testes roda o teste certo (PR 2008)

Quem pede os testes de um arquivo recebe o teste que guarda a regra dele, e nenhum teste que o plano já levava saiu, na amostra abaixo.

- ci: 395a35d81fde0cde82c42b9b9032413a4a5dd041 verde

afrouxamento real: não. O diff só acrescenta teste ao plano; o plano do diff dos dois arquivos sem regra segue na suíte completa; os dois mutantes realinhados de `tests/mutantes/v049-afetados-varreduras.json` guardam o mesmo de antes.

## Plano
- Escopo: os cinco casos do PR, arquivos comuns e o tempo a mais no envio. Sem especificação de UX nem contrato de API; o critério é o objetivo do pedido.
- Caminho feliz: develop e head lado a lado, só a listagem do plano (`--listar`, com e sem `--afetados`), sem rodar os testes listados.
- Bordas: teste em subpasta; arquivo que altera o mapa; diff com vários arquivos; par com o `bin/forge-fechar` perto do limite local.
- Erros e permissões: não se aplica (o diff não muda entrada de erro nem permissão). Acessibilidade: não há tela.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 spec de mutante leva o teste do id único | `test_spec_de_mutante_leva_o_teste_do_id_unico`; listagem | spec já existente na base | passou (549 para 553 testes) |
| CA-2 lista de pendentes leva quem a lê | `test_lista_de_pendentes_pedida_leva_quem_a_le`; listagem | arquivo sem regra | passou (nenhum para 387 testes) |
| CA-3 placar leva os testes dele | `test_placar_leva_os_testes_dele_no_pedido_e_no_corte`; listagem | corte do plano grande | passou (envio de 86 para 443) |
| CA-4 `forge-fechar` leva a trava por PR e a conferência das specs | `test_fechar_leva_a_trava_por_pr_e_a_conferencia_das_specs`; listagem | limite local | passou (envio de 1045 para 1076) |
| CA-5 teste em subpasta leva as varreduras | `test_teste_de_subpasta_leva_as_varreduras`; listagem | subpasta de `tests/` | passou (envio de 69 para 104) |
| CA-6 nada que já vinha sai do plano | listagem base contra head; `test_diff_do_arquivo_sem_regra_segue_na_suite_completa` | plano sem o COBRE e corte | passou |

## Cenários e resultado real

### Develop e head lado a lado
Base `1e35fd51`, extraída com `git archive`; head `395a35d8`.

- Listagem pelo `forge-testes --listar` (pedido e `--afetados`), 16 arquivos: os cinco casos e `bin/forge-check`, `bin/forge-testes`, `hooks/_comum.py`, `bin/forge-sugerir`, `agents/jarvis.md`, `README.md`, `docs/regras/R-QA.md`, `tests/test_forge.py`, `tests/config.json`, `.githooks/pre-push` e o fragmento. Nos arquivos comuns o plano é igual ou ganha só o teste novo ou o do id único.
- Onde uma classe some da listagem, o módulo inteiro dela entrou (a spec nova do PR, que não existe na base).
- Envio pelas funções do plano (réplica do trecho `--afetados`, conferida contra a listagem nos 16 arquivos, sem divergência): os arquivos de cada um dos últimos 400 commits sem merge da develop, mais 33 pares com o `bin/forge-fechar` ou uma spec. Teste perdido: 0.

### Tempo a mais no envio
Pelos pesos de `tests/pesos-d4.json` (soma em série; classe sem peso próprio entra pela proporção de testes, e é estimativa).

| Caso | Testes (base para head) | Pesos (base para head) |
|---|---|---|
| `scripts/placar-mutacao.py` | 86 para 443 | 108 s para 194 s |
| `bin/forge-fechar` | 1045 para 1076 | 1252 s para 1277 s |
| teste em subpasta | 69 para 104 | 9 s para 40 s |
| spec de mutante já existente | 549 para 553 | menos de 1 s |

- Nos 400 commits: 138502 s para 138932 s (+0,3%); 20 commits passam de 1 s a mais; nenhum passa de 30 s; o maior é +22 s.
- A conferência das specs não tem peso separado: a proporção a subestima. O PR informa 62 s com carga 34; não foi medido de novo aqui.
- Cabe no uso diário: o acréscimo se concentra em quem mexe no `bin/forge-fechar` ou no placar.

### Vermelho antes do verde
`bin/forge-testes --vermelho 1e35fd51d9096a63cf286065063f620a17d57b18 --modulos test_plano_roda_o_teste_certo`, saída 0:

```
vermelho: base=1e35fd51d909 head=395a35d81fde módulos=test_plano_roda_o_teste_certo (restrito por --modulos)
revertidos à base: bin/forge-testes, changelog.d/v052-plano-roda-o-teste-certo.md
mantidos no HEAD: tests/mutantes/v049-afetados-varreduras.json, tests/mutantes/v052-plano-roda-o-teste-certo.json, tests/test_plano_roda_o_teste_certo.py
contagem: não prova (passa na base)=3; prova (asserção)=5
```

Os 3 que passam na base guardam o que não pode mudar. Os 8 passam no head.

### Mutação
- `bin/forge-mutante --cobertura --base 1e35fd51d9096a63cf286065063f620a17d57b18`: as três condições Python mudadas saem como `coberta`; as demais linhas de guarda do diff têm mutante nas duas specs.
- A rodada de mutantes não foi feita nesta máquina (carga); vale a do CI do mesmo sha: os dois jobs `mutação (specs do diff)` verdes. O log não estava disponível (run em curso) e a saída não foi colada.

### CI
`gh pr checks 2008` no `395a35d8`, antes dos pareceres dos outros portões: suíte nas 10 partes, teto de pulados, instalação, mutação e catraca verdes; pendente só a espera do parecer.
