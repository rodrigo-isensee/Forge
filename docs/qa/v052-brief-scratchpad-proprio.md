---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-brief-scratchpad-proprio
commit: 5527045e61985039187b2c9f5d1c89065a69ef89
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2027-01-02
---
# QA: v052, pasta de rascunho própria de cada delegação (E900.2045, PR 2129)

Aprovado, sem bloqueante. Com etapa coberta ou com branch, a pasta passa a separar as delegações ensaiadas. Sobra um canto sem as duas coisas (A1), igual ao da base.

afrouxamento real: não. Nenhuma recusa sai; a conferência da forma do nome continua antes de a linha ser escrita; em 46 briefs gerados na base e no head nenhuma linha sumiu e só ela mudou; a asserção alterada em teste antigo segue exata, com o nome novo. O rótulo pedido pela catraca vem de o arquivo ser protegido.

- ci: 5527045e61985039187b2c9f5d1c89065a69ef89 verde

## Achados
- A1 (recomendado) bin/forge-check:12776 · sem etapa coberta e sem branch, a pasta segue `<pedido>-<etapa>`: dois destinos diferentes recebem a mesma (S1). Igual à base, sem regressão; incluir o papel do destino no último recurso fecha o caso.
- A2 (recomendado) bin/forge-check:12777 · o corpo do PR diz que pedido com `_` passa a receber a linha; na base ela já saía (S2). Corrigir o texto do PR; o código não muda.

## Sondas
- S1 · código, review, QA e segurança sem branch, dois papéis fora de `## Etapas` · espera: pastas diferentes · obtido: a mesma `<pedido>-<etapa>` nos dois, na base e no head
- S2 · pedido `ex_1`, etapa de código · espera: base sem a linha, como diz o PR · obtido: base `ex_1-codigo`, head `ex-1-codigo-E1.9`
- S3 · a mesma etapa coberta gerada em branches diferentes · espera: a mesma pasta, por ser a mesma delegação · obtido: a mesma, `exemplo-codigo-E1.1`

## Plano
Escopo: a linha do scratchpad do `forge-check brief gerar`. Brief de mentira em pasta vazia própria, com `origin` local, rodado pelo binário da base `b29df6a8ea9b` e pelo do head, comparando o texto inteiro. Fora do escopo: suíte completa e mutação nesta máquina (ficam no CI).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Etapas diferentes do mesmo tipo têm pastas diferentes | código, review, QA e segurança com duas etapas por papel | uma e várias etapas | passou; várias sem `--cobre` segue recusado, igual à base |
| Sem etapa coberta vale o nome da cópia | dois papéis fora de `## Etapas`, com branch | sem cobertura | passou |
| Sem branch | os quatro tipos, com e sem cobertura | sem branch | com cobertura passou; sem ela, A1 |
| Nome estranho vira nome simples | branch com `_`, `/`, acento, metacaractere de shell, pontos e 200 caracteres; pedidos `ex_1`, `v0.4.8`, `a--b` | caracteres especiais, máximo | passou; todo nome só com letra, número, ponto e hífen, sem `..` |
| O resto do brief fica igual ao da base | diff do texto inteiro, 46 gerados e 9 recusas iguais | n/a | passou: zero diferença fora da linha, mesmo código de saída |
| A volta mantém a pasta do brief anterior | volta sem linha, com o nome antigo e com o novo, na base e no head | brief selado antes da correção | passou: saída idêntica na base e no head |
| Modo Forge (cópia na área de contribuição) | código com e sem cobertura, com `HOME` próprio | n/a | passou |

## Vermelho antes do verde
`bin/forge-testes --vermelho b29df6a8ea9b4c029491e41f7ac971bc0dd2377d --modulos test_brief_scratchpad_proprio,test_brief_gerar_sem_bash`, saída 0, rodado como root:

```
vermelho: base=b29df6a8ea9b head=5527045e6198 módulos=test_brief_scratchpad_proprio,test_brief_gerar_sem_bash (restrito por --modulos)
revertidos à base: bin/forge-check, changelog.d/v052-brief-scratchpad-proprio.md
tests.test_brief_gerar_sem_bash.BriefComumSemComando.test_nao_manda_rodar_comando_e_diz_de_quem_e_a_prova · H=ok · B=falha · prova (asserção)
tests.test_brief_scratchpad_proprio.ScratchpadProprio.test_branch_ou_pedido_de_nome_estranho_da_um_nome_simples · H=ok · B=falha · prova (asserção)
tests.test_brief_scratchpad_proprio.ScratchpadProprio.test_brief_de_codigo_traz_a_pasta_propria · H=ok · B=falha · prova (asserção)
tests.test_brief_scratchpad_proprio.ScratchpadProprio.test_duas_etapas_em_paralelo_tem_pastas_diferentes · H=ok · B=falha · prova (asserção)
tests.test_brief_scratchpad_proprio.ScratchpadProprio.test_sem_etapa_coberta_vale_o_nome_da_copia · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=21; prova (asserção)=5
```

## Mutantes
Não rodados nesta máquina. Registro do job de mutação do CI (run 53308423548), spec `tests/mutantes/v052-brief-scratchpad-proprio.json`: `pedido=v052-brief-scratchpad-proprio rev=e34d378bb32b`, `base=b29df6a8ea9b4c029491e41f7ac971bc0dd2377d`. Os 8 declarados morreram (6 na linha 12776 e 2 na 12777), nenhum sobrevivente; um morreu por erro do teste, com o controle verde. `bin/forge-mutante --cobertura --base b29df6a8ea9b4c029491e41f7ac971bc0dd2377d` saiu 0: a condição mudada (linha 12776) está declarada, com um mutante por operando.

## CI no head
Lido por `gh pr checks 2129` em 5527045e61985039187b2c9f5d1c89065a69ef89: suíte em 10 partes, instalação, verificações longas, mutação e catraca (conferência) verdes. Pendentes só os que esperam parecer ou rótulo: `pareceres`, `bateria (espera parecer)`, `catraca (espera rótulo)` e `catraca (conferência verde, falta rótulo)`.
