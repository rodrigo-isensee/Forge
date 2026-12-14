---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-z10-registra-recusa
commit: 32d9921283bd7a3e6339c3eee60af9b729655004
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049 (PR 1480, recusa da branch ocupada no recusas.log, E1.2121)

1ª rodada, head 692888e4 (o head remoto da branch já traz o parecer de segurança f56f672f, só documentação). Escopo: o diff contra a develop 86caa009: `hooks/agentes.py` (uma chamada nova em `recusar_branch_ocupada` e `branch` no conjunto fechado de motivos), os dois testes novos de `tests/test_hooks_agentes_autor.py`, a spec de mutantes e o fragmento do changelog. Sem especificação de UX nem API: as obrigações são as do pedido (E1.2117) e a RN-6 do R-TETO.

- ci: 32d9921283bd7a3e6339c3eee60af9b729655004 verde

CI do `commit:` (head 32d99212, run 49299218755, mesmo sha) lido em `gh pr checks 1480`: bateria, as 10 partes da suíte, instalação, passos, pareceres e verificações longas, todos pass; só jobs de push na develop em skipping. A suíte inteira não foi rerrodada aqui (R-QA).

Revalidação da volta 1 (delta 3e69439e..32d99212): o A1 do parecer anterior está resolvido (teste da falha calada compara a mensagem exata) e o mutante do print no `except` morre. Detalhes em "Revalidação" abaixo.

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| a recusa da branch ocupada grava linha do R-TETO com `motivo=branch` | `test_recusa_da_branch_ocupada_entra_no_recusas_log` | forma exata da linha, `ativos=2`, sem o nome da branch | passou; cai na base (erro) |
| a recusa fica igual (rc 2, mesma mensagem) | o mesmo teste (rc e trecho da mensagem) | rc 2 | passou |
| falha de gravar continua calada | `test_falha_de_gravar_a_recusa_da_branch_fica_calada` | `recusas.log` como pasta | passou; agora compara a mensagem exata (A1 resolvido); o mutante do print morre |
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

## Revalidação (volta 1, delta 3e69439e..32d99212)
Delta: `tests/test_hooks_agentes_autor.py` (o teste da falha calada compara a mensagem exata, com a hora do relógio fixo) e o mutante do print no `except` na spec. `hooks/agentes.py` não mudou.

- `python3 -m unittest tests.test_hooks_agentes_autor` no head: 19 testes OK.
- Mutante do print (sonda do A1): `bin/forge-mutante` recusou por carga (`o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado`). Troca à mão numa cópia limpa do head: o `pass` do `except` de `registrar_recusa` virou um `print` de "extra na falha" no stderr. O teste `test_falha_de_gravar_a_recusa_da_branch_fica_calada` caiu (FAILED, failures=1; a diferença mostra a linha extra) e o módulo inteiro também (failures=1). Morreu. Os outros três mutantes da spec não mudaram (produção igual) e seguem mortos pela rodada anterior.
- Janela de carga (cgroup `cpu.stat`): início usage_usec 20555976744, throttled_usec 5848414968; fim usage_usec 20669750812, throttled_usec 5853068930.

## Resumo
Aprovado. O único achado (A1) está resolvido e o mutante que o provava morre. Sem bug aberto e sem achado.
