---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-versao-marca-doutor
commit: 42b332d4940667d2960f6d6b1151ebb4a1ab0850
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 0
data: 2026-12-22
---
# QA: v049 (PR 1656, PR-1b2, E1.3330)

Testados o diff `fcc789a27..42b332d49` e os ataques V1.1b a V1.1f de `docs/security/ameacas/v049-versao-patch-v2.md`. Os testes são do autor. Reprova só o V1.1d (c): o resto do corte passou.

- ci: 42b332d4940667d2960f6d6b1151ebb4a1ab0850 verde
Lido nos check-runs do próprio sha: todos `success`, fora os `skipped` de push na develop.

## Achados
- A1 (bloqueante) hooks/doutor.py:132 · V1.1d (c) sem teste e não cumprido: `ultima` e marca vêm de dois `ls-remote`; tag sem marca apagada entre eles grava `ultima` sem marca com `patch_sem_guarda: true`. Dar false quando as duas `ultima` diferem, com teste e mutante.
- A2 (recomendado) hooks/doutor.py:105 · o PR diz que a exceção da consulta da marca vai ao `erros.log`, mas nenhum teste confere: sem a linha `hook.registrar_erro(falha)` os 11 testes `patch_sem_guarda` seguem verdes. Afirmar `self.hook.erros` no caso que levanta.

## Critério → teste → resultado
Testes da classe `PatchSemGuardaNoCache`, em `tests/test_doutor.py`.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| V1.1b nome da ref | `false_sem_marca_valida_em_todo_o_intervalo` (prefixo, zero à esquerda); os demais nomes em `tests/test_versoes_marca_sem_guarda.py` | nome estrito | passou |
| V1.1c outro sha, anotada | o mesmo (outro sha, anotada) | mesmo sha40 | passou |
| V1.1d (a), (b) buraco e borda | o mesmo (buraco, sem a ultima) | intervalo `(atual, ultima]` | passou |
| V1.1d (c) uma só saída | nenhum | tag que muda entre as consultas | falhou (A1) |
| V1.1e marca sem tag | o mesmo (marca sem tag, afirma a `ultima`) | marca fora da `ultima` | passou |
| V1.1f desligada | `de_ontem_nao_passa_pela_consulta_desligada` | registro de ontem | passou |
| V1.1f falha | `de_ontem_nao_passa_pela_consulta_que_falha` | `falhou_em` | passou |
| Etapa: só o registro novo do dia | `true_no_registro_novo_com_a_marca_completa`, `do_dia_nao_muda_na_segunda_sessao`, `do_dia_segue_igual_ao_marcar_o_aviso`, `e_o_da_sessao_que_gravou_primeiro` | mesmo dia | passou |
| Etapa: ilegível grava false | `que_levanta_ou_devolve_lixo_grava_false` | resposta fora da forma | passou |
| Etapa: só `defasada` consulta | `false_em_dia_sem_segunda_consulta` | em dia | passou |
| Orçamento e endereço | `divide_o_limite_de_rede_com_a_consulta_da_versao`, `consulta_o_mesmo_endereco_da_versao` | limite de rede | passou |

Permissões e acessibilidade: `n/a` (hook sem interface; ninguém lê o campo).

## Cenários e resultado real

### Sonda com repositório git real como remoto, sem fingir a rede
```
completa 0.50.2 True
buraco 0.50.2 False
marca-anotada 0.50.2 False
apagada-entre-as-consultas 0.50.2 True
```
Passos da última linha: atual 0.50.0; `v0.50.1` com marca e `v0.50.2` sem marca; a `v0.50.2` é apagada depois do primeiro `ls-remote` e antes do segundo. Esperado: `patch_sem_guarda: false`. Obtido: `ultima` 0.50.2 com `true`. Dono: o autor (agentes de desenvolvimento).

O PR declara esse caso como risco residual. Na primeira leitura tratei o achado como recomendado, por ninguém ler o campo e a janela ser curta. Li depois os pareceres de review e de segurança deste head e mudei para bloqueante: o resultado esperado do V1.1d (c) está escrito ("não existe segunda consulta"), a etapa manda cumprir V1.1b a V1.1f e o defeito foi reproduzido (`R-REVIEW`). Severidade média: o campo ainda não tem leitor.

`rodar_git` com limite negativo, o caso em que a primeira consulta gasta todo o orçamento, devolve `(None, '')` sem exceção.

### Vermelho antes do verde
```
vermelho: base=fcc789a27bb3 head=42b332d49406 módulos=test_doutor (restrito por --modulos)
revertidos à base: changelog.d/v049-versao-marca-doutor.md, hooks/doutor.py
mantidos no HEAD: tests/mutantes/v049-versao-marca-doutor-2.json, tests/mutantes/v049-versao-marca-doutor.json, tests/test_doutor.py
contagem: não prova (passa na base)=151; prova (asserção)=5; prova (exceção)=4
```
Saída 0. Nove dos 11 testes novos provam. Os dois que passam na base (`ao_marcar_o_aviso` e `que_gravou_primeiro`) guardam comportamento que já existia.

### Mutantes declarados
`bin/forge-mutante` com as duas specs, `rev=42b332d49406`, saída 0: os 11 morreram, nas linhas 100 (2), 103, 104 (um, por erro do teste), 107 (2), 132, 138, 150 (2) e 154 de `hooks/doutor.py`.

`--cobertura --base fcc789a27`: as condições mudadas (linhas 100 e 107) estão declaradas.

### Mutantes extras do QA (spec fora do repositório)
| Guarda | Resultado |
|---|---|
| estado diferente de `defasada` devolvendo `True` | morreu |
| exceção devolvendo `True` | morreu |
| consulta a partir da `ultima` e não da `atual` | morreu |
| `falhou_em` gravando `True` | morreu |
| exceção sem ir ao `erros.log` | sobreviveu (A2) |

Os 11 mutantes declarados cobrem as condições; nenhuma linha que decide o valor do campo ficou sem teste que a pegue.
