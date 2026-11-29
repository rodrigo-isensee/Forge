---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-contador-develop-atual
commit: 4ef246e06962dac3df8757fde7c80033cb5f41ef
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-28
---
# QA: contador pela develop do GitHub, delta da volta 1 (c82fac2c..4ef246e0)

Domínio do QA aprovado no head 4ef246e0. Meu A1 da rodada anterior (corte de 160 sem teste) está resolvido; nenhum achado novo.
- ci: 4ef246e06962dac3df8757fde7c80033cb5f41ef verde

## Resolução do achado anterior
- A1 (corte 160): `Contador.test_motivo_longo_do_fetch_chega_ate_o_passe_ref` falha com `[:120]` (M14 morreu).

## Critério → teste → resultado
| Obrigação do delta | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 do review: remoto bare do teste sem manutenção | DevelopDoOrigin.setUp (`remoto_sem_manutencao`) | n/a | suíte dos dois módulos: 61 testes, OK |
| A1 da segurança S1: só a linha refs/heads/develop exata vale | test_ramo_que_termina_em_refs_heads_develop_nao_e_a_develop | isca `a/refs/heads/develop` listada antes (cauda) | passou; M12 morreu |
| S2: sem a linha exata, rc 2 sem número | test_so_a_isca_sem_a_develop_e_erro_claro | origin só com a isca | passou; M13 morreu |
| A2 review/A1 QA: corte do motivo em 160 | Contador.test_motivo_longo_do_fetch_chega_ate_o_passe_ref | motivo > 120 | passou; M14 morreu |
| A3 review: docstring e índice | leitura do diff (docstring diz que lê a rede e pode buscar; indice-forge.md com a mesma linha) | n/a | conferido |

## Cenários e resultado real
- `python3 -m unittest tests.test_forge_contador tests.test_forge_status_estado`: 61 testes, OK.
- `bin/forge-testes --vermelho c82fac2c --modulos test_forge_contador,test_forge_status_estado`: contagem: não prova (passa na base)=59; prova (asserção)=2 (S1 e S2 caem na base; o teste do corte de 160 passa na base porque o corte já estava lá, e é provado por M14, que o derruba com [:120]).
- `bin/forge-mutante tests/mutantes/v048-contador-develop-atual-2.json --base c82fac2c`: `base=c82fac2c2cfc mb=c82fac2c2cfc rev=4ef246e06962`; M9 a M14 todos `morreu`.
- `bin/forge-mutante` das duas specs, `--processos 3`: `rev=4ef246e06962`; M1 a M14 todos `morreu` (14 de 14).
- Sem E2E nem acessibilidade: ferramenta de linha de comando.
