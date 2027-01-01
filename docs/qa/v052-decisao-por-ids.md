---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-decisao-por-ids
commit: d837a3c45c6aab150922e1700fc3cd4bbbc965a5
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-31
---
# QA: v052, decisão do dono com o campo `itens` (PR 2035, E900.1408)

Primeiro parecer de QA do PR. Base `585669e0b5f10e409f4be23f7d4798d2228fb160`, head testado `d837a3c45c6aab150922e1700fc3cd4bbbc965a5`.

- ci: d837a3c45c6aab150922e1700fc3cd4bbbc965a5 verde
<!-- gh pr checks 2035: suíte, bateria, mutação das specs do diff, instalação e teto de pulados concluídos em pass; pendentes só os que esperam o parecer ou o rótulo -->

afrouxamento real: não. Motivo: o diff só acrescenta linhas de referência ao brief e um aviso na conferência, que não muda o código de saída. As decisões aplicáveis e as ADRs cobradas seguem iguais, e nenhuma decisão que já entrava deixa de entrar.

## Achados

- A1 (recomendado) bin/forge_decisao_ids.py:16 · faixa de ID com ponto no Entregar não é expandida: Entregar `E900.1 a E900.5` não traz a decisão `itens: E900.3`; OP2 a OP5 funciona. Só falta a referência, sem reprovar nada.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| ID inteiro, subitem e faixa entram (gerar e volta) | cenário pela CLI, `test_decisao_por_ids` | OP5, OP6.2, OP8 na faixa OP7 a OP9 | passou |
| Decisão que cita outro item não entra | cenário pela CLI, sondas S1 e S2 | OP50; OP2 contra OP21 | passou |
| Frase comum com `itens` não vira campo | cenário pela CLI, sondas S3 e S4 | campo no meio da frase | passou (ver S5) |
| Referência que falta só avisa | `NoBrief.test_conferencia_avisa_a_que_falta`, `NaVolta` | código de saída igual com e sem a linha | passou |
| Pedido sem o campo sai igual ao da develop | cenário pela CLI, base contra head | gerar (47 linhas) e volta (36 linhas) | passou, 0 diferenças |

## Sondas

- S1 · campo `itens: OP2`, texto `OP21` · espera: fora · obtido: fora
- S2 · campo `itens: E900.31`, texto `E900.3` · espera: fora · obtido: fora
- S3 · `corte três itens: o de log`, texto `OP2` · espera: fora · obtido: fora
- S4 · `são 15 itens: sim nos itens 1 e 2`, texto `OP2` · espera: fora · obtido: fora
- S5 · `revise, itens: o de log` (após pontuação), texto `OP2` · espera: entra, pela regra de dúvida do módulo · obtido: entra
- S6 · campo `itens: E900.3`, texto `E900.1 a E900.5` · espera: entra · obtido: fora
- S7 · pedidos reais locais, 4871 linhas de decisão · espera: nenhuma entra por dúvida · obtido: 16 com o trecho `itens:` na frase, nenhuma por dúvida

## Cenários e resultado real

Plano: cenário de ponta a ponta com pedido sintético em repositório temporário (`brief gerar` e `brief gerar --volta`, base contra head), sondas na função e leitura dos pedidos reais locais. Sem interface: acessibilidade e E2E de navegador não se aplicam. Sem gatilho de teste de abuso nesta etapa.

- `python3 -m unittest tests.test_decisao_por_ids`: 21 testes, OK.
- Cenário pela CLI, com campo: `gerar` e `volta` com rc 0 e 3 linhas de referência (inteiro, subitem, faixa); as de outro item e de frase comum ficaram fora.
- Cenário pela CLI, sem campo: 0 diferenças entre base e head, nos dois comandos.
- Mutantes (as três specs de `tests/mutantes/v052-decisao-por-ids*.json`, rodada local): 39 de 39 morreram; 5 deles com erro do teste sob o mutante e controle verde. `forge-mutante --cobertura --base 585669e0`: rc 0, nenhuma condição sem mutante.

## Vermelho antes do verde

A ferramenta não deu veredito, porque o módulo de teste carrega o arquivo novo na importação e a base não o tem:

```
vermelho: base=585669e0b5f1 head=d837a3c45c6a módulos=test_decisao_por_ids (restrito por --modulos)
revertidos à base: bin/forge-check, bin/forge_decisao_ids.py, changelog.d/v052-decisao-por-ids.md, docs/indice-forge.md
test_decisao_por_ids · sem veredito (prazo, sinal ou executor sem registro em B)
contagem: sem veredito=1
```

Essa saída não vale como vermelho. A prova foi feita à mão, numa cópia do head com só o `bin/forge-check` da base (módulo novo mantido): `Ran 21 tests`, `FAILED (failures=2, errors=5)`, os 7 testes de integração (`NoBrief` e `NaVolta`). Sem o módulo novo, a carga do teste cai com `FileNotFoundError`.
