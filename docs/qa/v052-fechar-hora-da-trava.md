---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-hora-da-trava
commit: b12c5699e701443fa8096672e61dd3d5001d435a
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-31
---
# QA: pid e hora da trava com zero à esquerda (v052, E900.1491, PR 2053)

Sem achado. No código da develop, hora ou pid com zero à esquerda chegava ao merge; no head a rodada para com 4, sem chamada nenhuma, e a trava fica como estava.

afrouxamento real: não. A regra da trava fica mais estrita. Os três mutantes FL-M1 a FL-M3 passam a declarados equivalentes: trocar a lista de dígitos por `[0-9]` não muda o comportamento enquanto vale o `LC_COLLATE=C` do começo do script. Os testes deles seguem e passam; numa cópia sem o `LC_COLLATE=C` e com os três mutantes aplicados, os três testes rodados caem.

- ci: b12c5699e701443fa8096672e61dd3d5001d435a verde

Checks concluídos e verdes fora o status `bateria (espera parecer)` e o agregado `pareceres`, que esperam os pareceres.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Hora `09`, `0100`, `0` e hora de agora com zero param | `test_hora_com_zero_a_esquerda_e_ilegivel` e sondas | octal no bash | passou |
| Pid com zero à esquerda para, mesmo com a hora vencida | `test_pid_com_zero_a_esquerda_e_ilegivel` e sondas | pid `01` e `0` | passou |
| Trava normal em vigor prende e a vencida é liberada | `test_trava_normal_segue_valendo` e sondas | zero no meio e no fim | passou |
| Trava mesclada: recente prende, vencida sai, hora com zero para | sondas | 24 h | passou |
| Testes dos três equivalentes seguem e passam | `test_fechar_faixas` (2), `test_fechar_git_neutro` (1), `test_fechar_trava_pr` | dígito de outra escrita | passou |

## Sondas
- S1 · rodando, hora 09 · espera: para sem merge · obtido: rc 4, ilegível, 0 chamadas (na develop: merge)
- S2 · rodando, hora 0100 · espera: para sem merge · obtido: rc 4, ilegível (na develop: liberou e fez o merge)
- S3 · rodando, hora 0 · espera: para sem merge · obtido: rc 4, ilegível (na develop: merge)
- S4 · rodando, hora atual com zero à esquerda · espera: para · obtido: rc 4, ilegível (na develop: merge)
- S5 · rodando, pid 01 ou 0, hora vencida · espera: para · obtido: rc 4, ilegível (na develop: merge)
- S6 · rodando em vigor, outro espaço de pids · espera: prende · obtido: rc 4, trava intacta
- S7 · rodando vencida · espera: libera · obtido: liberou e fez o merge no gh falso
- S8 · rodando com hora no futuro · espera: para · obtido: rc 4, trava intacta
- S9 · mesclado recente · espera: para · obtido: rc 4, trava intacta
- S10 · mesclado vencido · espera: libera · obtido: liberou
- S11 · mesclado com hora 09 ou 0100 · espera: para · obtido: rc 4, ilegível (na develop: merge)
- S12 · mesclado com hora 09 e --limpar · espera: para sem apagar · obtido: rc 4, ilegível, trava intacta
- S13 · trava vazia · espera: para · obtido: rc 4, ilegível

## Vermelho e mutação
As sondas usaram `gh` falso, repositório e HOME temporários; nenhuma trava real foi tocada.

`bin/forge-testes --vermelho 301471d1734672398048f218fa48d15c0a245672 --modulos test_fechar_hora_da_trava`, saída:

```
vermelho: base=301471d17346 head=b12c5699e701 módulos=test_fechar_hora_da_trava (restrito por --modulos)
revertidos à base: bin/forge-fechar, changelog.d/v052-fechar-hora-da-trava.md
test_hora_com_zero_a_esquerda_e_ilegivel · H=ok · B=falha · prova (asserção)
test_pid_com_zero_a_esquerda_e_ilegivel · H=ok · B=falha · prova (asserção)
test_trava_normal_segue_valendo · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=1; prova (asserção)=2
```

O terceiro teste passa na develop por desenho: é o controle de que a trava normal não mudou, e o que o faz cair é o mutante HT-M4.

`--cobertura --base 301471d1`: a linha mudada (`bin/forge-fechar:2887`) está coberta por HT-M1 a HT-M4, M6 e FL-M3. O `forge-mutante` local foi recusado por carga; valem os três checks `mutação (specs do diff)` verdes no mesmo head.

À mão: 25 testes (os três dos equivalentes e os módulos `test_fechar_trava_pr` e `test_fechar_hora_da_trava`), OK.
