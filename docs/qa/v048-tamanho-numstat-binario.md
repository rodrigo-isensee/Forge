---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-tamanho-numstat-binario
commit: 5d076f3340b16c8cd884a29c395e97a9ef4e2ce8
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 E14.1156 (PR 1113, binário e `-diff` no numstat contam acima do teto)

Código testado: `5d076f3` (head da branch, diff contra a develop `223f4d8`). Cópia `~/.forge-contrib/wt/v048-tamanho-numstat-binario-qa-engineer`.

- ci: 5d076f3340b16c8cd884a29c395e97a9ef4e2ce8 verde

`gh pr checks 1113`: todos os checks do head verdes (suíte 3.12 partes 1 a 10, python 3.14, instalação, verificações longas, pareceres, teto de pulados, árvore já provada); `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes, que o brief exclui.

## Critério → teste → resultado
| Critério (escopo) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Arquivo de código com `-`/`-` no numstat vale o teto+1 (151) | `Funcoes.test_binario_fora_do_codigo_fica_fora_e_no_codigo_passa_do_teto` | `-` em código = 151; dois arquivos = 302 | passou |
| `-` só no mais ou só no menos também vale 151 | mesmo teste (`("2","-")`, `("-","2")`) | cada lado do `and` | passou |
| Binário fora do código segue sem contar | mesmo teste + `test_so_codigo_conta_e_binario_fica_fora` | `assets/logo.png` = 0 | passou |
| Abuso: `.gitattributes` com `bin/app -diff` e 400 linhas não escapa | `NaAbertura.test_codigo_marcado_sem_diff_no_gitattributes_recusa` | recusa `R-REVIEW: 151 linhas` e passa só com `teto: excedido, 151 linhas, <motivo>` | passou |
| Callers (`forge-check` 1313/1543/1569/1588, `forge-fechar` 1703) usam a mesma função | leitura do grep, sem mudança neles | n/a | conferido |

## Vermelho antes do verde
`bin/forge-testes --vermelho 223f4d83a7b23d77bb96b14d4b1d0ffefaeb9e3f --modulos tests.test_forge_tamanho`:
```
vermelho: base=223f4d83a7b2 head=5d076f3340b1 módulos=test_forge_tamanho (restrito por --modulos)
tests.test_forge_tamanho.NaAbertura.test_codigo_marcado_sem_diff_no_gitattributes_recusa · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=41; prova (asserção)=2
```
Dois testes provam (o de abuso e o novo de `Funcoes`); nenhum cai no head.

## Mutantes (`R-QA`)
Lista conferida contra o diff: as linhas de guarda mudadas (`if not e_codigo`, `if mais.isdigit() and menos.isdigit()`, `+= LINHAS_SEM_CONTAGEM`, a constante) têm mutante M1 a M5; `forge-mutante --cobertura --base 223f4d8` lista 29 e 31 como cobertas.
```
bin/forge-mutante tests/mutantes/v048-tamanho-numstat-binario.json   (exit 0)
M1 · morreu · bin/forge_tamanho.py:29
M2 · morreu · bin/forge_tamanho.py:31 · (erro) o teste declarado deu erro sob o mutante e passa sem ele
M3 · morreu · bin/forge_tamanho.py:31 · (erro) o teste declarado deu erro sob o mutante e passa sem ele
M4 · morreu · bin/forge_tamanho.py:34
M5 · morreu · bin/forge_tamanho.py:12
bin/forge-mutante tests/mutantes/v0474-h1-ferramenta.json   (exit 0; M1 e M2 realinhados)
M1 · morreu · bin/forge_tamanho.py:29
M2 · morreu · bin/forge_tamanho.py:29
M3 · morreu · :40   M4 · morreu · :55   M5 · morreu · :15   M6 · morreu · :116   M7 · morreu · :125   M17 · morreu · :50
```
Nenhum sobrevivente. Sem mutante equivalente declarado.
