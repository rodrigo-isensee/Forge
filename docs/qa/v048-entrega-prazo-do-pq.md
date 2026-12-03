---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-entrega-prazo-do-pq
commit: 453b5174c6a7c8c6222b06b5f334a957230f6fe9
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-02
---
# QA: v048 (E14.1298, prazo do PQ com CI verde)

- ci: 453b5174c6a7c8c6222b06b5f334a957230f6fe9 verde

Código testado: 453b5174c6a7c8c6222b06b5f334a957230f6fe9, diff contra a develop em `bin/forge-check` (`rodar_prova`, `conferir_provas`), `tests/test_forge_run.py`, `tests/mutantes/v048-entrega-prazo-do-pq.json` e o fragmento de changelog. Segurança e review não são deste parecer. Fila do GitHub antes do envio: 0 runs esperando, 1 em andamento.

## Critério → teste → resultado
Obrigação: ENTREGA-PRAZO-10-MIN (PQ `cmd` que passa do prazo com o CI do PR verde no head fica pendente com aviso; sem o CI verde, reprova).

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| prazo estourado + CI verde: pendente, sem reprovar | `PrazoDoPqComCi.test_prazo_estourado_com_ci_verde_fica_pendente_sem_reprovar` | prazo estourado | passou |
| CI vermelho, pendente ou gh sem rede (linha com reprova) mantém a reprovação | `test_prazo_estourado_com_ci_vermelho_ou_pendente_reprova` | CI não verde | passou |
| sem nenhuma linha do CI reprova (falha fechada) | `test_prazo_estourado_sem_linha_do_ci_reprova` | lista vazia | passou |
| CI lido na branch e no head entregues | `test_ci_lido_na_branch_e_no_head_entregue` | head exato | passou |

Bordas lidas no código: o prazo exato é o do `subprocess.run(timeout=)`, que só levanta `TimeoutExpired` depois dele, e o PQ que termina dentro do prazo nem consulta o CI (o `lambda` é lazy). CI pendente e gh sem rede saem de `prova_do_ci` como `(linha, True)` (head diferente, checks não lidos, check ruim), logo reprovam; o teste de CI vermelho/pendente usa essa forma. `rodar_prova` sem `linhas_do_ci` (padrão `None`) segue reprovando; o único outro chamador é o teste de `Rodar`.

## Execução
- `python3 -m unittest tests.test_forge_run`: 23 testes, OK.
- `bin/forge-mutante tests/mutantes/v048-entrega-prazo-do-pq.json` (declarados 5, um por linha de guarda mudada: a condição, a falha fechada, o retorno `False` e a leitura do CI):
```
EP-M1 · morreu · bin/forge-check:11399
EP-M2 · morreu · bin/forge-check:11399
EP-M3 · morreu · bin/forge-check:11399
EP-M4 · morreu · bin/forge-check:11401
EP-M5 · morreu · bin/forge-check:11517
```
- Vermelho antes do verde: `bin/forge-testes --vermelho origin/develop --modulos test_forge_run`: `contagem: não prova (passa na base)=21; prova (asserção)=2`. Os 21 são os testes que a base já tinha e que passam nos dois lados; os 2 com asserção são os que provam o comportamento novo (a classe nova falha na base, onde `rodar_prova` não aceita o terceiro argumento).
- CI (`gh pr checks 1130`): todos os checks do head concluídos e verdes (`bateria` e suas partes, `catraca`, suíte partes 1 a 10, instalação, teto de pulados); nenhum pendente; só os jobs de push na develop estão `skipping`.

