---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-abrir-pr-teste-removido
commit: 354dfa76ac7c9aa7c70803af7fccef910d47445c
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 3
data: 2026-12-25
---
# QA: v052 E900.226 (PR 1765, teste removido na abertura)

Aprovado. O teste removido, e o nome antigo do renomeado, só passa na abertura se o brief dado o declarar. Nenhuma recusa sondada chamou o `gh`.

Afrouxamento real: não. Contra a develop, a mudança só tira do conjunto sempre aceito o `tests/test_*.py` que o HEAD não tem.

- ci: 354dfa76ac7c9aa7c70803af7fccef910d47445c verde

## Achados

- A1 (recomendado) bin/forge-abrir-pr:25 · A docstring ainda diz que a abertura "não acusa testes `tests/test_*.py`". Com a mudança, ela acusa o removido e o nome antigo do renomeado não declarados. Dizer que só o teste presente no HEAD é sempre aceito.
- A2 (recomendado) bin/forge-abrir-pr:174 · A falta nomeia o arquivo e a linha `arquivos:`, mas não diz que o teste foi removido ou renomeado nem a saída (declarar no brief ou restaurar). No renomeado, aparece só o nome antigo.
- A3 (recomendado) bin/forge-abrir-pr:265 · Anterior ao PR: nome de teste com acento sai citado pelo git no diff e não casa a linha `arquivos:`; o removido declarado é recusado na abertura.

## Critério → teste → resultado

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Removido sem declarar é falta, sem `gh` | `test_teste_removido_fora_do_brief_e_falta`; CT-01 | brief sem o arquivo | passou |
| Removido declarado passa | `test_teste_removido_declarado_no_brief_passa`; CT-02 | caminho, glob, pasta e módulo no PQ | passou |
| Renomeado exige o nome antigo | CT-03 | só o novo declarado | passou |
| Novo ou alterado segue aceito | `test_teste_novo_ou_alterado_fora_do_brief_segue_aceito`; CT-04 | presente no HEAD | passou |
| Parecer e spec do pedido seguem aceitos | `test_so_o_teste_removido_exige_declaracao` | ausente no HEAD | passou |
| Mensagem diz o arquivo e o que fazer | CT-01, CT-03 | n/a | diz o arquivo e a linha; a ação fica implícita (A2) |
| Guardas do diff com mutante | spec M1 a M4 | n/a | passou |

## Cenários e resultado real

Sondas em repositórios descartáveis, com o `gh` falso dos testes.

| Cenário | Saída | Chamadas ao `gh` |
|---|---|---|
| CT-01 removido sem declarar | 1, `brief: tests/test_velho.py fora da linha arquivos: do brief` | 0 |
| CT-02 removido declarado (caminho, `tests/test_*.py`, `tests/`, módulo no PQ) | 0 | 1 |
| CT-03 renomeado, nada declarado ou só o novo | 1, acusa o nome antigo | 0 |
| CT-03 renomeado, antigo declarado | 0 | 1 |
| CT-03 movido para `tests/sub/` | 1, acusa os dois (a catraca também barra) | 0 |
| CT-04 novo; alterado; apagado e recriado; criado e apagado na branch | 0 | 1 |
| CT-05 apagado pela base e trazido por merge | 0 | 1 |
| CT-06 oráculo removido: sem declarar e declarado | 1 e 0 | 0 e 1 |
| CT-07 removido sem `--brief` | 0 (sem brief não há escopo) | 1 |
| CT-08 removido com acento, declarado ou não | 1 (A3) | 0 |

Paridade com a conferência da entrega (`linhas_de_entrega` com o `escopo_declarado` do mesmo brief), nos casos removido sem declarar, removido declarado, renomeado só com o novo e renomeado com o antigo: mesmo veredito da abertura (1, 0, 1, 0).

### Vermelho antes do verde

`bin/forge-testes --vermelho 6f4aec9951e982d312a8a2ec26bcead26eb21f50 --modulos test_forge_abrir_pr`, final da saída:

```
tests.test_forge_abrir_pr.RealinhadoComoNoEntrega.test_teste_removido_fora_do_brief_e_falta · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=61; prova (asserção)=1
```

Os outros três testes novos passam na base: guardam o que não podia mudar.

### Mutantes

Lista conferida contra o diff: as duas linhas de guarda têm mutante (M3 e M4 na condição do teste do HEAD; M1 e M2 no filtro).

`bin/forge-mutante --cobertura --base 6f4aec9951e982d312a8a2ec26bcead26eb21f50`:

```
coberta · bin/forge-abrir-pr:172 · tests/mutantes/v052-abrir-pr-teste-removido.json:M3, tests/mutantes/v052-abrir-pr-teste-removido.json:M4 · declarado, não provado
coberta · bin/forge-abrir-pr:175 · tests/mutantes/v052-abrir-pr-teste-removido.json:M1, tests/mutantes/v052-abrir-pr-teste-removido.json:M2 · declarado, não provado
```

A rodada local não executou: o `forge-mutante` recusou duas vezes, com "a máquina está acima do teto: CPU estrangulada no cgroup". A prova é o check-run `mutação (specs do diff) (tests/mutantes/v052-abrir-pr-teste-removido.json)` 160185335200, `success` no head de código; o log dele não foi lido.

### O que não foi verificado

A suíte inteira não rodou à mão: vale o CI do head. Acessibilidade e E2E não se aplicam (ferramenta de linha de comando). Limite já registrado no PR (mais de um brief selado na branch) não foi reavaliado.
