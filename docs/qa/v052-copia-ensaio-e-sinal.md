---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-copia-ensaio-e-sinal
commit: ffb4674800e0339d0c3f744b716f85c115f14b36
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-30
---
# QA: v052, ensaio da limpeza de cópias (E900.1078, PR 1993)

Aprovado. Revalidação só do que mudou desde `6a97cac74`: o merge da develop resolveu um conflito numa linha de `tests/test_testes_tocados.py`, e a lista de `bin/forge-copia` ficou com os dois testes.

- ci: ffb4674800e0339d0c3f744b716f85c115f14b36 verde

afrouxamento real: não. A resolução soma as duas entradas da lista: nenhum teste deixa de ser escolhido e nenhum controle muda.

## Delta (E900.1078)

`forge-check parecer delta` aponta no domínio só `tests/test_testes_tocados.py`. Contra a base `15d93b6c4`, a única diferença do arquivo é a entrada `test_copia_ensaio_e_sinal`; `test_agentes_copia_por_link`, da develop, está mantido.

| Conferência | Resultado real |
|---|---|
| `planejar(["bin/forge-copia"])` | `dirigido`, 30 módulos, com `test_agentes_copia_por_link` e `test_copia_ensaio_e_sinal` |
| `python3 -B -m unittest discover -s tests -p test_testes_tocados.py` | 256 testes, OK, 1 pulado pelo sandbox (`/proc` de outro namespace de pid) |
| `gh pr checks 1993` no head | suíte (10 partes), mutação (specs do diff), catraca e instalação verdes; pendente só `bateria (espera parecer)` |

O que segue é o resultado da revalidação anterior, sobre `6a97cac74`, e não foi refeito.

## Critério → teste → resultado

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: o ensaio não grava nada na cópia | CT-01 | objeto, ref e config; tamanho e data | passou |
| CA-2: ensaio e rodada real dão o mesmo veredito | CT-02 | cópia que sai e que fica, com e sem PR, `--enviadas` | passou |
| CA-2: pasta temporária que o ensaio não usa (A1) | CT-05 | `:` direto e relativo, link, pasta que não existe | passou |
| CA-5: o ensaio não roda programa da configuração | CT-06 | cópia com referência alternativa; config local e global | passou |

CA-3 e CA-4 (sinal): o delta não toca esse código; vale o resultado do parecer anterior, e os testes de sinal do módulo passaram.

Permissões e acessibilidade: n/a (ferramenta de linha de comando, sem papel nem tela).

## Cenários e resultado real

Develop `1fb8d5992`, head anterior `f1175a36a` e head `6a97cac74` lado a lado, em repositório, casa, remoto e `gh` descartáveis. `git merge-tree` da `origin/develop` com o head sai sem conflito.

| Cenário | Veredito no head (ensaio e real) | Develop | Head anterior |
|---|---|---|---|
| PR mesclado | sai e sai; ensaio não grava | ensaio grava objeto | igual ao head |
| Commit além do PR | fica e fica; não grava | ensaio grava objeto | igual ao head |
| Sem PR, fora da develop | fica e fica; não grava | ensaio grava objeto | igual ao head |
| Sem PR, já na develop | sai e sai; só a data | igual | igual |
| Mudança não salva; `gh` com falha; origin ausente | fica e fica; não grava | igual | igual |
| `varrer --enviadas`, PR mesclado | sai e sai; não grava | ensaio grava objeto | igual ao head |
| Referência alternativa, comando no config global: `limpar`, `varrer --seco`, `varrer --apagar` | sai; o comando não roda | o comando roda | o comando roda |
| Referência alternativa, comando no config local | fica nos três, chave fora da lista; o comando não roda | igual | igual |
| TMPDIR com `:`, direto ou relativo: `limpar`, `varrer` e `varrer --enviadas`, com `--seco` | os três recusam (sai 2) sem julgar nem gravar | ensaio diz que sai | `limpar` e `varrer` dizem que fica (A1); `--enviadas` diz que sai |
| Depois de apontar o TMPDIR para pasta sem `:` | ensaio diz que sai, sem sobra na pasta | igual | igual |
| TMPDIR com `:` sem `--seco`: `limpar` e `varrer --apagar` | saem | igual | igual |
| Link sem `:` para pasta com `:`; TMPDIR com `:` que não existe | ensaio e real dizem que sai | igual | igual |

`limpar --seco` e `varrer --seco` deram o mesmo veredito em todos os cenários do head; no origin ausente só o `limpar` rodou.

Não exercitado: pasta de objetos sem permissão de escrita, em que o texto da ferramenta declara que o ensaio diz que a cópia sairia e a rodada real a segura. A rodada foi como root, que escreve mesmo sem a permissão. O lado que diverge é o que mantém a cópia.

## Testes do autor

`python3 -B -m unittest discover -s tests -p test_copia_ensaio_e_sinal.py`: 17 testes, OK. A suíte e a mutação são as do CI no head: check-runs verdes, entre eles `mutação (specs do diff) (tests/mutantes/v052-copia-ensaio-e-sinal.json)`.

`bin/forge-mutante --cobertura --base f1175a36af7978a15c3481f1f3a2c44d0799045b`: rc=0, a condição Python mudada tem mutante declarado, um por operando.

Vermelho antes do verde, rodado como root:

```
vermelho: base=f1175a36af79 head=6a97cac747e7 módulos=test_copia_ensaio_e_sinal (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v052-copia-ensaio-e-sinal.md, docs/qa/v052-copia-ensaio-e-sinal.md, docs/reviews/v052-copia-ensaio-e-sinal.md, docs/security/v052-copia-ensaio-e-sinal.md
tests.test_copia_ensaio_e_sinal.Ensaio.test_dois_pontos_na_pasta_temporaria_recusa_sem_veredito · H=ok · B=falha · prova (asserção)
tests.test_copia_ensaio_e_sinal.Ensaio.test_o_alternates_do_ensaio_nao_roda_programa_da_config · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=15; prova (asserção)=2
```

O teste novo de `--enviadas` passa no head anterior: ele cobre comportamento que já existia, e quem o prova é o mutante declarado para essa conta.
