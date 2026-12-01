---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-bp15-p3-uso
commit: e1cc5b005a737b6d04e581878d8e77f485f50461
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (PR 1116, BP15 P3, eventos de uso no modelo; E14.1191)

Revalidação da volta 1 (H3). Delta lido: `forge-check parecer delta docs/reviews/v048-bp15-p3-uso.md`, intervalo `9966198c..e1cc5b00`, domínio com 4 arquivos: `changelog.d/v048-bp15-p3-uso.md`, `skills/observabilidade-incidentes/SKILL.md`, `templates/projeto/docs/devops/uso.md`, `tests/test_modelo_uso.py`. Nada fora do delta foi relido.

- ci: e1cc5b005a737b6d04e581878d8e77f485f50461 verde

`gh pr checks 1116` no head e1cc5b00: suíte 1/10 a 10/10, bateria (passos, python 3.14, verificações longas, pareceres), instalação, catraca e catraca (conferência), teto de pulados, árvore já provada, espera em andamento (CI) e espera em andamento (Catraca), todos `pass`; só `bateria (espera parecer)` pendente, que espera este parecer. O vermelho anterior de `espera em andamento (Catraca)` foi falha de leitura da API, não do código: na leitura atual ele está `pass`, e o restante já estava verde.

## Parecer
Aprovado. A volta resolve os pontos pedidos e o A1 da 1.ª rodada:
- Evento sem id da requisição e só com o dia: `uso.md` ("Onde fica") manda tirar o id da requisição e a hora do envelope, deixando só `dia`, ou ir para log próprio quando o logger não deixa tirar; a skill diz o mesmo na seção "Uso do produto". A seção "Logs" da skill segue com hora e id para o log geral, sem conflito: a exceção do `evento=uso` está escrita.
- Proibidos: entra "identificador de requisição, de rastreio ou de correlação", com o motivo (liga o uso à linha de acesso com IP ou usuário). A lista passa a 8 itens; o teste afirma ao menos 6.
- `funcao`: nome fixo no código, nunca URL, rota com valor nem parâmetro.
- Retenção sem ADR: o bruto sai na agregação diária ou na rotação do log, o que vier antes; não fica mais como "sugestão".
- A1 resolvido: `TETO_SKILL` saiu do teste, e o teto da skill é só o de `tests/fixtures/metricas-texto.json:227` (1665). A skill ficou com 1658 caracteres (base 1662), sem crescer.

Skill, julgada linha a linha contra o head anterior: "chamada externa que falhou" virou "chamada externa falha" e "corpo inteiro de requisição" virou "corpo de requisição" (mais estrito, nenhum dever sai); "ferramenta de monitoramento paga" virou "monitoramento pago", ainda no `R-CUSTO`. Nenhum dever saiu.

Testes: três novos (`funcao` fixo, evento sem id nem hora, retenção padrão) e o da skill passa a ler só a seção "Uso do produto". São testes de conteúdo de modelo de documento, o único jeito de verificar texto de modelo; não há código de controle no delta. Rodei os afetados no head (`test_modelo_uso`, `test_metricas_texto`, `test_skills_v0442`, `test_modelo_flags`): 19 testes OK.

Guardas: nenhuma linha de guarda no delta, então não há mutante a declarar. Tamanho (H1): o código do PR continua sendo 1 linha em `bin/forge-testes`. Changelog em fragmento, coerente com o delta. Commit da volta único, em Conventional Commits em português.
