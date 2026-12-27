---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-prova-arquivo-forma
commit: 89d3fa3cb8b540c479cbf0ae1359b5cec570e69e
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-27
---
# QA: v049, forma da prova de arquivo (PR 1829, E1.4089)

Aprovado. O A3 fechou nas duas pontas. O PR inteiro, contra a `develop`, **não afrouxa controle**: a entrega escolhe as linhas como a `develop` e só passa a recusar mais, e o selo só ganha recusas. O achado anterior A2 foi cortado e não foi reaberto.

Delta lido: e67fa1efbeda030eaadf494a3270845b3f2639d2 até o `commit:`. Os checks do `commit:` estavam concluídos e verdes fora os que esperam o parecer ou o rótulo.

- ci: 89d3fa3cb8b540c479cbf0ae1359b5cec570e69e verde

## Achados
- A4 (recomendado) bin/forge-check:9604 · a recusa nova ensina a escrever a prova, mas não diz o que fazer quando a linha só cita um PQ de outro brief com o tipo: basta tirar o tipo da menção.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A3: o selo recusa a prova fora do começo da linha | `test_prova_tipada_fora_do_comeco_reprova_e_ensina_a_forma`, `test_segunda_prova_na_mesma_linha_reprova`, `test_sonda_s1_da_seguranca` e sonda | marcador, meio do texto, segunda prova | passou |
| A3: brief já selado segue conferido na entrega | `test_a_entrega_le_a_prova_com_qualquer_marcador`, `test_brief_ja_selado_com_a_prova_fora_do_comeco_nao_cumpre` e sonda | os seis marcadores | passou |
| Prova no começo e menção sem tipo passam | `test_a_prova_no_comeco_e_a_mencao_sem_tipo_passam` | menção sem tipo | passou |
| Forma da prova de arquivo (critérios das voltas anteriores) | demais testes de `test_prova_arquivo_forma` | formas aceitas e recusadas | passou |

## Cenários e resultado real

### A3
Sonda com as funções do selo e da entrega, sobre uma prova de arquivo apontando para um caminho inexistente, ao lado de uma prova válida. Os seis marcadores são lista numerada com ponto e com parêntese, sinal de mais, caixa, citação e tabela.

| Versão | Selo | Entrega |
|---|---|---|
| `develop` (base do PR) | passa | reprova |
| Head anterior do PR | passa | não reprova |
| `commit:` | recusa | reprova |

O mesmo resultado nas variações de caixa marcada, título, crase, outros sinais de lista, recuo e meio do texto.

### O PR inteiro contra a `develop`
- Entrega: a escolha da linha é a mesma da `develop`; na prova de arquivo, o que a `develop` reprovava segue reprovado, e a forma que ela dava como "não conferido" agora reprova.
- Selo: a leitura anterior continua igual, e o diff só acrescenta recusas.
- Os demais tipos de prova não mudaram na entrega.

### Mensagem de recusa
Basta para quem escreveu uma prova corrigir sozinho: dá o número do PQ, o tipo e o formato da linha. A exceção é a menção com tipo (A4). Em 32388 arquivos de brief lidos nas pastas locais (contando cópias), nenhuma linha cai na recusa nova, então o A4 não tem caso real hoje.

### Vermelho antes do verde
`forge-testes --vermelho e67fa1efbeda030eaadf494a3270845b3f2639d2 --modulos test_prova_arquivo_forma`:

```text
vermelho: base=e67fa1efbeda head=89d3fa3cb8b5 módulos=test_prova_arquivo_forma (restrito por --modulos)
revertidos à base: bin/forge-check, changelog.d/v049-prova-arquivo-forma.md, docs/qa/v049-prova-arquivo-forma.md, docs/reviews/v049-prova-arquivo-forma.md, docs/security/v049-prova-arquivo-forma.md
Selo.test_prova_tipada_fora_do_comeco_reprova_e_ensina_a_forma · H=ok · B=falha · prova (asserção)
Selo.test_segunda_prova_na_mesma_linha_reprova · H=ok · B=falha · prova (asserção)
SeloEEntrega.test_a_entrega_le_a_prova_com_qualquer_marcador · H=ok · B=falha · prova (asserção)
SeloEEntrega.test_brief_ja_selado_com_a_prova_fora_do_comeco_nao_cumpre · H=ok · B=falha · prova (asserção)
SeloEEntrega.test_sonda_s1_da_seguranca · H=ok · B=erro · prova (exceção)
contagem: não prova (passa na base)=10; prova (asserção)=4; prova (exceção)=1
```
Os 10 que passam no head anterior guardam o que não mudou nesta volta; os 15 passam no `commit:`.

### Mutação
Jobs "mutação (specs do diff)" do CI no `commit:`: os 16 mutantes das specs `tests/mutantes/v049-prova-arquivo-forma.json` e `tests/mutantes/v049-prova-arquivo-forma-2.json` morreram.

`forge-mutante --cobertura --base 91917c8cd01416cb86b49a5623bd14e5f0d0a895`, rc=0: as condições mudadas no PR saem cobertas ou isentas. Com `--base` no head anterior (reprovado), sai rc=1 por uma condição sem mutante, a que esta volta devolveu ao texto da `develop`; ela não muda contra a base do PR.

### Limites
- A suíte inteira não rodou aqui; vale o CI do `commit:`.
- A `develop` avançou; a simulação de merge sai sem conflito, sem teste sobre a árvore mesclada.
- Acessibilidade e permissões de usuário: n/a (ferramenta de linha de comando).
