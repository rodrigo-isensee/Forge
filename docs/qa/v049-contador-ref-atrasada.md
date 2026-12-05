---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-contador-ref-atrasada
commit: 92b1eec50224fba50379889aa5617bc67b372adc
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049 (E1.353, PR 1206, cartão CONTADOR-REF-ATRASADA-SILENCIO)

- ci: 92b1eec50224fba50379889aa5617bc67b372adc verde

Diff testado `32df55bf..92b1eec5`: `bin/forge-contador` (`conferir_ref` e a chamada em `main`, só com `--ref`), seis casos novos em `tests/test_forge_contador.py` (classe `RefAtrasada`), spec `tests/mutantes/v049-contador-ref-atrasada.json` (M1 a M3) e o fragmento do changelog. A cópia nasceu no head com o parecer de review (fcf63440), que só soma `docs/reviews/`; o código é o do Revisar-sha.

## Critério -> teste -> resultado
| Critério (brief E1.353) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| ref local atrás: stderr diz ref e sha e avisa; stdout igual | `RefAtrasada.test_ref_local_atrasada_avisa_com_a_ref_e_o_sha` | 2 commits atrás; stdout intacto (o V4 do forge-fechar o lê) | falha na base, passa no head |
| 1 commit atrás já avisa | `test_um_commit_atras_ja_avisa` | limite `atras > 0` | falha na base, passa no head |
| ref em dia: só a linha "contou", sem aviso (ref à frente/igual) | `test_ref_em_dia_so_diz_a_ref_e_o_sha` | atrás = 0 | falha na base, passa no head |
| `--ref origin/<ramo>` sem aviso; `--por-dia --ref` também diz e avisa | `test_ref_remota_e_por_dia_dizem_a_ref_sem_aviso_na_remota` | ref remota; ramo `--por-dia` | falha na base, passa no head |
| sem origin: linha "contou", sem aviso e sem erro | `test_sem_origin_diz_a_ref_sem_aviso` | remota ausente | falha na base, passa no head |
| ref inexistente: rc=2 com o motivo do git, sem "contou" | `test_ref_inexistente_e_erro_com_o_motivo_do_git` | ref inválida | passa na base e no head (guarda de regressão, não prova) |
| M1, M2, M3 morrem, um por vez | spec `v049-contador-ref-atrasada.json` | linhas 68, 70 e 214 | morreram |

## Vermelho antes do verde
`bin/forge-testes --vermelho 32df55bf --modulos test_forge_contador` (rc=0):
```
vermelho: base=32df55bff752 head=fcf63440efcf módulos=test_forge_contador (restrito por --modulos)
tests.test_forge_contador.RefAtrasada.test_ref_em_dia_so_diz_a_ref_e_o_sha · H=ok · B=falha · prova (asserção)
tests.test_forge_contador.RefAtrasada.test_ref_local_atrasada_avisa_com_a_ref_e_o_sha · H=ok · B=falha · prova (asserção)
tests.test_forge_contador.RefAtrasada.test_ref_remota_e_por_dia_dizem_a_ref_sem_aviso_na_remota · H=ok · B=falha · prova (asserção)
tests.test_forge_contador.RefAtrasada.test_sem_origin_diz_a_ref_sem_aviso · H=ok · B=falha · prova (asserção)
tests.test_forge_contador.RefAtrasada.test_um_commit_atras_ja_avisa · H=ok · B=falha · prova (asserção)
tests.test_forge_contador.RefAtrasada.test_ref_inexistente_e_erro_com_o_motivo_do_git · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=48; prova (asserção)=5
```
Os 5 testes que o pedido cita provam; nenhum cai no head.

## Mutantes (um por vez, `--ids`)
```
M1 · morreu · bin/forge-contador:68
M2 · morreu · bin/forge-contador:70
M3 · morreu · bin/forge-contador:214
```
Conferência da lista contra o diff: `bin/forge-mutante --cobertura --base 32df55bf` lista as 3 condições mudadas (68, 70, 214), cada uma com mutante declarado; nenhuma sem mutante.

## Bordas sondadas à mão (repositório descartável com origin atrasado)
- `--ref <sha40>`: rc=0, linha "contou", sem aviso (nome simbólico vazio, a remota montada não existe).
- `--ref HEAD` com o ramo atual atrás da origin: rc=0 e aviso com o ramo atual (comportamento coerente).
- ref local à frente da origin (develop com commit a mais): rc=0, só a linha "contou", sem aviso.
- Sem rede em todos os casos; o stdout permanece `0.1.1: N de 20`.
- Expressão de revisão (`develop~0`) fica sem aviso: já é o A1 recomendado do review, fora do cartão; não repito.

## Cenários e resultado real
Só os testes afetados rodaram à mão: `python3 -m unittest tests.test_forge_contador`, 53 testes, OK. A suíte inteira é do CI. CI do `92b1eec5` (check-runs): todos concluídos com sucesso (`bateria`, `catraca`, `catraca (conferência)`, suíte 1 a 10 de 10, instalação, teto de pulados), fora os de push na develop, `skipped` por desenho. Sem tela: acessibilidade n/a.
