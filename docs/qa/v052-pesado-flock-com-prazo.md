---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-pesado-flock-com-prazo
commit: 75540abf15a2e153bc29c9ca3fa67b6dcebd818d
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-30
---
# QA: trava interna da fila pesada com prazo (E900.1377, PR 2041)

Aprovado: a trava interna presa por outro processo vira recusa com motivo, e quem pega a vez no prazo não percebe diferença nos testes rodados. Um achado baixo, de texto, não bloqueia.

- ci: 75540abf15a2e153bc29c9ca3fa67b6dcebd818d verde

## Achados

- A1 (recomendado) hooks/pesado.py:141 · no envio pelo pre-push, a recusa diz que a tarefa pesada não roda, mas o `.githooks/pre-push` ignora a saída do semáforo e roda a suíte: a mensagem contradiz o que acontece.

## Passos do achado
Passos do A1 (lido no código, não executado): rodar o pre-push com a suíte ligada, fora do sandbox, com a trava interna presa além do prazo da fila. Esperado: aviso de que o envio segue sem a vez. Obtido pela leitura: o hook sai com 2 e a recusa; `.githooks/pre-push:681` faz `wait ... || true` e a suíte começa. O envio seguir já acontecia antes; o texto contraditório é novo.

## Critério → teste → resultado
Correção sem especificação nova: não houve plano antecipado; os critérios são os do brief. Testes de `tests/test_pesado_fila.py`, classe `TravaInternaComPrazo` salvo indicação.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 trava presa recusa com motivo e caminho | `test_presa_por_processo_vivo_recusa_e_por_morto_nao_prende` (processo real); `test_cada_uma_das_duas_travas_presa_recusa_no_prazo` | trava do projeto e da máquina; processo vivo e morto | passou |
| CA-2 trava solta no último instante pega a vez | `test_solta_no_ultimo_instante_pega_a_vez`; `test_ocupada_um_instante_na_ultima_volta_nao_vira_recusa` | fim do prazo mais a folga | passou (relógio falso) |
| CA-3 fila comum não muda | classes já existentes do módulo | uma vez por vez, teto da fila | passou |
| CA-4 a recusa diz o que fazer | `test_presa_por_processo_vivo_recusa_e_por_morto_nao_prende`; `test_na_rodada_sai_sem_vez` | recusa do hook e saída do `--rodada` | passou ("tente de novo" e o caminho da trava) |
| CA-5 comando leve não espera | `test_comando_leve_nao_espera_a_trava` | 0 s com a trava presa | passou |
| CA-6 o prazo cabe no timeout do hook | `test_senha_mais_trava_dividem_um_prazo_so_abaixo_do_timeout`; `test_prazo_de_soltar_cabe_no_timeout_do_hooks_json` | abaixo do timeout do `hooks.json` | passou |
| CA-7 ao soltar a vez, avisa e não recusa | `test_ao_soltar_a_vez_avisa_registra_e_nao_recusa` | prazo do Post | passou |

## Cenários e resultado real
Ambiente: cópia de revisão própria, `HOME` e `FORGE_MAQUINA` de teste no scratchpad; rodada como root.

`python3 -m unittest tests.test_pesado_fila` no head:

```
Ran 20 tests in 25.688s
OK
```

(Houve um `ResourceWarning: subprocess 10 is still running` na saída; não derruba teste.)

Vermelho, `bin/forge-testes --vermelho 3b3835f68b219e62ef65f47733d45ddbf2f63188 --modulos test_pesado_fila.TravaInternaComPrazo -k presa_por_processo_vivo --prazo 90`:

```
vermelho: base=3b3835f68b21 head=75540abf15a2 módulos=test_pesado_fila.TravaInternaComPrazo (restrito por --modulos e pelo filtro -k 'presa_por_processo_vivo')
revertidos à base: changelog.d/v052-pesado-flock-com-prazo.md, hooks/pesado.py
mantidos no HEAD: tests/mutantes/v052-pesado-flock-com-prazo.json, tests/test_pesado_fila.py
tests.test_pesado_fila.TravaInternaComPrazo.test_presa_por_processo_vivo_recusa_e_por_morto_nao_prende · H=ok · B=falha · prova (asserção)
contagem: prova (asserção)=1
rodada restrita ao filtro -k 'presa_por_processo_vivo': não vale como a prova inteira.
```

Complemento, cada teste novo sozinho contra o `hooks/pesado.py` da base, numa cópia, com limite de 12 s: seis ficaram presos até o limite (o próprio defeito), três deram erro (nome que a base não tem) e `test_comando_leve_nao_espera_a_trava` passou, como guarda de não regressão.

Não executado: um roteiro meu à parte, com processos reais, foi barrado pelo hook da sessão (`R-CONFORMIDADE`, `HOME` na linha) e não foi repetido. Os três cenários pedidos ficam provados pelos testes do módulo acima.

## Mutação
A mutação é a do CI: check-run `mutação (specs do diff) (tests/mutantes/v052-pesado-flock-com-prazo.json)` verde no head. `bin/forge-mutante --cobertura --base 3b3835f68b219e62ef65f47733d45ddbf2f63188` lista 9 condições Python mudadas, todas `coberta`, nenhuma sem mutante.

## CI
`gh pr checks 2041` no head 75540abf15a2e153bc29c9ca3fa67b6dcebd818d: 23 pass, 5 skipping, nenhum pendente nem vermelho.

## Afrouxamento
Afrouxamento real: não. Antes, com a trava presa, o runtime encerrava o hook e o comando rodava sem a vez; agora a tarefa pesada é recusada, a comum também. Ao soltar a vez não há o que recusar: a vez continua presa como antes, agora com aviso e registro. No pre-push o envio segue sem a vez, como antes.
