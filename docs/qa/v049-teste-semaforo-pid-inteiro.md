---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-teste-semaforo-pid-inteiro
commit: c802137aac17ac3189afa7088b39f60675edd897
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-24
---
# QA: v049, teste do semáforo do pre-push grava o pid inteiro (E1.3690, PR 1702)

Base `66bf0d2740f241466198596926313ef2b2534621`. O diff de código é `tests/test_pre_push_semaforo.py`, uma spec em `tests/mutantes/` e o fragmento de changelog; `.githooks/pre-push`, `bin/` e `hooks/` não mudam. Aprovado, sem achado.

**Afrouxamento real: não.** Nenhuma regra, guarda ou teste perdeu exigência. A conferência do pid ficou mais estrita (`roda_com_espera` aceitava o pid ausente; agora reprova), e não entrou pulo nem repetição de teste.

- ci: c802137aac17ac3189afa7088b39f60675edd897 verde
  <!-- check-runs do próprio sha: suíte 10/10, verificações longas, instalação, catraca, teto de pulados e mutação da spec com success; os pulados são os jobs de push na develop -->

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A corrida do pid pela metade cai no código anterior | teste do teto, na base, com pausa de 2 s no meio da gravação | teto vence durante a gravação | caiu (`ValueError`) |
| A mesma corrida passa agora | `test_teto_vencido_no_meio_da_gravacao_do_pid` | idem | passou |
| Pid ausente, vazio ou pela metade reprova | `test_pid_ausente_vazio_ou_pela_metade_e_falha` | ausente, vazio, só a quebra de linha, sem a quebra de linha | passou |
| Quem lê durante a gravação só vê o pid inteiro | `test_parar_o_hook_encerra_o_semaforo` (pausa de 1 s) | arquivo em gravação | passou |
| Semáforo que nunca grava o pid não passa calado | os `test_espera_*` (via `roda_com_espera`) | pid ausente | passou |
| Sem repetição nem pulo | busca por `skip`, `retry` e `expectedFailure` no módulo | n/a | nada achado; o laço de `espera_pid` só espera o arquivo aparecer e não repete o teste |

## Cenários e resultado real

Módulo no head (`python3 -m unittest tests.test_pre_push_semaforo`): `Ran 19 tests in 57.656s`, `OK`.

**Vermelho e mutação à mão**, cada caso numa cópia descartável (`git archive`), no scratchpad:

| Caso | Onde | Resultado |
|---|---|---|
| Sem pausa, teste do teto | base | passa (a falha é intermitente) |
| Pausa de 2 s entre abrir e gravar, teste do teto | base | cai: `ValueError: invalid literal for int() with base 10: ''` |
| Sem mutar, teste novo | head | passa |
| `roda` sem o TERM preso | head | cai: pid `''` |
| Gravação direta no nome final | head | cai: pid sem a quebra de linha |
| Conferência aceita pid sem a quebra de linha | head | cai: o caso `'12'` não reprova |
| `parar` do hook não encerra o semáforo | head | cai |
| Semáforo de mentira que não grava pid | head | cai: pid `''` |

**`forge-testes --vermelho 66bf0d2740f241466198596926313ef2b2534621 --modulos test_pre_push_semaforo`** sai sem prova, como esperado: a correção está no próprio módulo de teste, que a ferramenta mantém no head, e não há código de produção a voltar. O vermelho que vale é o da tabela acima.

```
(19 linhas, todas "H=ok · B=ok · não prova (passa na base)")
contagem: não prova (passa na base)=19
nenhum teste prova a mudança.
```

**Mutante declarado** (`tests/mutantes/v049-teste-semaforo-pid-inteiro.json`: o encerramento por teto em `.githooks/pre-push:665` trocado para KILL). A rodada local não executou: `forge-mutante` recusou todas as tentativas com "CPU estrangulada no cgroup. Nada foi executado". A prova é o job `mutação (specs do diff) (tests/mutantes/v049-teste-semaforo-pid-inteiro.json)` do CI no `c802137`, com success (o passo reprova se o mutante sobrevive). O log do job não foi lido: o host dele está fora da rede liberada ao comando.

O diff não muda linha de guarda de produção, então a lista de um mutante não deixa guarda descoberta. As guardas do próprio teste, que o `forge-mutante` não muta, são as da tabela.

## Observação sobre o alcance
O TERM preso no `roda` é herdado por todo o hook e pelos testes de brinquedo que ele lança, não só pelo semáforo. Nenhum teste que usa `roda` manda TERM ao hook; o que manda (`test_parar_o_hook_encerra_o_semaforo`) lança o hook por conta própria, sem a máscara.
