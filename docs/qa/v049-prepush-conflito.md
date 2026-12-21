---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-prepush-conflito
commit: df629bbb7c115debac8971a3159bc5c78bb15351
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-20
---
# QA: v049 prepush-conflito (E1.3084, PR 1619)

Escopo: diff `4b9cdc02..df629bbb` (6 arquivos): o patch da proposta (`docs/propostas/v049-prepush-conflito.patch`), `tests/test_prepush_conflito.py` (novo), a spec de mutantes, a regra de mapa em `bin/forge-testes`, a contagem de citação em `tests/test_reval_delta.py` e o fragmento do changelog. O hook `.githooks/pre-push` é do dono e não é editado: a entrega é a proposta em patch, que o teste aplica numa cópia. O plano nasce do texto da etapa E1.3066 (pedido v049), sem partir do código.

- ci: df629bbb7c115debac8971a3159bc5c78bb15351 verde

`gh pr checks 1619` no head: tudo verde (suíte 10 partes, instalação, catraca (conferência), teto de pulados, mutação do diff); só `bateria (espera parecer)` pendente, que espera este parecer.

Afrouxamento real: não. O patch só acrescenta uma linha em stderr; o código de saída, as checagens baratas, a fila e o ENVIO-LEVE seguem iguais. Sem conflito, a saída do hook é idêntica à de hoje (testado). Nenhuma guarda sai nem enfraquece.

## Critério → teste → resultado
| Critério (texto da etapa) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| conflito com origin/develop imprime o aviso e sai 0 | `AvisoDeConflito.test_conflito_com_a_develop_avisa_e_o_envio_segue` | exatamente 1 ocorrência da linha; o hook de hoje (base) não avisa | passou |
| sem conflito, nenhuma linha nova | `AvisoDeConflito.test_sem_conflito_nenhuma_linha_nova` | saída do remendado igual à do original, números normalizados | passou |
| não recusa | mesmo teste do 1.º (`rc == 0`) | saída 0 no conflito | passou |
| sem origin/develop, calado | `Silencio.test_sem_origin_develop_nao_avisa` | base vazia (o merge-tree sairia 1) | passou |
| só branch avisa | `Silencio.test_tag_com_conflito_nao_avisa` | ref `refs/tags/` | passou |
| erro do merge-tree não vira conflito | `Silencio.test_erro_do_merge_tree_nao_avisa` | saída diferente de 0 e 1 (históricos sem base comum) | passou |
| patch aplica no hook em vigor | `Base.setUpClass` (`git apply --check`) e meu `git apply --check` na cópia | deriva do hook | passou: aplica limpo |

## Cenários e resultado real
- Rodada local: `python3 -m unittest tests.test_prepush_conflito`: `Ran 5 tests ... OK`.
- Vermelho antes do verde, `bin/forge-testes --vermelho 4b9cdc023db87b83f06561a406e0b30211427cb9 --modulos test_prepush_conflito`, rc=0:
  `vermelho: base=4b9cdc023db8 head=df629bbb7c11 módulos=test_prepush_conflito (restrito por --modulos)`; revertidos à base: `bin/forge-testes`, o fragmento e o patch; os 5 testes `H=ok · B=erro · prova (API ausente)`; `contagem: prova (API ausente)=5`.
- Mutação: `bin/forge-mutante tests/mutantes/v049-prepush-conflito-aviso.json` local recusado pelo semáforo (`load1/nproc 1.00 no teto 0.75 ou acima`, rc=2, nada executado). Vale a do CI no mesmo sha, conforme a ordem do dono: check `mutação (specs do diff) (tests/mutantes/v049-prepush-conflito-aviso.json)` pass no run do head df629bbb; não consegui ler o log (host de logs fora da lista de rede do sandbox), então a prova é o status do check, não a saída colada.
- Lista de mutantes contra o diff: o diff tem 5 condições de guarda novas no patch (base vazia, filtro de ref, `rc=$?`, teste `-eq 1`, emissão do aviso) e a spec tem 6 mutantes, um por linha e dois na linha do teste `-eq 1` (um para cada sentido); sem linha de guarda sem mutante.
- Janela de carga (cgroup sem `cpu.pressure`; `cpu.stat`): `usage_usec` 33092032172 no início e 33201404826 depois do último comando; carga de máquina acima do teto na rodada, por isso a mutação local não rodou.
- Acessibilidade, E2E de navegador e contrato de API: não se aplicam (hook de shell, sem tela nem API).
- Suíte inteira: não rerrodada; vale o CI do head (PARECER-LE-O-CI).
