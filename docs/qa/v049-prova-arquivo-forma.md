---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-prova-arquivo-forma
commit: e67fa1efbeda030eaadf494a3270845b3f2639d2
parecer: reprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 1
data: 2026-12-27
---
# QA: v049, forma da prova de arquivo (PR 1829, E1.4081)

Reprovado, por um achado novo dentro do delta. O achado anterior da prosa (A1) fechou: a linha de texto corrido sela e a entrega não a reprova mais. Para fechá-lo, a entrega passou a reconhecer só a linha que começa pela prova em certos formatos, e itens em outros formatos, que ela conferia, agora ficam de fora sem o selo recusar. Isso afrouxa o controle.

Delta lido: 6af5c0da6b4345f75fcef5aa83acf4740bf09970 até o `commit:`. Os checks do `commit:` estavam concluídos e verdes fora os que esperam o parecer ou o rótulo.

- ci: e67fa1efbeda030eaadf494a3270845b3f2639d2 verde

## Achados
- A2 (recomendado) bin/forge-check:13355 · as opções de tipo e tamanho do `test` só conferem que o caminho existe no commit. Já era assim na base e o PR o declara; não reaberto.
- A3 (bloqueante) bin/forge-check:9574 · prova em item de lista de outro formato, antes conferida na entrega, agora é ignorada; o selo não recusa se houver outra prova válida. Falso verde de `R-PROVA`, para qualquer tipo de prova.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Brief com prova certa sela e cumpre | `test_as_quatro_formas_passam`, `test_a_entrega_confere_as_formas_aceitas` | formas aceitas | passou |
| Prova errada reprova no selo e na entrega | `test_outra_forma_reprova_e_ensina_a_certa`, `test_a_entrega_reprova_as_outras_formas`, `test_o_selo_recusa_a_forma_e_nao_grava` | caminho que sempre existe, mais de um comando | passou |
| Texto depois da prova não vira segundo comando | `test_texto_depois_da_prova_nao_e_segundo_comando` | palavra que termina em `test` | passou |
| Brief já selado sai corrigindo e selando de novo | `test_brief_antigo_ja_selado_reprova_e_sai_ao_corrigir_e_selar_de_novo` | corrigir sem selar de novo | passou |
| Texto corrido que cita prova não reprova a entrega (A1) | `test_selo_e_entrega_leem_as_mesmas_linhas` e sonda | menção no meio da linha | passou |
| O que a entrega conferia segue conferido ou é recusado no selo | sonda base contra o `commit:` | formatos de item de lista | **falhou** (A3) |
| O gerador só escreve forma aceita | `test_o_gerador_so_escreve_forma_aceita` | n/a | passou |

## Cenários e resultado real

### Afrouxamento (A3)
Sonda com as funções do selo e da entrega, na base 91917c8cd e no `commit:`, sobre uma prova de arquivo apontando para um caminho inexistente, ao lado de uma prova válida:

| Linha | Base | `commit:` |
|---|---|---|
| Item no formato padrão | entrega reprova | entrega reprova |
| Item em outros formatos de lista | entrega reprova | entrega ignora; selo passa |

Esperado: o que era conferido segue conferido, ou o selo recusa a linha, e a menção em prosa continua fora. Os formatos exatos estão no relatório ao autor.

Alcance nos briefs gravados: 16184 briefs e 46716 itens com tipo de prova, nenhum nos formatos que escapam. O defeito é latente, mas o brief escrito à mão o alcança.

### Briefs recentes
Nas 421 provas de arquivo dos últimos 2 dias, nenhuma passa a ser recusada em relação ao head anterior do PR.

### Vermelho antes do verde
`forge-testes --vermelho 6af5c0da6b4345f75fcef5aa83acf4740bf09970 --modulos test_prova_arquivo_forma`, rc=0:

```text
vermelho: base=6af5c0da6b43 head=e67fa1efbeda módulos=test_prova_arquivo_forma (restrito por --modulos)
revertidos à base: bin/forge-check, changelog.d/v049-prova-arquivo-forma.md
Selo.test_outra_forma_reprova_e_ensina_a_certa · H=ok · B=falha · prova (asserção)
SeloEEntrega.test_a_entrega_confere_as_formas_aceitas · H=ok · B=falha · prova (asserção)
SeloEEntrega.test_o_gerador_so_escreve_forma_aceita · H=ok · B=falha · prova (asserção)
SeloEEntrega.test_selo_e_entrega_leem_as_mesmas_linhas · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=6; prova (asserção)=4
```
Os 6 que passam no head anterior guardam o que não podia mudar; os 10 passam no `commit:`.

### Mutação
Jobs "mutação (specs do diff)" do CI no `commit:`: os 15 mutantes das specs `tests/mutantes/v049-prova-arquivo-forma.json` e `tests/mutantes/v049-prova-arquivo-forma-2.json` morreram. Um deles, o do selo que pula a linha que não é prova, morreu por erro do teste, que passa sem ele. `forge-mutante --cobertura --base 6af5c0da6b4345f75fcef5aa83acf4740bf09970`, rc=0: as linhas de condição mudadas saem cobertas.

### Limites
- A suíte inteira não rodou aqui; vale o CI do `commit:`.
- A `develop` avançou e mexeu em `bin/forge-check`; a simulação de merge sai sem conflito, sem teste sobre a árvore mesclada.
- Acessibilidade e permissões de usuário: n/a (ferramenta de linha de comando).
