---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-doutor-apaga-abertura-antes
commit: 04a75405862376cdca42c15fe19f96a5d1022d48
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-24
---
# QA: v049 (PR 1708, registro `abertura` anulado antes da trava)

Etapa E1.3730, 1ª rodada, base 5b9de9bec. Cobre o item E1.3554. Pedido de controle (hook `doutor`): +22 −19 linhas em `hooks/doutor.py`, um comportamento. Não há especificação de UX; o plano sai do item do pedido.

- ci: 04a75405862376cdca42c15fe19f96a5d1022d48 verde
run 51527184424 (CI) concluído com sucesso no `commit:`, suíte e as três specs de mutação inclusas; catraca verde no run 51527261386.

## Respostas ao brief
- **Com a trava presa ou trocada por fila, o registro velho deixa de valer dentro do prazo do hook?** Sim. Rodando o hook como o `hooks.json` o chama, com 10 s de prazo, o registro vira `null` em 0,19 s (presa) e 0,14 s (fila). Na base o velho fica até o hook ser morto aos 10 s. O hook segue parado na trava até o prazo, como o PR declara.
- **Os mutantes declarados morrem no CI deste head?** Sim, os 16 das três specs.
- **Há afrouxamento real?** Não. O velho deixa de valer em mais casos, `null` vale como ausente nos leitores, e a falha da trava segue indo ao erros.log.

## Achados
- A1 (recomendado) hooks/doutor.py:450 · Visto por leitura, mesmo achado A1 do review: nenhum teste isola a captura que passou a receber a falha da trava. No caso da trava que é pasta, o registro e o código de saída ficariam iguais sem ela. Um cartão só para os dois pareceres.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 trava presa: o velho não sobrevive | `test_trava_presa_por_outro_processo_nao_segura_o_registro_velho` e sonda | trava de outro processo | passou |
| CA-2 trava trocada por fila | `test_trava_que_e_fila_nao_segura_o_registro_velho` e sonda | arquivo especial | passou |
| CA-3 trava que não abre | `test_v1_2e_b_trava_que_nao_abre_apaga_o_registro_velho` | pasta no lugar | passou |
| CA-4 anular sem seguir link e sem sumir | `..._que_e_link_perde_so_o_nome_...`, `..._anulado_fica_no_disco_...` | link; arquivo presente | passou |
| CA-5 falha da anulação ou da gravação | `..._ausente_ou_que_nao_sai_...`, `..._sai_se_a_gravacao_falha` | disco cheio, ausente, sem permissão | passou |
| CA-6 import que falha | `..._e_anulado_antes_do_import_que_falha` | dependência ausente | passou |
| CA-7 nada herdado do velho | `..._volta_antes_da_trava_nao_e_herdado` | regravação na espera | passou |
| CA-8 reprodução antes do conserto | vermelho abaixo | base 5b9de9bec | passou |
| CA-9 não afrouxa; um comportamento, até 150 linhas | diff | leitores de `null` | passou |

## Cenários e resultado real

### Sonda própria (SessionStart, projeto descartável, registro velho plantado, prazo de 10 s)
| Cenário | Base | Head |
|---|---|---|
| trava livre | novo | novo |
| trava presa | velho fica, morto aos 10 s | `null`, morto aos 10 s |
| trava é fila | velho fica, morto aos 10 s | `null`, morto aos 10 s |
| trava é pasta | ausente, rc 0 | `null`, rc 0 |
| registro é fila e trava é fila | fila fica | `null` |
| cache `versao-nova` é fila | velho fica | `null` |
| registro é pasta | pasta fica, erro no log | igual |

Nenhum cenário piorou. Os testes novos de trava esperam até 15 s, acima do prazo do hook; o prazo foi medido pela sonda.

### Vermelho (`bin/forge-testes --vermelho 5b9de9bec… --modulos test_doutor`, rc 0)
```
vermelho: base=5b9de9bec049 head=2170660ce759 módulos=test_doutor (restrito por --modulos)
AberturaPeloHook.test_trava_presa_por_outro_processo_nao_segura_o_registro_velho · H=ok · B=falha · prova (asserção)
AberturaPeloHook.test_trava_que_e_fila_nao_segura_o_registro_velho · H=ok · B=falha · prova (asserção)
AberturaPeloHook.test_v1_2e_b_trava_que_nao_abre_apaga_o_registro_velho · H=ok · B=erro · prova (exceção)
RegistroDeAbertura.test_registro_anulado_fica_no_disco_e_vale_como_ausente · H=ok · B=erro · prova (exceção)
RegistroDeAbertura.test_registro_ausente_ou_que_nao_sai_nao_derruba_e_a_gravacao_segue · H=ok · B=falha · prova (asserção)
RegistroDeAbertura.test_registro_e_anulado_antes_do_import_que_falha · H=ok · B=falha · prova (asserção)
RegistroDeAbertura.test_registro_que_e_link_perde_so_o_nome_antes_da_trava · H=ok · B=falha · prova (asserção)
RegistroDeAbertura.test_registro_que_volta_antes_da_trava_nao_e_herdado · H=ok · B=ok · não prova (passa na base)
RegistroDeAbertura.test_registro_que_volta_antes_da_trava_sai_se_a_gravacao_falha · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=162; prova (asserção)=5; prova (exceção)=2
```
O head do comando só difere do `commit:` por pareceres. Os dois testes novos que passam na base guardam a janela que o conserto cria; quem os prova é a mutação (gravação que mescla o velho e falha sob a trava sem anular).

### Mutação
`bin/forge-mutante --cobertura --base 5b9de9bec…`: rc 0. Lista conferida contra o diff: toda linha de guarda mudada tem mutante.

A rodada local do QA não saiu: 11 tentativas recusadas pelo semáforo da máquina (rc 2, CPU estrangulada no cgroup, nada executado). A prova é a saída da mesma ferramenta no CI do `commit:`, sem sobrevivente:

```
job 159244765586, v049-doutor-apaga-abertura-antes.json
  morreu · hooks/doutor.py:381  anulação levada para dentro da trava
  morreu · hooks/doutor.py:399  link seguido
  morreu · hooks/doutor.py:401  supressão estreitada (erro)
  morreu · hooks/doutor.py:391  sem anular de novo sob a trava
  morreu · hooks/doutor.py:399  apagar em vez de null (erro)
  morreu · hooks/doutor.py:381  anulação depois do import
  morreu · hooks/doutor.py:400  sem o apagar de reserva
job 159244765567, v049-versao-abertura-registro.json: 8 de 8 morreu
job 159244765537, v049-versao-abertura-registro-3.json: 1 de 1 morreu (hooks/doutor.py:381)
```

### Capturas de erro
`--cobertura` não acusa cláusula `except`; conferência por leitura, porque as sondas de mutação não rodaram (mesma recusa).

| Captura | Teste | Mutante declarado | Estreitar o tipo cairia? |
|---|---|---|---|
| `anular_abertura`, `except OSError` (nova) | `null` que não grava | sobre o corpo | sim, o teste levanta `OSError` genérico |
| `contextlib.suppress(OSError)` | ausente e sem permissão | estreita o tipo | sim |
| sob a trava, `except OSError` | cache ilegível e gravação que falha | sobre o corpo | sim, idem |
| `principal`, em volta de `gravar_abertura` (papel novo) | não isolada | nenhum | não: achado A1 |

## O que não foi verificado
Mutação local (acima). Efeito do arquivo ausente no sandbox real, já declarado no PR. Acessibilidade e E2E: não se aplicam.
