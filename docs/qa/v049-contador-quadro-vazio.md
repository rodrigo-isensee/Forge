---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-contador-quadro-vazio
commit: 78cf2331a8029095198e7aa21e93bffbc608e1be
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049 contador com quadro vazio (E1.295, PR 1196)

Diff testado: `hooks/recibo.py`, `tests/test_hook_recibo.py`, spec de mutantes, fragmento do changelog. Ordem do dono: só o módulo afetado e só os mutantes declarados; a suíte inteira fica no CI.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Quadro com 0 abertos não dita o P | `test_quadro_sem_cartoes_nao_impoe_o_para_fazer` (P=0 e P=59) | vazio (0 abertos) | passou |
| Sem cartões, versão e forma seguem impostas | `test_quadro_sem_cartoes_ainda_impoe_a_versao_e_a_forma` (versão errada, P não numérico, sem linha) | forma da linha | passou |
| Último quadro lido vale (vazio depois do bom) | `test_quadro_sem_cartoes_depois_do_bom_tambem_nao_impoe` | ordem das leituras | passou |
| Quadro com cartões segue exigindo o P | `test_vale_a_ultima_saida_do_contador_da_rodada` e `test_quadro_sem_pronto_para_fazer_conta_zero` (existentes, passam no head) | 72 abertos, P exato | passou |

## Provas
- Vermelho antes do verde (`bin/forge-testes --vermelho b37f63f --modulos test_hook_recibo`, rc=0): `vermelho: base=b37f63f199e6 head=78cf2331a802 módulos=test_hook_recibo`; revertidos à base: `changelog.d/v049-contador-quadro-vazio.md, hooks/recibo.py`; `contagem: não prova (passa na base)=36; prova (asserção)=3` (os 3 testes novos: H=ok, B=falha).
- Mutantes (`bin/forge-mutante tests/mutantes/v049-contador-quadro-vazio.json`, rc=0): `M1 · morreu · hooks/recibo.py:83`, `M2 · morreu · hooks/recibo.py:103`, `M3 · morreu · hooks/recibo.py:104`.
- Cobertura (`--cobertura --base b37f63f`): `coberta · hooks/recibo.py:83 · M1` e `coberta · hooks/recibo.py:103 · M2, M3`; nenhuma condição mudada sem mutante.
- ci: 78cf2331a8029095198e7aa21e93bffbc608e1be verde
- suíte: 78cf2331a8029095198e7aa21e93bffbc608e1be rc=0 módulos=test_hook_recibo
- `gh pr checks 1196` no head: suíte (10 partes), instalação, catraca (conferência) e teto de pulados verdes; só `bateria (espera parecer)` pendente, que depende deste parecer.

## Cenários e resultado real
Passou o caminho feliz (quadro vazio aceita qualquer P numérico), as bordas (versão errada, P não numérico, fala sem linha: voltam pedindo `P (o quadro lido não tem cartões)`) e a regressão (quadro com cartões exige o P exato). Sem tela nem API: acessibilidade e permissões não se aplicam.
