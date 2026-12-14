---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-z10-registra-recusa
commit: 692888e43b7cd3af2660569f36a0fad80b856158
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049 (PR 1480, recusa da branch ocupada no recusas.log, E1.2121)

1ª rodada, head 692888e4 (o head remoto da branch já traz o parecer de segurança f56f672f, só documentação). Escopo: o diff contra a develop 86caa009: `hooks/agentes.py` (uma chamada nova em `recusar_branch_ocupada` e `branch` no conjunto fechado de motivos), os dois testes novos de `tests/test_hooks_agentes_autor.py`, a spec de mutantes e o fragmento do changelog. Sem especificação de UX nem API: as obrigações são as do pedido (E1.2117) e a RN-6 do R-TETO.

- ci: 692888e43b7cd3af2660569f36a0fad80b856158 verde

CI do `commit:` lido nos check-runs do sha (a bateria, as 10 partes da suíte, a instalação, os passos, os pareceres e as verificações longas, todos success); o que não está verde são só as duas `catraca`, que esperam parecer e rótulo. A suíte inteira não foi rerrodada aqui (R-QA).

## Achados
- A1 (bloqueante) tests/test_hooks_agentes_autor.py:150 · o teste da falha calada não pega texto extra impresso na falha: comparar duas execuções que falham deixa passar um print no `except` de `registrar_recusa`, pois sai nos dois lados. Provado, a sonda sobreviveu. Compare com a mensagem esperada exata.

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| a recusa da branch ocupada grava linha do R-TETO com `motivo=branch` | `test_recusa_da_branch_ocupada_entra_no_recusas_log` | forma exata da linha, `ativos=2`, sem o nome da branch | passou; cai na base (erro) |
| a recusa fica igual (rc 2, mesma mensagem) | o mesmo teste (rc e trecho da mensagem) | rc 2 | passou |
| falha de gravar continua calada | `test_falha_de_gravar_a_recusa_da_branch_fica_calada` | `recusas.log` como pasta | passou, mas ver A1: não guarda a calada, só a mesma saída nos dois lados |
| nunca o nome da branch no log | asserção `assertNotIn("melhoria", ...)` mais a sonda de borda abaixo | nome com quebra de linha, escape, crase, não ASCII, 5000 caracteres | passou |

## Cenários e resultado real
**Vermelho antes do verde** (`bin/forge-testes --vermelho 86caa009 --modulos test_hooks_agentes_autor`), no head 692888e4:
```
vermelho: base=86caa0097429 head=692888e43b7c módulos=test_hooks_agentes_autor (restrito por --modulos)
revertidos à base: changelog.d/v049-z10-registra-recusa.md, hooks/agentes.py
tests.test_hooks_agentes_autor.Autores.test_recusa_da_branch_ocupada_entra_no_recusas_log · H=ok · B=erro · prova (exceção)
tests.test_hooks_agentes_autor.Autores.test_falha_de_gravar_a_recusa_da_branch_fica_calada · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=18; prova (exceção)=1
```
O teste da linha fica vermelho na base. O da falha calada passa na base por natureza (guarda de comportamento que já existia), e é por isso que a mutação abaixo decide o valor dele.

**Mutantes da spec** (`tests/mutantes/v049-z10-registra-recusa.json`). O `bin/forge-mutante` não rodou: `forge-mutante: o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado`. Por isso rodei à mão, num script Python em cópia descartável (de e para da spec, um por vez, `PYTHONDONTWRITEBYTECODE=1`), cada um com o teste declarado:
```
mutante da chamada em hooks/agentes.py:1320 (sem registrar)   ocorrencias_de=1 rc=1 MORREU (errors=1)
mutante do motivo em hooks/agentes.py:1466 (fora do conjunto)  ocorrencias_de=1 rc=1 MORREU (errors=1)
mutante do ativos= em hooks/agentes.py:1320 (campos vazios)    ocorrencias_de=1 rc=1 MORREU (failures=1)
```
Os três morrem. A cobertura (`bin/forge-mutante --cobertura --base 86caa009`) não listou condição mudada sem mutante: o diff só adiciona uma chamada e um item de conjunto, nenhuma condição. Sem a saída oficial do `bin/forge-mutante` (carga da máquina), a conferência da rodada fica para o CI ou para uma 2ª rodada com a carga baixa.

**Sonda do achado A1** (mesma cópia descartável): troquei o `pass` do `except` de `registrar_recusa` por `print('extra na falha', file=sys.stderr)` e rodei o teste da falha calada: rc 0, OK, sobreviveu. Com `raise` no lugar, o teste cai (erro), então ele pega exceção vazando, mas não texto. Correção do autor: afirmar a mensagem exata esperada (o texto da recusa com a pasta trocada), em vez de comparar com a execução de referência que também falha.

**Casos de borda** (chamando `recusar_branch_ocupada` sobre pasta temporária, o código de saída e o log):
- `recusas.log` como pasta: rc 2, mensagem igual, nada vazou.
- Sem permissão: a máquina roda como root, que ignora o `chmod`, então a recusa real de acesso não foi provada; simulei a falha com `os.open` levantando `PermissionError`: rc 2, só a mensagem da recusa no stderr. Lacuna declarada.
- `recusas.log` como link para um arquivo fora: rc 2 e o alvo intacto (`intacto`).
- `recusas.log` como fila nomeada: rc 2, sem travar. Pasta do estado inexistente: rc 2.
- Várias recusas seguidas (5): rc 2 todas, 5 linhas, uma por recusa.
- Nome de branch com quebra de linha e texto forjado (`motivo=teto`), escape ANSI, `$(...)`, crase, `ç` e 5000 caracteres: 3 linhas, todas iguais e só ASCII, sem o nome nem o texto forjado em nenhuma.

**Testes rodados aqui:** `python3 -m unittest tests.test_hooks_agentes_autor`: 19 testes OK. `python3 -m unittest tests.test_forge.AntiDuplicacao`, sem `-I`: 2 testes OK.

## Resumo
Comportamento certo e bem guardado no que registra (rc, mensagem, forma da linha, sem o nome da branch, três mutantes mortos). Um bloqueante: o teste da falha calada não distingue texto extra na falha (A1). Sem bug de produto aberto; o código não imprime nada no `except`, então o defeito é do teste. Depois da correção do teste, reteste só o delta (`forge-check parecer delta`).
