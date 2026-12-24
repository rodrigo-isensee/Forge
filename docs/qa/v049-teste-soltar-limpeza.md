---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-teste-soltar-limpeza
commit: 5d1e601e70656e6c9d5a2e0436a178465205c1a4
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-24
---
# QA: v049, PR 1701 (limpeza da pasta temporária no teste do jarvis)

Aprovado, sem achados (etapa E1.3687). O diff de código é `tests/test_jarvis_soltar.py` e o fragmento do changelog.

- ci: 5d1e601e70656e6c9d5a2e0436a178465205c1a4 verde

Lido nos check-runs do próprio sha: todos com sucesso, fora os de push na develop e a cobertura informativa, pulados.

**Afrouxamento real: não.** Nenhuma asserção, teste ou regra sai; não entra `skip`, repetição nem erro de limpeza ignorado, e filho que sobra passa a reprovar.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A limpeza só apaga a pasta depois do último filho | `test_a_limpeza_espera_o_filho_que_ainda_grava` | filho em outro grupo, ainda gravando | passou; cai sem a espera |
| Filho que não sai reprova, sem travar | `test_o_filho_que_nao_sai_derruba_o_teste` | teto da espera | passou; cai sem a espera e sem a asserção |
| Os casos que já existiam seguem verdes | os demais do módulo | n/a | passou (26 de 26, 41 s) |
| Nenhum pulado a mais | job `teto de pulados (python 3.12)` | n/a | `OK (skipped=1)` no head e na base `66bf0d274` |

## Vermelho antes do verde
O `forge-testes --vermelho` não serve de prova aqui: a correção está no próprio arquivo de teste, que ele mantém no head. A saída (rc=1) confirma só isso:

```
vermelho: base=66bf0d2740f2 head=f79f328318c6 módulos=test_jarvis_soltar (restrito por --modulos)
mantidos no HEAD: tests/test_jarvis_soltar.py
contagem: não prova (passa na base)=26
```

A prova foi feita em cópias descartáveis do head, cada uma sem uma das peças, com os dois testes novos em 10 voltas cada, parado e com 16 processos ocupando CPU:

| Cópia | Parado: quedas (grava / não sai) | Com carga: quedas (grava / não sai) |
|---|---|---|
| head | 0 / 0 | 0 / 0 |
| sem a linha que registra a espera | 10 / 10 | 10 / 10 |
| sem o `pass_fds` | 10 / 10 | 10 / 10 |
| sem a asserção do `esperar_filhos` | 0 / 10 | 0 / 10 |

Na cópia sem o `pass_fds`, rodando o caso que grava mais 8 vezes, apareceu uma vez o `OSError: [Errno 39] Directory not empty` na limpeza: é a queda que o PR corrige, reproduzida.

Janela de carga, `cpu.stat` do cgroup, do início ao fim das voltas: `usage_usec` 339936354026 para 341146209085, `nr_throttled` 834893 para 837917, `throttled_usec` 322852855667 para 324422446777.

## Dependência da carga
- **Com a espera:** nenhuma queda em 20 voltas por teste. O teste que grava só daria vermelho falso se o `gh` falso passasse do `timeout 20` do atalho, para um laço de cerca de 0,4 s.
- **Sem a espera:** o teste do filho que não sai cai sempre, sem depender de tempo. O que grava depende de o laço de 40 voltas durar mais que a limpeza; caiu em todas as voltas, com e sem carga.

## Não verificado
- Suíte e mutação completas: lidas no CI, não rodadas aqui.
- Os quatro mutantes de guardas dos atalhos que o corpo do PR diz morrerem com a limpeza nova: tentei rodar pelo `forge-mutante`, que não chegou a executar (CPU acima do teto e, depois, fila do `R-TETO`). Não afeta o veredito: o diff não muda guarda nem tira asserção, e o pedido não declara mutante novo.
- A contagem de 5 quedas em 260 voltas é medida do autor.
