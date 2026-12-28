---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-rodada-superada
commit: 8d1d24b0d206fa3b61b3c77f77ed2a2de925a55e
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-27
---
# Review de segurança: v049 (PR 1845, E1.4162)

Gatilhos: workflow do CI, controle do Forge (catraca, check exigido do merge).

Lido: o diff do head `8d1d24b0` contra a base `899c03fe`, o `catraca.yml` e o `espera.yml` inteiros, e os consumidores do nome `catraca` em `bin/` e `scripts/`.

- ci: 8d1d24b0d206fa3b61b3c77f77ed2a2de925a55e verde

Detalhe: `gh pr checks 1845`, runs 52148176027 e 52148175870; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.

afrouxamento real: não. O check exigido `catraca` continua nascendo só da rodada que vale e com a conferência em success; a superada troca um vermelho por um exigido ausente (ou pelo vermelho anterior), e os dois barram o merge. O rótulo é pedido só porque o workflow é protegido.

## Os três ataques do brief
- **PR sem catraca verde virar mesclável: não achei caminho.** O ruleset de `develop`, `homolog` e `main` exige o nome exato `catraca` (em `develop`, conferi também que ele é preso ao app do CI), e o check com sufixo não o cobre. Com verde, pulado, neutro ou em andamento como último `catraca` do head, a superada segue vermelha (`catraca.yml:111`), então o verde velho continua derrubado (E14.1401). Falha de leitura da API sai vermelha (`:108`, `:110`).
- **Superada emitir o nome exigido: não.** O sufixo é texto fixo (`:112`), sem dado do PR, e tem precedência sobre o da espera (`:41`). Se a conferência falha, o nome volta a ser `catraca`, mas o agregador reprova (`:116`, `:133`). Reexecutar só o agregador cai na comparação de tentativas (`:135`).
- **Forçar a superação para fugir da reprovação: não rende.** O passo só roda se as regras e o texto passaram (sem `if:`, vale o success dos anteriores); regra ou texto reprovado segue vermelho no nome exato. Quem edita o PR para superar a rodada só fica sem o exigido até a rodada nova decidir. Rodada de fork ou de outro ramo não supera esta (`:108`).

## Consumidores do resultado
A rodada superada agora termina em success. Nenhum consumidor lido toma isso por catraca verde: o `espera.yml` só encerra o amarelo com um job de nome exato `catraca`; `forge-fechar`, `forge-vigiar-ci`, `forge-check` e `promover-homolog.py` exigem o nome exato presente e em pass.

## Sondas do passo
Rodei o `run:` real com um `gh` falso que aplica o filtro real ao JSON (o teste do PR devolve a conclusão pronta e não exercita o filtro). Nenhuma prova bloqueante:
- vermelho velho e verde novo, em andamento, pulado, saída vazia dos checks: rc 1, sem sufixo;
- nenhum check, verde velho com vermelho novo: rc 0, com o sufixo (o exigido fica ausente ou vermelho);
- lista de rodadas com saída vazia: rc 0, com o sufixo; antes era vermelho, e segue barrando porque o exigido não sai;
- rodada mais nova só de fork ou de outro ramo: não supera, segue como rodada que vale.

## Resíduo, igual ao de antes
O check é do commit, não do PR: dois PRs do mesmo ramo, com bases diferentes, dividem o `catraca` do head. Se a rodada do outro PR fica verde logo depois da leitura de `:110`, o vermelho que a superada emitiria por último já não aparece. Não é capacidade nova: a superada passou na própria conferência ou só esperava o rótulo, e nesse segundo caso a rodada que vale já deixava o exigido sem emitir. Dedução pela leitura, não ensaiada no servidor.

## Achados

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodei `tests/test_catraca_rodada_superada.py` e `tests/test_espera_amarela.py`: 24 testes, OK. Suíte e mutação valem pelo CI do head. O caminho da rodada superada não foi visto rodando no servidor. Faltam no PATH as ferramentas de varredura de workflow e de segredos; a revisão do workflow foi estática, à mão.
