---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-pareceres-recalcula
commit: 5c29fa39dba83a85053c96ebf11614fdcb15150d
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-15
---
# QA: v049, E1.2273 (PR 1501: pareceres.yml reexecuta o job de pareceres no evento status)

- ci: 5c29fa39dba83a85053c96ebf11614fdcb15150d verde

`commit:` é o do meu commit de teste (5c29fa39), em cima do código revisado 28d1f8e3 (o Revisar-sha; o diff entre os dois é só o arquivo de teste novo e os pareceres). `gh pr checks 1501` no 5c29fa39: tudo verde fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo. O run do 28d1f8e3 (49449095479) também fechou em success.

## Achados
- A1 (bloqueante) .github/workflows/pareceres.yml:51 · confirmo o A1 do devops e do review: o run é buscado por `head_sha` do status (o Revisar-sha, ancestral do head), e o teste não pega, porque o `gh` falso responde a qualquer `head_sha` (tests/test_pareceres_recalcula.py:20). Resolver o PR pelo sha e buscar o run pelo head do PR.
- A2 (bloqueante) tests/mutantes/v049-pareceres-recalcula.json:6 · confirmo o A2 do review: `bin/forge-mutante --conferir --base 8790562b` sai com erro; M1 a M6 repetem ids de apoio-cpu-periodo-zero, brief-cache-modulo e brief-gerar-cache. Renomear com prefixo próprio (nos 6, e em `tests/mutantes/`).
- A3 (recomendado) tests/test_pareceres_recalcula.py:63 · confirmo o A3 do review: na correção do A1, o `gh` falso deve responder ao run só pelo head do PR e ao `commits/<sha>/pulls`, com o par ancestral/head; mutante novo por linha de guarda nova (`forge-mutante --cobertura`).

## Prova de que o teste novo cai sem a implementação (vermelho antes do verde)
`bin/forge-testes --vermelho 8790562b --modulos test_pareceres_recalcula`:
```
vermelho: base=8790562bdc5e head=8beb2de9928b módulos=test_pareceres_recalcula (restrito por --modulos)
revertidos à base: .github/workflows/pareceres.yml, changelog.d/v049-pareceres-recalcula.md, docs/devops/..., docs/reviews/..., docs/security/...
mantidos no HEAD: tests/mutantes/v049-pareceres-recalcula.json, tests/test_pareceres_recalcula.py
(8 testes) · H=ok · B=erro · prova (API ausente)
contagem: prova (API ausente)=8
```
Os 8 testes provam: na base o arquivo `pareceres.yml` não existe e todos caem; no head todos passam. Observação: o vermelho é de arquivo ausente, não de comportamento errado; o que prova o comportamento são os mutantes (abaixo).

## Mutantes M1 a M6: sem veredito nesta rodada
`bin/forge-mutante tests/mutantes/v049-pareceres-recalcula.json` não executou nada (duas tentativas, com 45 s entre elas):
```
pesado: semáforo indisponível no sandbox (pasta da máquina não grava): a vez é do PreToolUse da chamada externa
forge-mutante: o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado
```
Não contornei o semáforo à mão. Mutante sem rodar não aprova: na volta, rodar a spec renomeada (A2) com `--base 8beb2de9`. O CI do PR roda `mutação (specs do diff)` verde para a spec, e a cobertura (`--cobertura --base 8790562b`) deu 6 de 6 condições cobertas (review). Nenhum desses dois vale como "morreu" por mutante.

## O que acrescentei: `tests/test_pareceres_recalcula_jq.py` (commit 5c29fa39)
O `gh` falso ignora o `--jq`; a guarda de fork (A1 da segurança) e o `FILTRO_JOB` (A2) não rodavam em teste (A4 do devops). O arquivo novo extrai os dois filtros do próprio yml e roda `jq` real (jq 1.8.1; sem `jq` o teste falha, não pula) sobre JSON no formato da API:
- run do próprio repositório sai `77 completed`; fork, `head_repository` nulo, lista vazia e repositório de nome parecido (`o/r2`) saem vazios;
- job de pareceres vermelho, ou agregador "falta parecer" verde, devolve o id (também com a ordem trocada); tudo verde, job ausente, lista vazia, agregador de espera vermelho, job pulado e nome parecido não devolvem nada.

Verde: `python3 -m unittest tests.test_pareceres_recalcula_jq tests.test_pareceres_recalcula` = 12 testes, OK. Sanidade à mão no yml (revertida com `git checkout`, não é `forge-mutante`): trocar `==` por `!=` na guarda de fork derruba 4 casos; `failure` por `success` no job, 3; trocar a condição do agregador por `true`, 3; `select(.name == ...)` por `!=`, 6.
Ao testar achei um caso meu irreal (job de pareceres sem conclusão) que o filtro devolve: não acontece, porque o run só chega ao filtro com `completed`; tirei o caso.

## Critério → teste → resultado
O pedido não tem `CA-n` de UX; as obrigações são as do cartão VEL-PARECERES-RECALCULA, lidas do comentário do yml e da spec de mutantes.
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| só parecer verde reexecuta, só os 4 contextos | test_status_que_nao_e_parecer_ou_nao_e_verde_nao_chama_nem_a_api | `parecer-review-x`, pending, failure, error | passou |
| reexecuta só o job de pareceres do run do head | test_parecer_verde_reexecuta_so_o_job... | o run achado por `head_sha` do status | passou, mas fixa o defeito (A1) |
| run em andamento, sem run, sem job: não posta | test_sem_run_run_em_andamento... | `in_progress`, `queued`, vazio | passou |
| API falha ou id fora da forma: vermelho sem POST | test_falha_da_api_ou_id_fora_da_forma... | `5; rm -rf /`, `abc` | passou |
| só repositório próprio (guarda de fork) | test_run_de_fork_ausente_ou_lista_vazia... (novo) | fork, nulo, nome parecido | passou |
| filtro do job de pareceres | test_job_de_pareceres_vermelho... e test_job_verde_pendente... (novos) | 3 + 6 formas | passou |
| gatilho só `status`, permissão mínima, um job por head | 3 testes estáticos | `actions: write` uma vez | passou |
| run do head quando o status está num ancestral | nenhum | status em ancestral do head | falta (A1, A3) |

## Parecer
Reprovado. A1 é o defeito do fluxo comum (Z10), com a prova S1 do review no #1438; A2 é saída de ferramenta. Os recomendados de segurança (A1 e A2) e devops (A2, A3, A5, A6) seguem nos pareceres de origem: os de segurança A1 e A2 ficam cobertos pelo teste novo; não os repito. Na volta: corrigir A1, renomear os ids (A2), rodar `forge-mutante` completo e `--cobertura` sobre a guarda nova, e reexecutar o vermelho do teste do A1 contra o código atual (deve cair).
