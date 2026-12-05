---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-hook-prazo-registro
commit: 292aff302eca26d2126e61ff74ad21144af69112
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049 hook-prazo-registro (E1.530, PR 1220, volta 1)

Revalidação só do delta 8c5546be..292aff30. Os achados A1 e A2 da volta anterior (guardas `hooks/_comum.py:2759` e `:2772` sem mutante declarado e sem teste do ramo de falha) estão resolvidos: a spec `tests/mutantes/v049-hook-prazo-registro.json` declara R1 e R2 para a linha 2759, R3 a R5 para a 2772 e R6 para o ramo `=?` de `medida_da_maquina`, e há três testes novos do ramo de falha. Nenhum mutante foi rodado nesta máquina (ordem do brief); a mutação fica com o CI. A rodada manual do autor (6 de 6 mortos) não substitui a saída oficial do `forge-mutante`.

- ci: 292aff302eca26d2126e61ff74ad21144af69112 verde
  Detalhe: `gh pr checks 1220` no head: toda a bateria (pareceres, passos, python 3.14, verificações longas, suíte 1 a 10 de 10), `catraca` e `catraca (conferência)` passam; só `bateria` espera os pareceres.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Registro só na raiz declarada que é projeto ou clone do Forge (R1, R2) | test_raiz_declarada_que_nao_e_projeto_nem_clone_fica_sem_erros_log; test_copia_do_forge_sem_estado_a_linha_existe | pasta qualquer não ganha `.forge/`; clone sem estado grava | passou |
| Medida só na linha do prazo vencido (R3 a R5) | test_erro_interno_comum_nao_leva_a_medida_da_maquina; test_a_linha_do_prazo_vencido_traz_carga_nucleos_cpu_e_passo | erro comum sem `carga=`/`nucleos=`/`cpu=`/`passo=` | passou |
| Leitura que falha fica `campo=?` (R6) | test_leitura_que_falha_fica_com_ponto_de_interrogacao | `getloadavg` com `OSError`: `carga=? nucleos=4 cpu=0.50` | passou |

## Cenários e resultado real
- `LC_ALL=C.UTF-8 python3 -m unittest tests.test_pr_hook_prazo`: 39 testes, OK.
- Vermelho antes do verde (`bin/forge-testes --vermelho origin/develop --modulos test_pr_hook_prazo`): contagem `não prova (passa na base)=34; prova (API ausente)=1; prova (asserção)=4`. O teste do ramo `=?` cai na base (API ausente). Os testes `test_raiz_declarada_...` e `test_erro_interno_comum_...` passam na base: são controles negativos (a base nunca gravava onde não devia nem media em erro comum) e só caem sob mutante, pelos R1 e R3/R5, que o CI roda.
- Cobertura (`bin/forge-mutante --cobertura --base origin/develop`, `rev=292aff30`): `hooks/_comum.py:2759` coberta por R1, R2; `:2772` coberta por R3, R4, R5 (declarado, não provado). Nenhuma linha descoberta. Os trechos `de` de R1 a R6 existem uma vez cada no arquivo.
- Fragmento e título do PR reescritos e A4 cortado: sem efeito no domínio do QA.
