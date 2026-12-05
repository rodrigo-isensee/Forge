---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-verde-obrigatorio-ausente
commit: 04eac5595617809528461c0899e5221d7344a2b4
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049, regras da develop não lidas contam como falha em checks_exigidos (PR #1189, E1.242 e E1.246)

Revalidação 1 (E1.246), só no delta da volta. Li `forge-check parecer delta docs/reviews/v049-verde-obrigatorio-ausente.md`, intervalo `3fe10811..04eac559` (commit `04eac559`, E1.245). No domínio estão `bin/forge-check` (+7 −2), `tests/test_forge_check_pr.py` (+11), `tests/mutantes/v049-verde-obrigatorio-ausente.json` (o mutante da guarda da proteção realinhado) e `changelog.d/v049-verde-obrigatorio-ausente.md` (+1). Fora do delta e já aprovado no parecer de `3fe10811` (E1.242): o resto de `checks_exigidos`, os três chamadores de `checks_ruins` e os outros mutantes das duas specs.

- ci: 04eac5595617809528461c0899e5221d7344a2b4 verde

`gh pr checks 1189` no head `04eac559`: todos os jobs em pass, `instalação (python 3.14)` (e2e) incluso, e as 10 partes da suíte também. Ficam fora `catraca`, `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo. Os `skipping` são os jobs de push na develop.

## O que foi conferido no delta
1. **Faz o que a volta pede (A1 da segurança).** A proteção clássica só conta como lida em dois casos: com `contexts` em lista, ou com `message` igual a `Branch not protected` ou a uma das três de `PROTECAO_SEM_PERMISSAO`. Esses três casos de falta de permissão só avisam, como manda a D-a. Qualquer outra `message` (limite de taxa, 5xx, credencial) cai no `else` e reprova com "proteção de <destino> não lida". O `in` sobre a tupla compara por igualdade, então uma `message` que não seja texto também cai no `else` sem erro. A constante fica perto de `CHECKS_EXIGIDOS_DO_FORGE`, com comentário de origem, e a docstring acompanha a mudança.
2. **Testes.** `test_protecao_sem_permissao_avisa_e_nao_reprova` agora cobre as três mensagens de permissão por subTest. O novo `test_protecao_com_outra_mensagem_reprova` testa o comportamento do ramo de falha com três mensagens e confere que nada sai em `aviso:`. Nenhum dos dois lê a fonte. `python3 -m unittest tests.test_forge_check_pr.ChecksDoHead`: 29 testes OK.
3. **Guarda e mutante.** O delta muda uma linha de guarda (`bin/forge-check:1670`). O mutante dela em `tests/mutantes/v049-verde-obrigatorio-ausente.json` foi realinhado, e o `para` volta ao código antigo, que aceitava qualquer `message`. Rodei o `forge-mutante` só com ele, 1 processo, com a carga abaixo de 8: morreu em `bin/forge-check:1670`. `forge-mutante --cobertura --base 3fe10811`: a linha 1670 está coberta e declarada.
4. **Tamanho e regras.** O delta tem 5 linhas de código, com um comportamento só. `R-CUSTO`: nenhuma leitura nova, só a mesma chamada REST. `R-NEUTRO`: nada de projeto. A linha nova do fragmento descreve a mudança. O commit segue Conventional Commits em português.

## Achados
- A1 (recomendado) bin/forge-check:1657 · O ruleset é lido sem per_page nem --paginate (o padrão é 30). Uma branch com mais de 30 regras ativas perderia, calada, a required_status_checks da página 2. Já era assim antes do item; vira cartão: paginar ou recusar a página cheia.

## Parecer
**Aprovado** no head `04eac5595617809528461c0899e5221d7344a2b4`. A proteção só avisa quando falta permissão; qualquer outra mensagem reprova. O ramo de falha tem teste de comportamento, o mutante dele morreu e o CI do head está verde. O A1 continua recomendado, já existia antes do item e vira cartão depois do merge.
