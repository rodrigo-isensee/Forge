---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-teste-semaforo-rodada-estavel
commit: dbf6d83db0b1d33a67b1cc724ea418f25cd58412
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-23
---
# Review de segurança: v049 (E1.3512), teste da vez do semáforo estável (PR 1686)

Escopo lido: `git diff 1976c763..dbf6d83d` toca só `tests/test_semaforo_rodada.py` (um teste) e o fragmento do changelog. `hooks/`, `bin/`, `tests/mutantes/`, `tests/config.json` e `tests/catraca.py` não mudam.

Afrouxamento real: não. Nenhuma garantia do semáforo deixou de ser provada.

Gatilhos: nenhum arquivo de gatilho no diff; parecer pedido porque o teste prova um controle do Forge (`hooks/pesado.py`)

- ci: dbf6d83db0b1d33a67b1cc724ea418f25cd58412 verde

## Achados

## Sondas

## Detalhe dos achados
Sem achado. Garantia por garantia:

| Garantia | Antes | Agora |
|---|---|---|
| A rodada filha não espera a vez de quem a lançou (`hooks/pesado.py:483`) | `< 3` s | o mesmo `< 3` s, e a vez segue com o pid 4242 e o uso `t1` |
| De outra sessão, a vez se espera | `>= 3` s | o mesmo `>= 3` s, com o mesmo pid 5151 |
| O `pre` pegou a vez | suposto | conferido em `pesado.json` antes de medir |
| A cadeia de pais (`e_ancestral`) | `test_ancestral_segue_os_pais_do_proc` | sem mudança |

- **Pid da rodada filha:** passou de 4242 (o do `pre`) para 5151. Não tira prova da regra da mesma sessão (`mesma_sessao`): com a guarda de `hooks/pesado.py:483` ativa, a rodada filha já saía antes de chegar a ela. Pela leitura do código, com essa guarda desligada o teste antigo passava no `< 3` pela mesma sessão e só caía no controle; o novo cai direto no `< 3`. É mais rígido.
- **Mutante da guarda:** o trecho que `tests/mutantes/v048-semaforo-agentes.json` troca em `hooks/pesado.py:483` segue igual e aponta para este teste. Não rodei o mutante.
- **Pasta `t1` fixa:** só acrescenta a condição que derrubava o teste ao acaso; o evento de cada passo é montado inteiro, sem troca de texto no `cwd`.

Provas locais no head: o teste mudado e `test_ancestral_segue_os_pais_do_proc` passam (2 de 2); o teste mudado passa também com a pasta temporária de nome `base-t1-x`. CI do head (run 51417305829): suíte 10 de 10, instalação, mutação das specs do diff e catraca verdes; só `bateria (espera parecer)` pendente, à espera dos pareceres.

## Riscos aceitos e ferramentas
Nenhum risco aceito. A varredura de segredos local não rodou (ferramenta ausente no PATH); na leitura, o diff não traz credencial nem configuração.
