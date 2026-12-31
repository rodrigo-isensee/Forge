---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-catraca-titulo-pede-rotulo
commit: 30d0623958d09d0efdbaa472958adfad6802577e
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-31
---
# QA: v052, título mudado depois do rótulo pede o rótulo de novo (E900.1502, PR 2055)

- ci: 30d0623958d09d0efdbaa472958adfad6802577e verde

24 checks em pass e 5 pulados (os de envio direto e o informativo); pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`. As 10 partes da suíte e a mutação da spec do diff passaram no próprio head.

afrouxamento real: não. O diff só acrescenta uma condição que impede a liberação pelo rótulo e uma espera com mensagem própria. No diferencial contra a catraca da base (184 casos), nenhum caso passa no head sem passar na base; 30 passavam na base e agora esperam o rótulo.

## Critério → teste → resultado
Testes em `tests/test_catraca_titulo_pede_rotulo.py` (17 de 17 no head), só com respostas falsas da API.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 título mudado depois do rótulo pede de novo | `test_titulo_mudado_depois_pede_de_novo`, `test_pede_de_novo_tambem_quando_valeria_pelo_conteudo` | rótulo posto depois do push e rótulo que valia pelo conteúdo | passou |
| CA-2 trocado e devolvido conta | `test_trocado_e_devolvido_pede_de_novo` | título final igual ao rotulado | passou |
| CA-3 vários eventos | `test_varios_eventos_em_qualquer_ordem` | ordem da lista | passou |
| CA-4 hora igual | `test_hora_igual_pede_de_novo` | mesmo segundo | passou |
| CA-5 qualquer conta | `test_troca_por_qualquer_conta_pede_de_novo`, `test_rotulo_de_outra_conta_nao_repoe_o_da_dona` | dona, autor e robô | passou |
| CA-6 lista paginada | `test_troca_na_segunda_pagina_e_vista`, `test_lista_longa_demais_recusa_e_diz_por_que` | 101 eventos e acima de 3 páginas | passou |
| CA-7 resposta vazia ou com erro | `test_eventos_que_nao_vieram_recusam_e_dizem_por_que`, `test_pr_que_nao_veio_fica_vermelho_e_nao_espera` e S1 a S4 | falha fechada | passou |
| CA-8 PR comum sem rótulo | `test_pr_que_nao_precisa_do_rotulo_nao_muda`, `test_sem_rotulo_a_troca_nao_muda_a_mensagem` e S9 | nenhuma consulta sem violação | passou |
| CA-9 rótulo tirado e posto de novo volta a valer | `test_rotulo_posto_de_novo_volta_a_valer`, S5 e S6 | nova troca pede de novo | passou |
| CA-10 antes do rótulo segue valendo | `test_titulo_mudado_antes_do_rotulo_segue_valendo`, `test_titulo_igual_segue_valendo` e S7 | 1 segundo antes | passou |
| CA-11 a recusa diz a causa | `test_sem_a_espera_a_recusa_diz_a_causa` | recusa sem espera | passou |

## Vermelho antes do verde
`bin/forge-testes --vermelho 8e2891ce57738ff8fe74b3b33b717bbfbddc68e8 --modulos test_catraca_titulo_pede_rotulo` (saída 0; `mb` igual à base):

```
vermelho: base=8e2891ce5773 head=30d0623958d0 módulos=test_catraca_titulo_pede_rotulo (restrito por --modulos)
revertidos à base: changelog.d/v052-catraca-titulo-pede-rotulo.md, tests/catraca.py
mantidos no HEAD: tests/mutantes/v052-catraca-titulo-pede-rotulo.json, tests/test_catraca_titulo_pede_rotulo.py
contagem: não prova (passa na base)=8; prova (asserção)=9
```

Os 9 que provam o defeito caem na base por asserção. Os 8 que passam na base guardam caso já certo e se provam por mutação, abaixo.

## Mutação
- Spec do autor, 10 mutantes: o check `mutação (specs do diff)` passou no head (check-run 164184979531). O registro dele não foi lido (host não liberado); vale o resultado do check.
- `bin/forge-mutante --cobertura --base 8e2891ce57738ff8fe74b3b33b717bbfbddc68e8`: todas as linhas de guarda mudadas em `tests/catraca.py` (1691, 1694, 1696, 3050, 3053 e 3075) aparecem cobertas, com um mutante por operando.
- A spec cobre 4 dos 8 testes de caso certo. Os outros 4 foram provados pelo QA com mutação em memória, um teste por mutante, todos mortos por asserção: troca em qualquer instante pede de novo (cai o do rótulo reposto); rótulo de qualquer conta vale (cai o de outra conta); eventos consultados sem violação (cai o do PR comum); lista cortada aceita (cai o da lista longa).

## Sondas
- S1 · lista de eventos vazia · espera: falta o rótulo · obtido: espera com "falta o rótulo do dono", igual à base
- S2 · eventos em objeto, não lista · espera: vermelho · obtido: rc 1, igual à base
- S3 · HTTP 403 nos eventos · espera: vermelho · obtido: rc 1, igual à base
- S4 · resposta cortada nos eventos · espera: vermelho · obtido: rc 1, igual à base
- S5 · rótulo tirado após a troca, sem repor · espera: falta o rótulo · obtido: espera com "falta o rótulo do dono"
- S6 · rótulo reposto e título trocado de novo · espera: pede de novo · obtido: rc 3 com a causa do título (base: rc 0)
- S7 · troca 1 s antes do rótulo · espera: vale · obtido: rc 0
- S8 · rótulo tirado e reposto no mesmo segundo da troca · espera: pede de novo · obtido: rc 3 (base: rc 0)
- S9 · PR só de documento, sem rótulo, com a API fora · espera: passa sem consultar eventos · obtido: rc 0, 0 páginas
- S10 · troca sem o campo do título antigo e novo · espera: pede de novo · obtido: rc 3
- S11 · evento de troca sem a hora, resposta fora do formato · espera: vermelho · obtido: KeyError, o processo cai e o check fica vermelho
- S12 · título perde a marca, só arquivo protegido, após a troca · espera: pede de novo · obtido: rc 3 (base: rc 0)

## Limites deste parecer
- A forma do evento de troca de título (`renamed`, com `created_at`) foi tomada como a documentada pelo GitHub; nada foi exercitado contra a API real, por ordem do brief.
- Com a catraca já verde no head, a troca de título deixa o check vermelho, não pendente, até a rodada do rótulo reposto: lido em `.github/workflows/catraca.yml` (passo das regras), sem ensaio em PR.
- A liberação da promoção por PR já mesclado não olha a troca de título daquele PR; o diff não muda esse caminho.
- Não rodei a suíte inteira: vale o CI do head. À mão, só o módulo novo, o vermelho, a cobertura de mutantes e as sondas.
