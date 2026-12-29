---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-publicar-rele-404
commit: d6bd8808097acb6d6d6f844c72377e61cf93e264
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-28
---
# QA: v052, releitura do comentário do parecer publicado (E900.569, PR 1920)

Aprovado, sem achado. O `publicar` sai mesmo quando o servidor demora a mostrar o comentário, e nas sondas não aceitou nada que a base recusa por conteúdo, conta, PR ou veredito.

afrouxamento real: não. A repetição vale só para a releitura do comentário e só no HTTP 404. O comentário aproveitado passa pela mesma releitura e comparação do novo, e exige a conta aceita, o texto igual, a URL deste PR e nenhum status apontando para ele. O rótulo que falta vem de o arquivo ser protegido pela catraca, não de afrouxamento.

- ci: d6bd8808097acb6d6d6f844c72377e61cf93e264 verde

`gh pr checks 1920` no head: suíte 10/10, mutação das três specs, instalação e catraca (conferência) com `pass`; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| 404 duas vezes e depois a resposta: publica | `test_t1_404_passageiro_publica` | esperas de 1 e 2 s, um comentário | passou |
| 404 sempre: recusa no teto, sem status nem registro | `test_t2_404_sempre_recusa_no_teto` | 6 leituras, 30 s | passou |
| erro 500 ou 403: recusa na hora | `test_t3_outro_erro_nao_repete` | só o 404 repete | passou |
| texto diferente: recusa ou não aproveita | `test_t4_corpo_diferente_depois_da_espera`, `test_t8_comentario_com_uma_letra_diferente`, sonda S6 | uma letra, edição entre a lista e a releitura | passou |
| comentário idêntico sem status: aproveitado | `test_t6_o_comando_repetido_aproveita_o_comentario`, sondas S1 e S5 | aprovado, reprovado, fim de linha CRLF | passou |
| outra conta, outro PR ou já com status: cria outro | `test_t7_comentario_de_outra_conta`, `test_t9_comentario_de_outro_pr`, `test_t10_parecer_ja_publicado_ganha_outro_comentario` | conta, PR, um status por comentário | passou |
| a mensagem no teto diz o que fazer | `test_t2_404_sempre_recusa_no_teto`, sonda S1 | texto da recusa | passou |
| repetir o comando não duplica | `test_t6_o_comando_repetido_aproveita_o_comentario`, sondas S1 e S2 | falha na releitura e no status do papel | passou |
| POST com erro não se repete; comentário apagado recusa na hora | `test_t5_404_num_post_nao_repete`, `test_t12_comentario_apagado_na_leitura` | escrita e leitura de parecer publicado | passou |
| a busca não segura o reprovado | `test_t11_busca_que_falha_nao_segura_o_reprovado` | lista e statuses em erro | passou |

## Cenários e resultado real

**Testes do diff** (`python3 -m unittest tests.test_publicar_releitura tests.test_forge_pareceres`): `Ran 263 tests in 245.992s`, `OK`.

**Sondas do QA**, com o `gh` fictício e a espera trocada (6 rodadas, `OK`):
- S1: reprovado com 404 sempre e o comando repetido: um comentário só, status `failure` nele. Mensagem lida: `gh api GET repos/dono/repo/issues/comments/501 saiu com 1: ... (HTTP 404); 6 leituras em 30 s; rode o mesmo comando de novo, o comentário será aproveitado; já gravado: o comentário no PR #7`.
- S2: status do papel com erro 500 depois do registro, e o comando repetido: um comentário só, duas linhas iguais no registro, e a leitura dos vigentes devolve `aprovado`.
- S3: aprovado interrompido, reprovado publicado depois, aprovado repetido: recusado (`faça um commit novo`).
- S4: se a lista de comentários falha na repetição, sai um segundo comentário. É a queda prevista no desenho (criar em vez de segurar o reprovado); a frase "será aproveitado" depende de a lista responder.
- S5: comentário idêntico com CRLF: aproveitado, nenhum criado.
- S6: comentário editado entre a lista e a releitura: recusa M5.3, sem status nem registro.

**Vermelho antes do verde.** `bin/forge-testes --vermelho 38ac85aab4c31a04c74fadeb08c6117a392c9165 --modulos test_publicar_releitura`:

```
vermelho: base=38ac85aab4c3 head=d6bd8808097a módulos=test_publicar_releitura (restrito por --modulos)
revertidos à base: bin/forge_pareceres.py, changelog.d/v052-publicar-rele-404.md
contagem: prova (API ausente)=13
```

Essa saída vem toda do preparo do teste, que troca `time` num módulo da base que não o importa. Para ver o comportamento, rodei numa cópia descartável o módulo da base com só o `import time` somado: `Ran 13 tests`, `FAILED (failures=5, errors=4)`, caindo T1, T2, T4, T5 (os dois), T6 e T11. T3, T7, T8, T9, T10 e T12 guardam o que a base já fazia e passam nela.

**Mutação.** `bin/forge-mutante --cobertura --base 38ac85aab4c31a04c74fadeb08c6117a392c9165`: todas as linhas de condição listadas saem `coberta`. A rodada dos mutantes é a do CI no mesmo sha (três jobs `pass`); não rodei à mão.

**Testes alterados.** Em `tests/test_forge_pareceres.py` mudou só o `gh` fictício (id por comentário, lista do PR, queda por rota); nenhuma asserção saiu.

**Fora do alcance.** Nada foi medido contra o GitHub real: a duração do atraso segue hipótese, e o teto de 30 s também. Acessibilidade: não se aplica (linha de comando).
