---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-teste-erro-interno-sem-versao
commit: 6d4de9a7f86c7b4f0f2ef4e4e8218bf39c864487
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-25
---
# QA: v052 E900.174 (PR 1757, teste do erro interno sem depender do limite de recursão)

afrouxamento real: não. O diff contra a develop muda só `tests/test_hooks_pesado.py` (um teste) e um fragmento de changelog. As três afirmações continuam (saída sem vez, classe do erro no aviso, um registro no `erros.log`), com outra classe de erro que também não é ValueError nem OSError.

Respostas: o teste passa no 3.14.4 com os quatro limites de pilha testados. Os dois mutantes declarados para esta guarda NÃO foram provados.

## Critério, teste e resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E900.163: igual com qualquer limite de pilha | o teste de erro de outra classe, em ErroInternoNaRodada | pilha de 1 MiB a ilimitada | passou |
| E900.163: igual nas versões do Python | o mesmo | 3.12 (CI) e 3.14.4 (local) | passou; no 3.15.2 o módulo não carrega por `unittest` |
| Ainda reprova o defeito | mutantes de `tests/mutantes/v049-rodada-erro-interno-sem-vez-2.json` | captura e vigia do registro | não provado |

## Cenários e resultado
- `ErroInternoNaRodada` no 3.14.4: 8 testes, OK.
- Teste novo com `ulimit -s` 1024, 8192, 65536 e unlimited: OK nos quatro.
- Vermelho antes do verde, com o teste da develop e79e0c23a (extraído por `git archive`): com pilha 8192 passa; com unlimited falha, `AssertionError: 'sem a vez: erro interno (RecursionError)' not found in 'R-TETO: sem a vez: erro interno (JSONDecodeError), ...'`. O `forge-testes --vermelho` não se aplica: o diff não tem implementação para voltar à base.
- Python 3.15.2: o módulo falha na carga com `AttributeError` (`load_module`), num import fora do diff. A rodada anterior, não publicada, sondou o hook em projeto de brinquedo no 3.14.4 e no 3.15.2 e obteve OverflowError com saída 4; não repeti a sonda, e `hooks/pesado.py`, o teste e a spec são iguais entre aquele head e este.
- Junção da develop: o diff da entrega tem o mesmo `git patch-id` antes e depois.
- `sys.setrecursionlimit` não foi variado: o hook roda em processo próprio.

## Mutantes
- O check `mutação (specs do diff)` do head não os cobre: o registro diz `sem spec de mutação no diff: nada a provar`.
- Uma tentativa local, recusada (rc=2), sem nova tentativa:

```
forge-mutante: o semáforo da máquina saiu 3 e a máquina está acima do teto: CPU estrangulada no cgroup. Nada foi executado; tente de novo quando os processos deste container usarem menos CPU.
```

- Nenhum dos dois mutantes foi morto nem sobreviveu. A leitura indica que o da captura cairia (OverflowError não deriva de ValueError nem de OSError), mas leitura não é prova. O diff não muda linha de guarda.

## CI
- ci: 6d4de9a7f86c7b4f0f2ef4e4e8218bf39c864487 verde

Check-runs lidos neste sha: as 10 partes da suíte no 3.12, instalação no 3.14, catraca, teto de pulados, `bateria (passos)`, `bateria (verificações longas)`, `bateria (python 3.14)` e as duas mutações concluídos com sucesso; os de push na develop e a cobertura, pulados.

## Parecer
Aprovado, com a ressalva de que a morte dos dois mutantes não foi provada.
