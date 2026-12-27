---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-forge-init-destino
commit: a8960524f964bcb97091c73d8160e8cdd93d1fd8
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-27
---
# QA: v049-forge-init-destino (E1.4075, PR 1828)

- ci: a8960524f964bcb97091c73d8160e8cdd93d1fd8 verde

`gh pr checks 1828` no head: tudo `pass`, fora os `skipping` de push na develop e a `bateria (espera parecer)` pendente.

Volta sobre `9f307710a65747d867d50de5d87aed36a0599924`: teste, spec de mutantes e changelog (`forge-check parecer delta`); o `bin/forge-init` não mudou.

O primeiro achado da rodada anterior está fechado: há teste e mutante para a linha que faltava. O segundo foi cortado desta entrega e vai à segunda parte do cartão.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Cada linha de guarda com teste e mutante que morre | `test_link_numa_subpasta_do_repositorio_aberta_por_atalho_e_recusado`; mutantes de `tests/mutantes/v049-forge-init-destino-2.json` | procura do repositório pelo caminho real; subida por todas as pastas | passou |
| Recusa antes de gravar, código 2 | `tests/test_forge_init_destino.py` | link no destino e no settings local | passou |
| Instalação comum segue igual | `tests/test_forge_init_destino.py`; comparação da rodada anterior, com o mesmo `bin/forge-init` | projeto comum, subpasta, atalho fora de repositório | passou |
| Changelog diz o que o código faz | `test_hook_ativo_por_link_continua_ligado` | hook ativo que é link | passou |

## Provas
Em cópias descartáveis, com HOME falso.

- Teste novo sem o `-P` da linha 52: `Ran 1 test`, `FAILED (failures=1)`, `AssertionError: 0 != 2`. Com o `-P`: `Ran 1 test`, `OK`.
- Módulo inteiro: com o `-P`, `Ran 8 tests`, `OK`; sem ele, `Ran 8 tests`, `FAILED (failures=1)`.
- Vermelho (`bin/forge-testes --vermelho 91917c8cd01416cb86b49a5623bd14e5f0d0a895 --modulos test_forge_init_destino`):
  `vermelho: base=91917c8cd014 head=a8960524f964 módulos=test_forge_init_destino (restrito por --modulos)`;
  `test_link_numa_subpasta_do_repositorio_aberta_por_atalho_e_recusado · H=ok · B=falha · prova (asserção)`;
  `contagem: não prova (passa na base)=4; prova (asserção)=3; prova (exceção)=1`.
- Mutantes, no CI do PR sobre este head (run 52051209839): todos os das duas specs de `tests/mutantes/` deste pedido `morreu` (um deles por erro do teste).
- `bin/forge-mutante --cobertura --base 91917c8c…`: linhas 52, 53, 54, 60, 64, 214, 215, 216 e 328 `coberta`.
