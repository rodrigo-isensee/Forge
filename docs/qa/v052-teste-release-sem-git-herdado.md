---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-teste-release-sem-git-herdado
commit: 18b3616c9a42b118b3b1e9684388cf65b54aebd3
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-25
---
# QA: v052, teste da checagem de release sem o git herdado (E900.153, PR 1753)

**Há afrouxamento real: não.** Comparado com a develop, nenhuma asserção saiu ou mudou, nenhum script nem regra foi tocado, e há um teste a mais. Mudam `tests/test_conferir_release.py` e o fragmento de changelog.

- ci: 18b3616c9a42b118b3b1e9684388cf65b54aebd3 verde

Lido nos check-runs do commit: suíte em 10 partes e demais passos concluídos com sucesso; os `skipped` são os de push na develop e a cobertura informativa.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Sem o conserto o teste novo falha; com ele, passa | cópia sem o `env=` na chamada de `Comportamento.roda` | `GIT_DIR` herdado | passou |
| O arquivo passa com e sem `GIT_DIR` herdado | arquivo inteiro nos dois ambientes | ambiente limpo e herdado | passou |
| Vale dentro de um hook do git | `pre-commit` real em repositório de brinquedo, na árvore principal e em worktree ligada | `GIT_DIR`, `GIT_INDEX_FILE`, `GIT_PREFIX` | passou |
| O tempo do módulo não cresce demais | 5 rodadas alternadas, base e head | n/a | passou |
| O corpo do PR explica a falta de mutante | leitura do corpo e de `bin/forge-mutante` | n/a | passou |

## Cenários e resultado real
O valor de `GIT_DIR` foi só no ambiente do processo filho e apontava para repositório descartável.

| Árvore | `GIT_DIR` | Arquivo inteiro |
|---|---|---|
| head | ausente | 18 testes, OK |
| head | herdado | 18 testes, OK |
| head sem o `env=` | ausente | 18 testes, 1 falha (o teste novo) |
| head sem o `env=` | herdado | 18 testes, 3 falhas (o teste novo e 2 de `Comportamento`) |
| base | ausente | 17 testes, OK |
| base | herdado | 17 testes, 2 falhas (as 2 de `Comportamento`) |

A conta do PR (2 falhas antes, 0 depois) confere. O repositório apontado por `GIT_DIR` ficou igual, byte a byte, antes e depois das rodadas diretas.

Dentro do hook real, o head passou nas duas formas (18 testes, OK) e a cópia sem o `env=` falhou nas duas. A base falhou só na worktree ligada, onde o git exporta `GIT_DIR`; na árvore principal ele não o exporta, e a base passa. Os commits do brinquedo saíram só com o arquivo deles e as branches não mudaram.

## Vermelho antes do verde
`bin/forge-testes --vermelho 976351fa0a14277a0733fe2989931b7c0443991b --modulos test_conferir_release` saiu 1. É o esperado aqui: o conserto está no próprio arquivo de teste, que a ferramenta mantém no head, então não há o que voltar à base. A prova do vermelho é a linha "head sem o `env=`" acima.

```
vermelho: base=976351fa0a14 head=b63032af3f40 módulos=test_conferir_release (restrito por --modulos)
revertidos à base: changelog.d/v052-teste-release-sem-git-herdado.md, docs/reviews/v052-teste-release-sem-git-herdado.md, docs/security/v052-teste-release-sem-git-herdado.md
mantidos no HEAD: tests/test_conferir_release.py
contagem: não prova (passa na base)=18
nenhum teste prova a mudança.
```

## Tempo do módulo
Sem `GIT_DIR`, mediana de 5 rodadas: 1,75 s na base e 2,72 s no head (faixas 1,67 a 4,70 s e 2,49 a 6,86 s). O acréscimo de cerca de 1 s é o da segunda rodada de `Comportamento` no processo filho, e é aceitável. O prazo do filho é de 120 s, com folga.

Janela de carga (`cpu.stat`, sem `cpu.pressure` neste kernel, 4 CPUs): `nr_periods` 3747 para 4635 e `nr_throttled` 173 para 766 entre o início e o fim das sondas. Houve estrangulamento de CPU, por isso os valores valem como comparação, não como tempo absoluto.

## Mutante
Não há spec, e o corpo do PR explica: o `forge-mutante` não muta arquivo de teste (`bin/forge-mutante`, `validar_caminho`), e no lugar o teste novo foi visto falhar sem o `env=`. Essa prova foi refeita aqui. `forge-mutante --cobertura` não listou linha de guarda sem mutante.

## Outras rodadas
- `python3 -m unittest tests.test_ambiente_git`: 34 testes, OK (Python 3.14.4).
- Suíte inteira: só no CI, citado acima.
- `forge-check pr --previo`: não cumprido, por ordem.
