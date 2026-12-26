---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-diario-mutantes-4
commit: 69e89a75e77cbc42f48d4a59efa9170d944e8cb2
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-24
---
# QA: v049-diario-mutantes-4 (PR 1720, E1.3883)

- ci: 69e89a75e77cbc42f48d4a59efa9170d944e8cb2 verde

Check-runs do head lidos pela API, todos `success` ou `skipped` (os de push na develop e a cobertura informativa).

Aprovado, sem achados. O diff toca dois arquivos de teste, uma spec de mutação e o fragmento do changelog; nenhum código de produção.

Afrouxamento real: não. O teste de pasta fora de projeto ganha duas asserções e não perde nenhuma. As quatro entradas da `tests/mutantes/v0434-integracao-5.json` mudam só os testes citados, com as mesmas guardas e trocas, e os mutantes seguem mortos; o módulo `tests.test_hooks` segue inteiro na suíte.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| As quatro guardas da emenda da `v0434-integracao-5` caem pelo motivo certo e no prazo | `Hooks.test_fixtures_do_amend` | commit enviado, commit local, opção abreviada, caminho depois de `--` | passou no CI (mutação) |
| A guarda do `notebook_path` da `fix-037-uniao-seg` cai pelo motivo certo e no prazo | `ProvaDaSuite.test_pasta_fora_de_projeto_tambem_recusa` | erro interno com a prova no `notebook_path` e sem ela | passou por teste, sonda e leitura; mutante não rodado (ver abaixo) |

## Cenários e resultado real

Testes do diff, na cópia própria (head da branch, que só soma pareceres ao `commit:`):

```
python3 -m unittest tests.test_conformidade_verde.ProvaDaSuite.test_pasta_fora_de_projeto_tambem_recusa tests.test_hooks.Hooks.test_fixtures_do_amend
Ran 2 tests in 21.691s
OK
```

`forge-mutante --conferir --base 45234fbe7c148a22d4f57503f0fb3c8f0f16cdab`: `conferidas: o trecho de cada spec do diff está no lugar`.

### Guardas da emenda
Job `mutação (specs do diff)` do head (1 min 43 s no total, abaixo do prazo de 600 s por execução): as quatro morreram, nenhuma marcada `(erro)`, em `hooks/conformidade.py` linhas 1990, 1991, 3840 e 3862. O filtro do teste novo pega cinco fixtures pela descrição (piso afirmado: 5), que cobrem os dois lados da decisão: recusa do commit já enviado e da forma abreviada, liberação do commit local e do caminho depois de `--`.

### Guarda do `notebook_path`
O CI deste PR não roda a `fix-037-uniao-seg` (spec fora do diff), e a delegação deixou a mutação só no CI. Por isso o mutante não foi executado aqui. O que foi conferido, sem mudar código:

- o trecho que a spec troca aparece uma vez em `hooks/conformidade.py`;
- o teste passa no código atual e afirma que a leitura com erro injetado foi chamada uma vez;
- sonda que chama `prova_fora_de_projeto` com o mesmo erro injetado: com a prova no `notebook_path`, código 2; com nenhum alvo lido (o que o hook enxerga sem o `notebook_path`), código 0. A asserção de recusa do teste espera 2, então cai por asserção, na falha fechada que a guarda protege;
- o teste roda em segundos, longe do prazo.

A execução do mutante fica com a conferência diária.

## Vermelho antes do verde
`forge-testes --vermelho` não se aplica: a entrega não muda código, só teste e spec. O vermelho destes testes é o mutante, nos limites acima.
