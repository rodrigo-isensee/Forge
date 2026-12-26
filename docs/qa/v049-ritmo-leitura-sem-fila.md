---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-ritmo-leitura-sem-fila
commit: ae26cf876f1008d587f41d09050f6d54d7aaabb2
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-24
---
# QA: v049, ritmo do config já lido (PR 1713, E1.3799, 1.ª rodada)

- ci: ae26cf876f1008d587f41d09050f6d54d7aaabb2 verde

Check-runs do sha concluídos com sucesso (10 partes da suíte, instalação e mutação das quatro specs); os pendentes são os que esperam parecer e rótulo, e os pulados são os de push na develop e a cobertura informativa.

Do `6dab42094`, conferido na rodada anterior (E1.3795), até este head, o `git diff` mostra só uma linha do fragmento do changelog e os pareceres de review e segurança: código, testes e specs são os mesmos. A linha nova do fragmento diz o que o código faz (a leitura do ritmo não abre mais o arquivo). Os testes afetados, o vermelho antes do verde e as sondas abaixo foram repetidos neste head.

## Afrouxamento
afrouxamento real: não

O `hooks/_comum.py:2742` só acrescenta a chave `ritmo`. O teto continua saindo do mesmo config, o `econômico` escrito segue em 1 agente nas três formas do arquivo e o config que não se lê é recusado antes (`hooks/agentes.py:1778`). Os testes que mudaram ou saíram esperam o mesmo resultado ou um mais forte (abaixo). No `vigia`, o ritmo passa a vir do mesmo config do teto; muda só o aviso de PR parado.

## Algum caso se perdeu?
Do teste renomeado e do que saiu:

| Caso de antes | Onde está agora |
|---|---|
| `{}`, ritmo desconhecido, número, nulo | `test_ausente_ou_invalido_vale_o_padrao`, que ganhou a lista no campo |
| lista, texto, JSON cortado | `test_config_que_nao_se_le_recusa_e_diz_a_causa`, hook inteiro, exige a recusa |
| pasta no lugar do arquivo, bytes fora do UTF-8 (teste que saiu) | o mesmo teste da recusa |
| raiz nula | deixou de existir: a função recebe o config |
| arquivo `.forge/config.json` ausente | **nenhum caso em `tests/test_ritmo.py`** (A1) |

O comportamento do arquivo ausente está certo no head: sonda com o hook inteiro, sem o arquivo e com 1 agente ativo, saiu 0. O que falta é o teste. Com o padrão da leitura em `hooks/_comum.py:2716` trocado, numa cópia descartável, por um config com `econômico`, a mesma sonda saiu 2 e ainda assim passaram `tests.test_ritmo` (50) e `test_maquina_teto`, `test_agentes_clone`, `test_agentes_copia_some` e `test_estado_ilegivel` (72). Não rodei a suíte inteira com essa troca, então outro módulo pode acusá-la.

## Os testes do FIFO rodam em qualquer CI?
Rodam em todo CI que o projeto tem. Não há pulo em `tests/test_ritmo.py`, e os workflows usam só `ubuntu-26.04`. Eles dependem de `os.mkfifo` e `SIGALRM` (POSIX, na linha principal do processo): em Windows dariam erro, não pulo. O alarme de 3 s só serve para acusar a espera; o caso em processo levou 0,2 s aqui.

## O mutante do corte do token morre sem relógio?
Sim. Com o corte de `hooks/agentes.py:1293` desligado numa cópia descartável, `test_token_acima_do_limite_fica_fora_da_busca_e_no_limite_conta` falhou em 0,8 s por comparação de listas (`['melhoria/a']` no lugar de `[]`). O teste confere o caminho de 4096 caracteres, que conta, e o de 4098, que não conta. O teste passa na base, como esperado: ele conserta a mutação, não um defeito.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Ritmo sai do config já lido (disparo) | `test_trocado_por_fifo_depois_de_ler_nao_espera` | arquivo trocado depois da leitura | passou |
| Ritmo sai do config já lido (aviso de PR parado) | `test_vigia_segue_o_ritmo_do_config_ja_lido` | idem, config em link | passou |
| Sem o campo ou outro valor, segundo agente sai | `test_fora_do_economico_o_teto_fica_em_link_ou_grande` | regular, grande, link | passou |
| `econômico` escrito segue em 1 agente | `test_economico_em_link_ou_grande_mantem_o_limite_de_um_agente` | regular, grande, link | passou |
| Config que não se lê recusa e diz a causa | `test_config_que_nao_se_le_recusa_e_diz_a_causa` | bytes, JSON, tipo, pasta | passou |
| Corte do token longo (`R-QA`) | `test_token_acima_do_limite_fica_fora_da_busca_e_no_limite_conta` | 4096 e 4098 caracteres | passou |

## Cenários e resultado real
Afetados, no head: `tests.test_ritmo`, `BranchesDaReserva`, `ConfigDaWorktreeNoClone` e `UmaAberturaSo`: `Ran 67 tests in 30.791s`, `OK`, nenhum pulado.

Vermelho antes do verde (`bin/forge-testes --vermelho 9ed04c8512bf1472ae2eff9960f0cc1a3ba170f1 --modulos test_ritmo,test_agentes_hash_brief`, rc=0):

```
vermelho: base=9ed04c8512bf head=ae26cf876f10 módulos=test_ritmo,test_agentes_hash_brief (restrito por --modulos)
revertidos à base: changelog.d/v049-ritmo-leitura-sem-fila.md, docs/reviews/v049-ritmo-leitura-sem-fila.md, docs/security/v049-ritmo-leitura-sem-fila.md, hooks/_comum.py, hooks/agentes.py, hooks/vigia.py
tests.test_ritmo.RitmoDoConfigJaLido.test_trocado_por_fifo_depois_de_ler_nao_espera · H=ok · B=falha · prova (asserção)
tests.test_ritmo.RitmoDoConfigJaLido.test_vigia_segue_o_ritmo_do_config_ja_lido · H=ok · B=falha · prova (asserção)
tests.test_ritmo.RitmoNoHook.test_le_o_ritmo_do_config_sem_caixa_nem_acento · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=96; prova (asserção)=3
```

Mutação: o `bin/forge-mutante` local recusou pela carga (nada executado). Vale a do CI neste head (rev do merge `c3d3270686b5`), com todos os mutantes das quatro specs mortos. Da spec nova, `tests/mutantes/v049-ritmo-leitura-sem-fila.json`:

```
hooks/agentes.py:1693 morreu (reabrir o arquivo no disparo)
hooks/vigia.py:732 morreu (reabrir o arquivo no aviso)
hooks/_comum.py:2742 morreu (config lido sem o ritmo)
hooks/agentes.py:1693 morreu (link ou grande vira econômico)
```

`--cobertura --base 9ed04c85` lista `hooks/agentes.py:283` e `hooks/vigia.py:732` como cobertas; conferi também `hooks/_comum.py:2742` e `hooks/agentes.py:1693` contra o diff: nenhuma linha de guarda mudada ficou sem mutante.

Acessibilidade, permissões de usuário e E2E de tela: não se aplicam (hooks, sem interface).

## Achados
- A1 (recomendado) tests/test_ritmo.py:133 · o caso sem `.forge/config.json` saiu com o teste renomeado; incluir a forma "ausente" (esperado: o segundo agente sai). Trocar o padrão da leitura para `econômico` passa em test_ritmo
