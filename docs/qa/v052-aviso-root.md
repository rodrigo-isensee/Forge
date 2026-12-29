---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-aviso-root
commit: ba92d1f50def38d397cd3e8e4b9d310ac831120b
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: v052 (E900.876, PR 1976)

Aprovado, sem achados. O aviso de root aparece uma vez no stderr em `--texto`, `--versoes` e `--vermelho`; stdout e código de saída são os mesmos para root e para usuário comum.

- ci: ba92d1f50def38d397cd3e8e4b9d310ac831120b verde

Lido pelos check-runs do próprio sha (o head do PR já é o do parecer de review): suíte, instalação, verificações longas, mutação das specs do diff e catraca com sucesso; os jobs de push na develop e a cobertura informativa, pulados.

afrouxamento real: não. O diff acrescenta três chamadas a um aviso e não muda guarda, veredito, plano nem código de saída; no arquivo de teste, a preparação comum foi para uma classe base e os casos anteriores continuam.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Aviso nos três modos, uma vez, no stderr | CT-01 e `test_cada_modo_avisa_uma_vez_e_so_no_stderr` | uid 0 contra uid comum | passou |
| stdout e código iguais nos dois uid | CT-01 e CT-02 | teste verde (0) e teste vermelho (1) | passou |
| `--listar` e recusas sem aviso | CT-04, `test_listar_nao_roda_teste_e_nao_avisa` e `test_vermelho_recusado_antes_de_rodar_nao_avisa` | saída 2 antes de rodar | passou |
| Sem teste a rodar, sem aviso | CT-05 e `test_sem_teste_a_rodar_nao_avisa` | `--versoes` sem teste afetado | passou |
| No CI, sem aviso | CT-03 | `CI` e `GITHUB_ACTIONS` | passou |

## Cenários e resultado real
Rodados como root (uid 0) e, pela troca de uid do próprio teste, como usuário comum (1000), num repositório descartável montado pela preparação do teste. Acessibilidade: n/a (sem tela). O stdout foi comparado com o tempo em segundos normalizado.

- CT-01, teste verde nos três modos: código 0 nos dois; 1 aviso no stderr como root, 0 como comum; stdout igual e sem o aviso.
- CT-02, teste vermelho nos três modos: código 1 nos dois; mesmo resultado de avisos e de stdout.
- CT-03, com `CI` ou `GITHUB_ACTIONS`: nenhum aviso nos três modos; código 0.
- CT-04, `--listar` (0) e recusas (2): `--texto` ou `--versoes` combinados, base ilegível, árvore suja, módulo ausente e configuração sem versão de Python. Nenhum aviso.
- CT-05, `--versoes` sem teste afetado e sem o intérprete: código 1 nos dois, sem aviso.
- Quem lê por máquina: o `bin/forge_pronto.py` chama o `--texto`, decide pelo código de saída e junta stdout e stderr só para mostrar; o aviso não altera a decisão.
- Pela leitura do código, `--versoes` com teste afetado e sem intérprete avisa sem rodar teste; o código continua 1 e a falta tem aviso próprio. Não é recusa nem falha de critério.

Testes: `python3 -m unittest tests.test_forge_testes_aviso_root tests.test_forge_testes_vermelho_k`, 26 testes, OK. A suíte e a mutação são as do CI.

Mutantes: `bin/forge-mutante --cobertura` sobre a base acusa a única condição mudada (`bin/forge-testes:1735`) como coberta em `tests/mutantes/v052-aviso-root.json`; a morte dos mutantes é a do job de mutação do CI.

Vermelho antes do verde (o head abaixo é o do parecer de review, com o mesmo código; os 8 que passam na base guardam o que já não avisava ou já avisava):

```
vermelho: base=0f2beb15329f head=4a9d355237b3 módulos=test_forge_testes_aviso_root (restrito por --modulos)
revertidos à base: bin/forge-testes, changelog.d/v052-aviso-root.md, docs/reviews/v052-aviso-root.md
mantidos no HEAD: tests/mutantes/v052-aviso-root.json, tests/test_forge_testes_aviso_root.py
tests.test_forge_testes_aviso_root.AvisoNosOutrosModos.test_cada_modo_avisa_uma_vez_e_so_no_stderr · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=8; prova (asserção)=1
```
