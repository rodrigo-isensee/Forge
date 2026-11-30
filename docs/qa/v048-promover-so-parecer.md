---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-promover-so-parecer
commit: 323343eaca2755d1ac8a9fe11bd056b1f20ae598
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-30
---
# QA: v048 E14.714 (promover-homolog, passo 1c)

## Achados
- A1 (recomendado) scripts/promover-homolog.py:122 · parecer cujo frontmatter foi perdido sai da conta só com aviso em stdout e não barra a promoção; confirmar que `forge-check docs` recusa .md de parecer sem frontmatter, senão o parecer reprovado corrompido passa.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Obrigação: .md sem frontmatter na pasta de parecer não barra e é dito na saída | test_documento_sem_frontmatter_nao_e_parecer_e_sai_da_conta | vazio de frontmatter | passou; vermelho na base (B=falha) |
| Parecer com frontmatter não aprovado segue barrando | mesmo teste (x.md reprovado, tempos fora do erro) e test_parecer_sem_frontmatter_ou_sem_valor_para | valor de `parecer` ausente ou reprovado | passou |
| Guardas das linhas 124 e 131 | forge-mutante M1 e M2 | condição mudada no diff | M1 e M2 morreram |

## Cenários e resultado real
- Ponto do brief: o teste existente test_parecer_sem_frontmatter_ou_sem_valor_para passou a cobrir só o frontmatter sem o valor. Não afrouxa a conferência de parecer (ADR 0004: sem frontmatter não é parecer); tira da conta só o que não é parecer, e o caso antigo ganhou teste próprio com a asserção da saída. Resta o risco do A1, recomendado.
- Suíte do módulo local: 48 testes OK. `forge-testes --vermelho origin/develop --modulos test_promover_homolog`: `vermelho: base=d2e949a4be52 head=323343eaca27`; contagem: não prova (passa na base)=47; prova (asserção)=1.
- `forge-mutante tests/mutantes/v048-promover-so-parecer.json`: M1 morreu (promover-homolog.py:124), M2 morreu (:131). Cobrem as duas linhas de guarda mudadas.
- CI do head: pendente na consulta (suíte 1/5 a 5/5 e e2e pendentes; catraca e catraca (conferência) com fail, causa não lida: log sem acesso na sandbox). Sem linha `ci:`; o CI verde do head fica para o portão.
