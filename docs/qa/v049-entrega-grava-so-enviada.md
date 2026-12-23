---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-grava-so-enviada
commit: e6f68abaf3a299c32ebfc805a41ece4bbde690ce
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-22
---
# QA: v049-entrega-grava-so-enviada (PR 1666, E1.3419)

- ci: e6f68abaf3a299c32ebfc805a41ece4bbde690ce verde
Lido dos check-runs do commit: concluídos com sucesso ou pulados por desenho (push na develop, cobertura informativa). A suíte em 10 partes roda no Python do CI.

## Parecer
Aprovado. A gravação só acontece com o head na ponta da branch lida no `origin`; as três formas que não gravam linha nova seguem sem depender dele. Nenhum achado novo de QA. Os recomendados dos pareceres de review e de segurança não se repetem aqui.

**Afrouxamento real: não.** O diff de `fdfd46634` a `e6f68abaf` acrescenta uma recusa e cinco testes; nenhuma guarda, teste ou mutante sai.

Os commits de `e6f68abaf` até `9ff83547a` só acrescentam `docs/reviews/v049-entrega-grava-so-enviada.md` e `docs/security/v049-entrega-grava-so-enviada.md` (`git diff --stat`, 95 linhas novas).

## Plano
Correção sem especificação nova, sem plano antecipado. As obrigações vêm do brief e da etapa E1.3406. Bordas: sem `origin`, branch apagada, só tag, origin à frente, envio a outra branch, novo envio depois da recusa, recusa somada a outra reprovação. Permissão e acessibilidade: `n/a` (linha de comando).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 head enviado grava, uma vez | `test_cumpriu_grava_uma_vez` | gravação repetida | passou |
| CA-2 sem envio (ref local igualada) não grava, sai 1 e diz o motivo | `test_ref_local_igualada_sem_envio_nao_grava` | ref forjada | passou |
| CA-3 origin sem resposta não grava | `test_origin_sem_resposta_nao_grava`, sonda sem `origin` | leitura não conferida | passou |
| CA-4 branch ausente no origin não grava | sondas: apagada com rastreio, só tag, outra branch | nome exato em `refs/heads/` | passou |
| CA-5 ponta diferente não grava | `test_ponta_do_origin_diferente_do_head_nao_grava`, sonda origin à frente | atrás e à frente | passou |
| CA-6 `--sem-gravar` e `--so-leitura` não dependem do origin | `test_sem_gravar_e_so_leitura_nao_dependem_do_origin` | as duas formas | passou |
| CA-7 head já gravado sai 0 sem o origin | `test_head_ja_gravado_sai_0_sem_o_origin` | linha única | passou |

## Cenários e resultado real
Local em Python 3.14.

- Classe `Entrega` de `tests/test_selo_e_entrega.py`: `Ran 19 tests in 77.563s`, `OK`.
- Sondas minhas, fora do repositório, sobre o comando inteiro: `Ran 7 tests`, `OK`. Toda recusa saiu 1, sem linha gravada, com a linha `gravação:`; depois do envio, a mesma entrega gravou o head.

### Vermelho antes do verde
1. `bin/forge-testes --vermelho fdfd466349886eeeabff3845c584e0db0c533da9 --modulos test_selo_e_entrega`, 1.ª rodada, terminou com:

```
contagem: não prova (passa na base)=237; prova (asserção)=3
```

Guardei só o fim dessa saída (sem o cabeçalho e sem as três linhas que provam). A 2.ª rodada, para recuperá-las, estourou o prazo de 600 s por cópia e saiu `sem veredito`; não vale como vermelho nem como verde.

2. Para nomear os testes, repeti à mão: clone descartável, `bin/forge-check` trocado pelo da base, os cinco testes novos:

```
test_ref_local_igualada_sem_envio_nao_grava ... FAIL   (AssertionError: 0 != 1)
test_origin_sem_resposta_nao_grava ... FAIL            (AssertionError: 0 != 1)
test_ponta_do_origin_diferente_do_head_nao_grava ... FAIL (AssertionError: 0 != 1)
test_sem_gravar_e_so_leitura_nao_dependem_do_origin ... ok
test_head_ja_gravado_sai_0_sem_o_origin ... ok
Ran 5 tests in 19.298s
FAILED (failures=3)
```

Os dois que passam na base guardam o comportamento que não podia mudar, e a guarda deles contra o excesso é a mutação.

### Mutantes declarados (`tests/mutantes/v049-entrega-grava-so-enviada.json`)
Não rodei localmente: a delegação desta etapa deixa a mutação no CI. Saída do job `mutação (specs do diff)` do commit revisado (job 158137627594), sem os identificadores:

```
base=fdfd466349886eeeabff3845c584e0db0c533da9 mb=fdfd466349886eeeabff3845c584e0db0c533da9 rev=2588d35c17768175c8452bc4ecbe605e261f2075
morreu · bin/forge-check:13336
morreu · bin/forge-check:13338
morreu · bin/forge-check:13340
morreu · bin/forge-check:13417
morreu · bin/forge-check:13418
morreu · bin/forge-check:13418
```

`bin/forge-mutante --cobertura --base fdfd46634…`, rodado por mim: as cinco condições mudadas saem `coberta` (13336, 13338, 13340, 13417, 13418). Conferi a lista contra o diff: nenhuma linha de guarda mudada ficou sem mutante.
