---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-catraca-diz-a-causa
commit: 61c949db722c2e1681f1eb2612ba1d1893133c1b
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 2
data: 2026-12-29
---
# QA: catraca diz a causa (PR 1983, v052 E900.932)

Quem é barrado pela catraca passa a ler a causa e o que fazer, sem rastro de erro, nos dois casos do pedido. O que ela barra não muda: em 37 casos, develop (c21712d93) e head deram o mesmo código de saída.

afrouxamento real: não. O cálculo do que o rótulo libera e da espera não mudou: o aviso novo vai numa lista à parte, só impressa e resumida, que não entra em `viol` nem em `custo`. O arquivo fora do UTF-8 já saía 1 pela exceção solta e segue saindo 1, antes de qualquer consulta ao rótulo. Quem importa o `main` segue recebendo a exceção.

- ci: 61c949db722c2e1681f1eb2612ba1d1893133c1b verde

No `gh pr checks 1983`, pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`; `mutação (specs do diff)` passou com `tests/mutantes/v052-catraca-diz-a-causa.json`.

## Achados
- A1 (recomendado) tests/catraca.py:190 · Nome de arquivo fora do UTF-8: a saída não diz qual e manda salvar o conteúdo, quando o conserto é renomear. Reproduzido com byte inválido no nome, em docs/regras/ e em hooks/. O código de saída segue 1.
- A2 (recomendado) tests/catraca.py:2894 · Sem PR_TITULO no ambiente (rodada local), a regra não declarada sai como "o título do PR não declara", sem título algum ter sido lido. Reproduzido com regra removida e título vazio; o CI passa o título.

## Critério → teste → resultado
O pedido não numera critérios; os CA abaixo vêm das entregas do brief.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: mesmo código de saída na develop e no head | CT-01 | saídas 0, 1 e 3 | passou |
| CA-2: arquivo fora do UTF-8 diz o nome, a causa e o que fazer, sem rastro de erro | CT-02 | conteúdo na base ou no head; nome inválido | passou, ressalva A1 |
| CA-3: rótulo posto sem a regra no título diz o ID e a marca | CT-03 | sem marca, marca sem ID, ID errado, ID fora dos colchetes, parte declarada | passou, ressalva A2 |
| CA-4: a saída não traz conteúdo do arquivo nem título, e o nome não forja linha | CT-04 | quebra de linha e `::` no nome | passou |
| CA-5: nenhum controle fica mais fraco | CT-01 e CT-05 | rótulo ausente, velho, custo, falha do git | passou |

## Cenários e resultado real
- CT-01, lado a lado em repositórios descartáveis, fora da árvore: 37 casos, 0 com código diferente. Cobriu limpo, protegido, regra com e sem rótulo, rótulo anterior ao push, custo, as três esperas do modo de regras, os modos pareceres, pr-texto e degrau, base inexistente e locale C.
- CT-02: conteúdo fora do UTF-8 em regra, hook, config (head e base), teste e documento comum. Na develop, rastro de erro; no head, uma violação com o nome e "o rótulo não libera". Nome de arquivo inválido e JSON de eventos inválido (opção só de teste) saem com a mensagem sem nome.
- CT-03: o título sugerido traz todas as regras violadas; posto no título com o rótulo, o caso de três regras sai 0 nas duas versões. Com R-CUSTO junto, o ID de custo não é sugerido e a recusa continua.
- CT-04: o nome com quebra de linha e `::error::` sai numa linha só, sem comando de workflow.
- CT-05: `bin/forge-mutante --cobertura --base c21712d93` saiu 0, com as linhas 190, 2893 e 2894 de `tests/catraca.py` cobertas; a mutação é a do CI.
- `tests/test_catraca_mensagens.py`: 9 testes, OK.
- Acessibilidade, permissões de usuário e E2E: não se aplicam (só saída de texto de script).

## Vermelho antes do verde
`bin/forge-testes --vermelho c21712d9345f7c7fbe82cdf48d26b31984b73ab2 --modulos test_catraca_mensagens`, rodado como root (aviso da ferramenta).

```
vermelho: base=c21712d9345f head=61c949db722c módulos=test_catraca_mensagens (restrito por --modulos)
revertidos à base: changelog.d/v052-catraca-diz-a-causa.md, tests/catraca.py
mantidos no HEAD: tests/mutantes/v052-catraca-diz-a-causa.json, tests/test_catraca_mensagens.py
contagem: não prova (passa na base)=3; prova (API ausente)=2; prova (asserção)=2; prova (exceção)=2
```

Os três que passam na base guardam o que não pode mudar (custo sem sugestão, regra declarada sem aviso, nome sem forjar linha).
