---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-edicao-mensagem
commit: d22ae11f2d28e3ee6813391d350cb58a2313c400
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049 catraca, mensagem da espera do rótulo (E1.430)

- ci: d22ae11f2d28e3ee6813391d350cb58a2313c400 verde
Os checks do PR 1214 estão concluídos e verdes, fora `bateria (pareceres)`, `bateria` e `catraca`, que esperam o parecer ou o rótulo; `teto de pulados` ainda pendente na leitura.

Escopo: o diff da entrega (um passo em `.github/workflows/catraca.yml` e a classe `MensagemDaEspera` em `tests/test_catraca_rotulo_nao_cancela.py`). Sem especificação de UX: os critérios são os do brief E1.430, sem leitura do código do autor antes do teste.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Último catraca `failure` ou `cancelled`: log e resumo dizem "rodada substituída" e "rótulo do dono"; saída 0 e `espera=` gravado | `test_vermelho_do_head_diz_que_e_da_rodada_substituida_e_falta_o_rotulo` | as duas conclusões do ramo novo | passou |
| `nenhum` segue verde sem texto | `test_demais_conclusoes_nao_mudam` | vazio (nenhum texto no log nem no resumo) | passou |
| `success`, `skipped`, `in_progress` seguem vermelhos (rc 1) | `test_demais_conclusoes_nao_mudam` | logo fora do conjunto da mensagem | passou |
| Sem a variável do resumo o passo não falha | execução manual do trecho do workflow, sem `GITHUB_STEP_SUMMARY`: failure e cancelled rc 0 com texto no log; timed_out e nenhum rc 0 sem texto; success rc 1 | variável ausente | passou (sem teste automatizado; recomendado) |
| Veredito, guarda e nomes iguais | `timed_out` e `nenhum` sem texto, `success` vermelho; demais testes da classe `RotuloNaoCancela` verdes | n/a | passou |

## Vermelho antes do verde
Comando: `bin/forge-testes --vermelho 086cb87ff25d1f91e7dd01c4149c4a38b3febb13 --modulos tests.test_catraca_rotulo_nao_cancela`.
```
vermelho: base=086cb87ff25d head=6ced93de3d90 módulos=test_catraca_rotulo_nao_cancela (restrito por --modulos)
revertidos à base: .github/workflows/catraca.yml, changelog.d/v049-catraca-edicao-mensagem.md, docs/reviews/v049-catraca-edicao-mensagem.md
mantidos no HEAD: tests/test_catraca_rotulo_nao_cancela.py
...test_vermelho_do_head_diz_que_e_da_rodada_substituida_e_falta_o_rotulo · H=ok · B=falha · prova (asserção)
...test_demais_conclusoes_nao_mudam · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=16; prova (asserção)=1
```
Nenhum teste cai no HEAD. `test_demais_conclusoes_nao_mudam` passa na base de propósito: guarda o que não pode mudar (não-regressão), não a regra nova.

## Testes afetados (local)
`python3 -m unittest tests.test_catraca_rotulo_nao_cancela tests.test_ci_local`: 95 testes, OK. A suíte inteira roda só no CI do PR. Mutantes: não rodados nesta máquina, por ordem do brief.

## Achados
- A1 (recomendado) tests/test_catraca_rotulo_nao_cancela.py:197 · a borda "sem GITHUB_STEP_SUMMARY o passo não falha" só foi provada à mão; o teste sempre define a variável. Um caso sem ela fecharia a guarda do valor padrão.
