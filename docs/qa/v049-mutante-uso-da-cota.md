---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-uso-da-cota
commit: 23684984a9247b38fba238fccde1e341171e4273
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-13
---
# QA: v049 (uso da cota de CPU do cgroup, PR 1436), revalidação

Etapa E1.1881, head 23684984, delta 7e965404..23684984 (`bin/forge_apoio_testes.py`, `tests/test_mutante_uso_da_cota.py`, `tests/mutantes/v049-mutante-uso-da-cota-4.json`). Depois de 23684984 só entrou o commit de parecer de segurança (1968a726, só `docs/security/`). A rodada anterior (3552beee, aprovada, 22 mutantes) segue valendo fora do delta.

- ci: 23684984a9247b38fba238fccde1e341171e4273 verde

Contagem por severidade: 0 críticos, 0 altos, 0 médios, 0 baixos.

## Achados

## Critério → teste → resultado
| Obrigação (E1.1864) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| S1: período enorme (razão 0.0) dá `None` nas duas funções, sem dividir por zero depois | `test_periodo_enorme_da_none` | período de 401 dígitos | passou |
| S2: cota fora da faixa do float dá `None` nas duas funções, sem exceção | `test_cota_enorme_da_none_nas_duas_funcoes` | cota de 401 dígitos | passou |
| S3: contador `usage_usec` fora da faixa do float dá `None`, sem exceção | `test_usage_enorme_da_none` | contador de 401 dígitos | passou |

## Provas
- Vermelho antes do verde (`bin/forge-testes --vermelho 7e965404 --modulos tests.test_mutante_uso_da_cota`, rodado por mim): `contagem: não prova (passa na base)=22; prova (asserção)=3`. Os 3 testes novos (`test_periodo_enorme_da_none`, `test_usage_enorme_da_none` e `test_cota_enorme_da_none_nas_duas_funcoes`) caem na base (H=ok, B=falha); os 22 que passam na base são os da rodada anterior, não novos.
- Mutação do delta (`bin/forge-mutante tests/mutantes/v049-mutante-uso-da-cota-4.json --base 7e965404`, rc=0): `base=7e965404d59954abb4940218188acff5fcc809c9 mb=7e965404d59954abb4940218188acff5fcc809c9 rev=1968a7267a88`; UDC-M23, M24, M25, M26 e M27 `morreu`; nenhum sobrevivente, nenhum sem veredito. Um mutante por guarda nova (except de `_cota_em_cpus` e seu retorno, filtro `razao != 0`, except da divisão final e seu retorno).
- CI do head: check-runs de 23684984 lidos por `gh api .../commits/23684984.../check-runs`: suíte python 3.12 partes 1 a 10, `bateria (passos)`, `bateria (pareceres)`, `bateria (python 3.14)`, `bateria (verificações longas)`, `bateria (suíte verde, falta parecer)`, `catraca`, `catraca (conferência)`, `instalação (python 3.14)`, `teto de pulados`, `árvore já provada na develop`, `cancela runs obsoletos do PR`: todos `success`; o resto `skipped`.
- Janela de carga (rodada do mutante): `load1/nproc 0.00` (teto 0.75), 10,6 GB livres no início; sem recusa por carga.
- Sem linha de suíte local, por decisão do dono de 13/12: a prova completa é o CI.
- Acessibilidade e E2E: não se aplicam (função sem chamador, sem tela).
- Oráculo: o pedido não é de guarda com gatilho de oráculo; sem `oraculo:`.
