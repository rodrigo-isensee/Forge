---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-verde-obrigatorio-ausente
commit: 3fe1081142bd36237c9db83a85c2c6d3c9677858
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049 verde-obrigatorio-ausente (PR 1189, E1.243)

- ci: 3fe1081142bd36237c9db83a85c2c6d3c9677858 verde via 389402e8cdb8a56504c9be9944185f5dce257d4d

O run do `Revisar-sha` foi substituído pelo do descendente 389402e8, cujo diff é só `docs/security/v049-verde-obrigatorio-ausente.md` (G3.7). `gh pr checks 1189` nesse run: todos `pass` (suíte 1 a 10, instalação, teto de pulados, bateria passos, pareceres e verificações longas); só `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes, os que esperam o parecer e o rótulo.

## Critério → teste → resultado
| Critério (obrigação) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| VERDE-CONTA-OBRIGATORIO-AUSENTE: ruleset 404 ou fora da forma reprova | `test_regras_404_reprova`, `test_regras_fora_da_forma_reprova` | corpo `{}`, `["x"]`, contexto não texto | passou; M2, M3, M4 morreram |
| Regras sem rede reprovam (inclui o piso do Forge verde) | `test_regras_sem_rede_reprova`, `test_no_forge_regras_nao_lidas_reprova_com_o_piso_verde` | None do gh | passou; M4 morreu |
| Proteção sem rede ou fora da forma reprova; `Branch not protected` aprova; outra mensagem só avisa (D-a) | `test_protecao_sem_rede_reprova`, `test_protecao_branch_not_protected_aprova`, `test_protecao_sem_permissao_avisa_e_nao_reprova` | 404 legítimo × token sem admin | passou; M5, M6, M7, M10, M11 morreram |
| Destino fora da forma (`dev#x`, vazio) reprova sem ir à API | `test_destino_fora_do_padrao_nao_vai_a_api` | vazio e caractere fora da lista | passou; M1 morreu |
| Entrega e parecer não escondem a falha (`prova_do_ci`, `ci_verde_no_head`) | `RegrasNaoLidasNaEntregaENoParecer` (2 testes) e o gh falso de `test_selo_e_entrega` | falha sem nome de check | passou; M8, M9 morreram |
| Compatibilidade dos nomes e mocks da base | `test_forge_pronto.ProvaDoCi`, `SuiteNoCmdPr` | n/a | passou no CI |

## Cenários e resultado real
Vermelho antes do verde (`bin/forge-testes --vermelho ad87d62356a07cdbf6b3863e77c5587d5c36e5ed --modulos test_forge_check_pr`, rc=0): os testes novos de regras não lidas saem `H=ok · B=falha · prova (asserção)`; contagem `não prova (passa na base)=74; prova (asserção)=9`. Os 74 são testes antigos do módulo, sem relação com a mudança.

Mutantes (`bin/forge-mutante tests/mutantes/v049-verde-obrigatorio-ausente.json tests/mutantes/v049-verde-obrigatorio-ausente-2.json`, rev=389402e8cdb8, rc=0): M1 a M11 `morreu`. `--cobertura --base ad87d623` (rc=0): nenhuma condição do diff sem mutante declarado (as 8 linhas listadas como `coberta`, todas provadas na rodada acima).

Leitura do diff: `gh_json` devolve o corpo mesmo com saída de erro do gh (404), então o `Branch not protected` real chega como `message` e a branch sem proteção segue aprovando; o gh falso do selo reproduz esse caso (stdout com a mensagem, rc=1). Sem bug achado.

Carga da máquina: esperei até 7,00 (`/proc/loadavg`) antes dos mutantes; suíte inteira não rodada, só os módulos afetados.
