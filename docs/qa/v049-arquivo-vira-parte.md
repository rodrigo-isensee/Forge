---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-arquivo-vira-parte
commit: dbceb67fadcc597b6b4f398f4d4bfd9c2df4ba16
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-23
---
# QA: v049, arquivo de etapas vira a parte (E1.3441, PR 1675)

Base `d38eb9b40ff4ff308d44d34f63f5ef9c42084569`. Especificação: etapa E1.3407 e PR A de `docs/kanban/desenho-arquivar-etapas-2212.md` §4 (área compartilhada). Não há `CA-n`; a tabela usa as obrigações do desenho.

- ci: dbceb67fadcc597b6b4f398f4d4bfd9c2df4ba16 verde
<!-- suíte 10/10, verificações longas, instalação, teto de pulados e as duas specs de mutação; pendentes só as esperas de parecer e de rótulo -->

Afrouxamento real: **não**. O diff não toca hook, `.githooks/`, `tests/config.json` nem a catraca; nos testes só há acréscimo. A conferência de link e de arquivo regular (`abrir_o_arquivo`) continua antes de qualquer troca de nome e é refeita na parte nova.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Parte vira quando passaria de 500.000 B | `test_limite_da_parte`; ensaio 1 | 500.000 não vira, 500.001 vira; letra de 2 bytes; arquivo sem etapa; lote maior que a parte | passou |
| Nunca sobrescreve parte | `test_virada_usa_o_proximo_numero_livre`; ensaio 2 | número ocupado, link quebrado | passou |
| Não segue link nem abre FIFO | `test_virada_recusa_link_e_fifo` | arquivo e pasta | passou |
| Falha deixa o pedido igual | `test_falha_na_virada_deixa_o_pedido_igual`; ensaio 3 | renomear, abrir, gravar, `fsync`, corte real, processo morto | passou |
| Grava sempre sob `## Etapas` | `test_fechada_nao_cai_em_etapas_paradas`, `test_segunda_rodada_acrescenta_ao_arquivo_e_a_secao` | outro título no fim; título não repetido | passou |
| Linha cortada não se junta à nova | `test_linha_cortada_no_fim_do_arquivo_nao_junta_com_a_fechada` | arquivo sem quebra final | passou |
| Nenhuma linha perdida | `test_virada_nao_perde_linha`; ensaios 1 a 3 | pedido mais todas as partes | passou |
| Partes não mudam os erros lidos | `test_partes_nao_mudam_os_erros` | retro | passou |

## Cenários e resultado real
Ensaios em pasta temporária, com o `bin/forge-check` do head e a função real; o registro de `/workspaces/.forge-contrib` não foi tocado. "Soma" conta as linhas `- E<id> (papel): ` do pedido e de todas as partes.

**1. Limite.**

```
limite total=500000: movidas=1 err='' partes={'ensaio.md': 500000} linhas antes=3 depois=3 iguais=True
limite total=500001: movidas=1 err='' partes={'ensaio-etapas-1.md': 499968, 'ensaio.md': 200} linhas antes=3 depois=3 iguais=True
```

**2. Viradas seguidas** (três rodadas, a 2.ª e a 3.ª viram).

```
virada rodada 1: movidas=2 partes={'ensaio.md': 400235} soma antes=3 depois=3
virada rodada 2: movidas=2 partes={'ensaio-etapas-1.md': 400235, 'ensaio.md': 400235} soma antes=5 depois=5
virada rodada 3: movidas=2 partes={'ensaio-etapas-1.md': 400235, 'ensaio-etapas-2.md': 400235, 'ensaio.md': 400235} soma antes=7 depois=7
```

**3. Falha no meio da gravação**, com limite de tamanho de arquivo do sistema (`RLIMIT_FSIZE`): a escrita para de fato no meio. Em cada caso houve a retomada sem limite.

| Caso | Ao falhar | Soma antes → depois da falha | Retomada |
|---|---|---|---|
| Virada, parte nova cortada | aviso em stderr, 0 movidas, pedido igual | 22 → 25 | 20 movidas, 0 perdidas, 3 repetidas ou cortadas |
| Sem virada, acréscimo cortado | aviso, 0 movidas, pedido igual | 22 → 24 | 20 movidas, 0 perdidas, 2 |
| Virada, processo morto (sinal 25) | pedido igual | 22 → 25 | 20 movidas, 0 perdidas, 3 |
| Sem virada, processo morto | pedido igual | 22 → 24 | 20 movidas, 0 perdidas, 2 |
| Corte no meio de um caractere de 2 bytes | aviso, 0 movidas, pedido igual | 22 → 23 | 20 movidas, 0 perdidas, 1 |

No último caso o arquivo fica com um byte inválido em UTF-8; `erros_dos_pedidos` o lê sem motivo novo. A linha repetida ou cortada é o limite declarado no PR.

Limite declarado, sem achado: o cabeçalho de uma parte nova não entra na conta, então um lote de quase 500.000 B pode passar da meta por cerca de 200 B, longe do teto de leitura de 1.000.000 B.

## Mutação (CI do head)
Logs dos dois jobs `mutação (specs do diff)`, todos mortos, nenhum sobrevivente nem "sem veredito":

| Spec | Job | Linhas de `bin/forge-check` | Resultado |
|---|---|---|---|
| `tests/mutantes/v049-arquivo-vira-parte.json` | 158618180539 | 9989, 9990 (2), 9992 (4), 9995 | 8 de 8 mortos |
| `tests/mutantes/v049-arquivo-vira-parte-2.json` | 158618180590 | 10026 (morto por erro do teste, controle verde), 10032, 10036, 10037 | 4 de 4 mortos |

`bin/forge-mutante --cobertura --base d38eb9b4` lista as linhas de condição mudadas (9989, 9990, 9992, 9995, 10026) como cobertas. Mutação local não rodou, por ordem do brief.

## Vermelho antes do verde
`bin/forge-testes --vermelho d38eb9b40ff4ff308d44d34f63f5ef9c42084569 --modulos test_brief_tamanho`:

```
vermelho: base=d38eb9b40ff4 head=dbceb67fadcc módulos=test_brief_tamanho (restrito por --modulos)
revertidos à base: bin/forge-check, changelog.d/v049-arquivo-vira-parte.md
test_falha_na_virada_deixa_o_pedido_igual · H=ok · B=falha · prova (asserção)
test_fechada_nao_cai_em_etapas_paradas · H=ok · B=falha · prova (asserção)
test_limite_da_parte · H=ok · B=erro · prova (API ausente)
test_linha_cortada_no_fim_do_arquivo_nao_junta_com_a_fechada · H=ok · B=falha · prova (asserção)
test_partes_nao_mudam_os_erros · H=ok · B=falha · prova (asserção)
test_virada_nao_perde_linha · H=ok · B=falha · prova (asserção)
test_virada_recusa_link_e_fifo · H=ok · B=falha · prova (asserção)
test_virada_usa_o_proximo_numero_livre · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=25; prova (API ausente)=1; prova (asserção)=7
```

Os 25 que passam na base são os testes já existentes do módulo. Acessibilidade e E2E: não se aplicam (sem interface).
