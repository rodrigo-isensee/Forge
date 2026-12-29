---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-atalho-aviso-laco
commit: 9f868e2b51114af3a0179e841c71f31234e90b58
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: v052, aviso do atalho sobre a limpeza periódica (PR 1936, E900.650)

Aprovado. Com a variável no ambiente e a limpeza ligada, a abertura avisa uma vez; o código de saída e as chamadas de limpeza são os mesmos da base.

- ci: 9f868e2b51114af3a0179e841c71f31234e90b58 verde
  `gh pr checks 1936` no head: suíte (10 partes), verificações longas, mutação da spec do diff, instalação, `catraca` e `bateria (pareceres)` passaram; só `bateria (espera parecer)` estava pendente, à espera deste parecer.

afrouxamento real: não. O diff só acrescenta uma mensagem e a pausa de leitura no terminal; nenhuma condição de apagar, recusar ou abrir a sessão mudou.

## Critério → teste → resultado

Critérios tirados da etapa E900.632 e da E900.650 do pedido. Os testes são de `tests/test_jarvis_forge_limpeza.py`.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O aviso aparece na tela, uma vez, antes da sessão | `test_sandbox_runtime_herdada_avisa_uma_vez_antes_da_sessao`; matriz | variável vazia e preenchida | passou |
| Sem a variável ou com a limpeza desligada não há aviso | `test_sem_sandbox_runtime_ou_com_a_limpeza_desligada_nao_avisa`; matriz | variável ausente, `FORGE_LIMPEZA=0` | passou |
| No tmux vale o ambiente da sessão | `test_no_tmux_o_aviso_segue_o_ambiente_da_sessao` | terminal de fora contra servidor | passou |
| Pausa de leitura só com terminal | `test_com_terminal_o_aviso_tem_a_pausa_de_leitura`; matriz | com e sem terminal | passou |
| O código de saída e a limpeza não mudam | matriz, base contra head | saída 0 e 7 | passou |

## Cenários e resultado real

- `python3 -m unittest tests.test_jarvis_forge_limpeza`: 28 testes, OK.
- Matriz fora do repositório, com HOME e ferramentas falsas, o atalho da base contra o do head, com `--sem-tmux`: variável ausente, vazia e `1`; limpeza `1` e `0`; com e sem terminal; saída do `claude` falso 0 e 7. 24 combinações, 0 falhas: saída igual à da base, mesmas chamadas da `forge-copia` falsa e mesmo número de sessões; aviso e pausa de 3 s apenas com a variável presente e a limpeza ligada (a pausa só com terminal).
- Conferido no código: a `forge-copia` recusa o `--entregues` pela presença da variável, mesmo vazia; a condição do aviso segue a mesma regra.
- Mutação: não rodada à mão (brief). Vale o check `mutação (specs do diff)` do head, verde, com `tests/mutantes/v052-atalho-aviso-laco.json`. `bin/forge-mutante --cobertura --base a6db72eb6a688879da36fc1e0bd6d184b0ddb02e` (saída 0): a linha de guarda mudada, `scripts/jarvis-forge:472`, está coberta por 4 mutantes declarados.
- Acessibilidade: a mensagem é texto puro no erro padrão, sem depender de cor, e diz o motivo e o que fazer.
- Carga da máquina durante a rodada: média de 22 a 32 em 4 processadores; nenhum teste falhou.

### Vermelho antes do verde

`bin/forge-testes --vermelho a6db72eb6a688879da36fc1e0bd6d184b0ddb02e --modulos test_jarvis_forge_limpeza` (as 25 linhas "não prova (passa na base)" foram omitidas):

```
vermelho: base=a6db72eb6a68 head=9f868e2b5111 módulos=test_jarvis_forge_limpeza (restrito por --modulos)
revertidos à base: changelog.d/v052-atalho-aviso-laco.md, scripts/jarvis-forge
mantidos no HEAD: tests/mutantes/v052-atalho-aviso-laco.json, tests/test_jarvis_forge_limpeza.py
tests.test_jarvis_forge_limpeza.Limpeza.test_com_terminal_o_aviso_tem_a_pausa_de_leitura · H=ok · B=falha · prova (asserção)
tests.test_jarvis_forge_limpeza.Limpeza.test_no_tmux_o_aviso_segue_o_ambiente_da_sessao · H=ok · B=falha · prova (asserção)
tests.test_jarvis_forge_limpeza.Limpeza.test_sandbox_runtime_herdada_avisa_uma_vez_antes_da_sessao · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=25; prova (asserção)=3
```

O quarto teste novo cobre os casos sem aviso, que já valiam na base; quem o exercita são os mutantes das condições.
