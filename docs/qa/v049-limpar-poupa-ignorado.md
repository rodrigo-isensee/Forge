---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-limpar-poupa-ignorado
commit: 9886cf233e48ada1119cf321d32945f3410c3672
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-23
---
# QA: v049, FECHAR-LIMPAR-APAGA-IGNORADO (E1.3477, PR 1682)

- ci: 9886cf233e48ada1119cf321d32945f3410c3672 verde

`gh pr checks 1682` no head: suíte nas 10 partes, teto de pulados, instalação, catraca e mutação em `pass`; só `bateria (espera parecer)` pendente.

Afrouxamento real: não. O `preso_na_copia` passa a segurar mais casos; o que a base segurava continua seguro (status que falha, mudança e arquivo novo).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| ignorado que não se regenera segura | roteiro 1, 4, 7, 9, 10, 11; `test_ignorado_que_nao_se_regenera_fica` | arquivo vazio, pasta, repositório aninhado | passou |
| igual num commit enviado não segura | roteiro 2 e 8; `test_parecer_igual_ao_enviado_sai` | conteúdo exato | passou |
| diferente do enviado segura | roteiro 3; `test_parecer_diferente_do_enviado_em_um_byte_fica` | 1 byte | passou |
| só local não vale como enviado | `test_igual_a_um_commit_so_local_fica`, `test_igual_a_um_commit_local_ja_desfeito_fica` | commit não enviado | passou |
| o que se regenera não segura | roteiro 5 e 6; `test_bytecode_e_log_dos_hooks_saem` | só `__pycache__/*.pyc` e `.forge/run/` | passou |
| na dúvida, fica | testes de status, `ls-tree`, `hash-object`, link e nome não UTF-8 | falha de leitura | passou |
| faxina dos antigos usa a mesma regra | `test_faxina_dos_antigos_poupa_o_ignorado_e_apaga_o_enviado` | clone parado há 2 dias | passou |

## Cenários e resultado real
Teste à mão em pasta temporária, com HOME próprio, origin e `gh` falsos (ambiente dos testes do repositório), sobre o `git archive` da base `bdc2e194a` e do head. Nenhum `--limpar` nas cópias reais.

| Cenário | Base | Head |
|---|---|---|
| 1 parecer local não enviado | saiu | ficou |
| 2 enviado igual | saiu | saiu |
| 3 enviado e mudado em 1 byte | saiu | ficou |
| 4 `.env` | saiu | ficou |
| 5 só bytecode | saiu | saiu |
| 6 só log em `.forge/run/` | saiu | saiu |
| 7 log solto fora de `.forge/run/` | saiu | ficou |
| 8 bytecode, log e parecer igual juntos | saiu | saiu |
| 9 ignorado vazio | saiu | ficou |
| 10 pasta ignorada com arquivo | saiu | ficou |
| 11 repositório aninhado ignorado | saiu | ficou |
| 12 sem ignorado (controle) | saiu | saiu |

Cópias reais, só leitura (`status --ignored`): de 166 clones, 8 têm ignorado que passa a segurar, todos em `.forge/pareceres/`. Nenhum outro tipo de arquivo apareceu.

## Vermelho antes do verde
`forge-testes --vermelho bdc2e194a4fb048b2b4e87188f0e1ce67d9c0cf6 --modulos test_fechar_limpar_clone`, saída 0:

```
vermelho: base=bdc2e194a4fb head=9886cf233e48 módulos=test_fechar_limpar_clone (restrito por --modulos)
revertidos à base: bin/forge-fechar, changelog.d/v049-limpar-poupa-ignorado.md, docs/fechamento-integrador.md
contagem: não prova (passa na base)=16; prova (asserção)=11
```

Os 27 testes passam no head. Dos 16 novos, 11 caem na base; os outros 5 são regressão.

## Mutação (CI)
Os cinco jobs `mutação (specs do diff)` do head, lidos nos logs, com `base=bdc2e194a4fb048b2b4e87188f0e1ce67d9c0cf6`; nenhum sobrevivente:

| Spec em `tests/mutantes/` | Mortos |
|---|---|
| `v049-limpar-poupa-ignorado.json` | 8 de 8 |
| `v049-limpar-poupa-ignorado-2.json` | 8 de 8 |
| `v048-limpeza-mp6.json` | 8 de 8 |
| `v0474-mp6-disco-2.json` | 7 de 7 |
| `v048-fechar-git-neutro-3.json` | 6 de 6 |

A lista do pedido cobre as linhas de guarda mudadas no `bin/forge-fechar`.
