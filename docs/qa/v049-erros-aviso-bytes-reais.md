---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-erros-aviso-bytes-reais
commit: 858b1d66c5a40361806813eb9c69e0f0cda7c62e
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049 erros-aviso-bytes-reais (E1.2078, PR 1470)

- ci: 858b1d66c5a40361806813eb9c69e0f0cda7c62e verde

1.ª rodada, head 858b1d66 (o remoto 6df68a76 só soma o parecer de review). Diff da entrega contra a base baadf75e: 1 linha de código em `bin/forge_erros.py`, 1 teste, 1 spec de mutantes nova, 1 de/para alinhado na spec antiga, 1 fragmento de changelog. Sem contrato e sem UI (acessibilidade e E2E: n/a). Pedido de correção, sem especificação nova: o critério é o do cartão (o aviso diz o tamanho real do arquivo).

## Achados
- A1 (bloqueante) bin/forge_erros.py:77 · confirmado com sonda própria: ler() apagando o pedido depois da leitura faz erros_dos_pedidos levantar FileNotFoundError (a base não levantava); o stat pelo caminho também segue link e mede outro momento. Medir os bytes lidos no mesmo descritor (R-REVIEW).
- A2 (recomendado) tests/test_forge_erros.py:227 · o teste novo cobre só os bytes inválidos; falta teste de comportamento da janela (arquivo apagado ou trocado depois da leitura), que ao corrigir o A1 vira a prova vermelha da correção. Arquivo vazio e ausente não têm teste próprio.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O aviso diz o tamanho do arquivo, não o do texto recodificado (byte inválido vira 3 no U+FFFD) | `AvisoDeTamanho.test_bytes_invalidos_avisam_o_tamanho_real_do_arquivo` | 900.001 bytes inválidos (limiar + 1); texto recodificado teria 2.700.003 | passou (a base falha) |
| O limiar de 90% segue exclusivo com a medida nova | `AvisoDeTamanho.test_limiar_de_90_por_cento_e_exclusivo` | 900.000 não avisa, 900.001 avisa | passou |
| O aviso segue no pedido de 950.000 e no teto | `test_950_mil_bytes_avisa_e_ainda_le`, `test_no_teto_avisa` | meio da faixa e teto inteiro | passou |
| Acima do teto recusa e manda arquivar, sem aviso | `test_acima_do_teto_recusa_e_manda_arquivar` | 1.000.001 | passou |
| Pedido pequeno não avisa | `test_pedido_pequeno_nao_avisa` | 100 bytes | passou |
| A medida não falha com o arquivo mudando depois da leitura | nenhum | janela entre ler() e stat | não coberto, defeito provado (A1) |

## Provas à mão
- `python3 -m unittest tests.test_forge_erros` (cache de bytecode desligado, `__pycache__` apagado antes): 65 testes, OK. `python3 -m unittest tests.test_forge.AntiDuplicacao`, sem `-I`: 2 testes, OK.
- Vermelho (`bin/forge-testes --vermelho baadf75e --modulos test_forge_erros`): `vermelho: base=baadf75e466d head=6df68a76e171 módulos=test_forge_erros (restrito por --modulos)`; `tests.test_forge_erros.AvisoDeTamanho.test_bytes_invalidos_avisam_o_tamanho_real_do_arquivo · H=ok · B=falha · prova (asserção)`; `contagem: não prova (passa na base)=64; prova (asserção)=1`. O head remoto difere do código testado só pelo parecer de review (`bin/forge_erros.py` idêntico, blob 7c999db6).
- Mutantes: `bin/forge-mutante` recusou duas vezes por carga da máquina (`load1/nproc 1.00 no teto 0.75 ou acima`, nada executado; sem veredito da ferramenta). Aplicados à mão numa cópia de `git archive` do head, com `python3 -B`, trecho `de` achado exatamente uma vez, árvore restaurada a cada um: a spec nova (guarda do `st_size` trocada de volta por `len(texto.encode())`) morreu no teste novo (`FAILED (failures=1)`); na spec antiga, o `>` para `>=` com `st_size` morreu em `test_limiar_de_90_por_cento_e_exclusivo`, o limiar `TETO * 9 // 10` para `TETO` em `test_950_mil_bytes_avisa_e_ainda_le` e o corte do "arquive o Histórico" em `test_acima_do_teto_recusa_e_manda_arquivar`; 4 de 4 mortos, nenhum sobrevivente. Cobertura: a única condição mudada no diff (linha 77) tem mutante declarado; o de/para da spec antiga bate com a linha nova (o `de` aparece uma vez no arquivo).
- Sonda do A1 (ler() envolto que apaga o pedido depois de ler, em seguida `erros_dos_pedidos(raiz)`): obtido `FileNotFoundError`; o review obteve o mesmo e, nas sondas de troca por link e de regravação, aviso com o tamanho de outro arquivo (não repeti as duas).
- Bordas executadas sem corrida: pedido vazio (0 bytes) lê `""`, retorno `([], [])`, sem aviso nem motivo; pedido ausente não entra no glob, sem aviso nem motivo (a ausência na abertura cai no `None` do ler()); no limiar, 900.000 não avisa e 900.001 avisa (teste existente).
- CI do head 858b1d66 (check-runs do commit): `bateria (pareceres)`, `bateria (passos)`, `bateria (python 3.14)`, `bateria (verificações longas)`, `catraca (conferência)`, `instalação (python 3.14)`, `teto de pulados (python 3.12)` e as 10 partes de `suíte (python 3.12)` em success; `bateria (suíte verde, falta parecer)` e `catraca` em success. Sem rerrodar o SHA. No head 6df68a76 a `bateria` e a `bateria (pareceres)` estão em falha por causa do parecer de review reprovado, não do código.

## Parecer
Reprovado, por um bloqueante: o A1, o mesmo do review, que confirmo com sonda própria. O teste novo prova o sintoma do cartão e o mutante o mata, mas a linha 77 troca uma medida segura por uma que pode levantar exceção em quem lê o registro de erros. A correção deve medir os bytes do mesmo descritor do ler() e trazer o teste da janela (apagado e trocado depois da leitura); com ela, o de/para das duas specs muda de novo com a linha 77, e o QA reroda os mutantes do delta. A suíte e a lógica do limiar não têm outro achado.
