---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-prova-arquivo-forma
commit: 3e1f58a8f629b15574c8832ac041db09e250d644
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 2
data: 2026-12-27
---
# QA: v049, forma da prova de arquivo (PR 1829, E1.4067)

Aprovado. A forma errada deixa de passar no selo e na entrega, o brief já selado tem saída, e nenhuma prova certa dos últimos 2 dias passou a ser recusada. Os dois achados são recomendados e não devolvem.

Os checks do `commit:` estavam concluídos e verdes fora `bateria` e `catraca` (espera); `bateria (pareceres)` também passou.

- ci: 3e1f58a8f629b15574c8832ac041db09e250d644 verde

## Achados
- A1 (recomendado) bin/forge-check:13477 · a entrega lê qualquer linha do Pronto quando que cite `PQ-n (arquivo)`; o selo, só a que começa por PQ. Prosa assim sela (rc=0) e a entrega reprova (antes cumpria). Sai corrigindo e selando de novo.
- A2 (recomendado) bin/forge-check:13344 · `test -f`, `-d` e `-s` só conferem que o caminho existe no commit: `test -f` de uma pasta ou `-s` de arquivo vazio dá ok. Já era assim na base e o PR o declara como não verificado.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Brief com prova certa sela e cumpre | CT-01, `test_as_quatro_formas_passam`, `test_a_entrega_confere_as_formas_aceitas` | as quatro opções, caminho com `./`, aspas, absoluto | passou |
| Prova errada reprova no selo, sem gravar | CT-02, `test_outra_forma_reprova_e_ensina_a_certa`, `test_o_selo_recusa_a_forma_e_nao_grava` | vazio, sem crase, aspa aberta, dois caminhos, outro comando | passou |
| Brief já selado com prova errada: entrega reprova até corrigir e selar | CT-03, `test_brief_antigo_ja_selado_reprova_e_sai_ao_corrigir_e_selar_de_novo` | corrigir sem selar de novo segue reprovando | passou |
| O gerador só escreve forma aceita | `test_o_gerador_so_escreve_forma_aceita` | n/a | passou |
| Nenhuma prova certa recente passa a ser recusada | CT-04 | briefs de 2 dias | passou |

## Cenários e resultado real

### CT-01 a CT-03: caminho de quem usa, head contra a base 91917c8cd
Repositório de teste, com `brief selar` e `entrega` de verdade.

| Cenário | Head 3e1f58a8f | Base (develop do brief) |
|---|---|---|
| Prova certa | sela, rc=0; entrega cumpre, rc=0 | igual |
| `test -x` no selo | rc=1, sem selo, a mensagem ensina a forma | sela, rc=0 |
| `test -x` já selado, na entrega | rc=1, manda corrigir e selar de novo | cumpre, rc=0, "não conferido" |
| Corrigido sem selar de novo | rc=1 | rc=1 |
| Corrigido e selado de novo | sela e cumpre, rc=0 | n/a (já tinha cumprido) |
| Prosa que cita `PQ-3 (arquivo)` (A1) | sela, rc=0; entrega rc=1 | sela e cumpre, rc=0 |

### CT-04: briefs dos últimos 2 dias, só leitura
Funções do head e da base aplicadas às linhas do `Pronto quando`, sem rodar `entrega` nem gravar.

```text
briefs 542 com prova arquivo 417 provas 417 aceitas 417 recusadas 0
```
Nenhuma linha de diferença no veredito do selo entre base e head. A conferência de existência das formas aceitas não mudou no diff.

### Vermelho antes do verde
`bin/forge-testes --vermelho 91917c8cd01416cb86b49a5623bd14e5f0d0a895 --modulos test_prova_arquivo_forma`, rc=0:

```text
vermelho: base=91917c8cd014 head=3e1f58a8f629 módulos=test_prova_arquivo_forma (restrito por --modulos)
revertidos à base: bin/forge-check, changelog.d/v049-prova-arquivo-forma.md
mantidos no HEAD: tests/mutantes/v049-prova-arquivo-forma.json, tests/test_prova_arquivo_forma.py
Selo.test_a_forma_so_e_cobrada_da_prova_de_arquivo · H=ok · B=ok · não prova (passa na base)
Selo.test_as_quatro_formas_passam · H=ok · B=ok · não prova (passa na base)
Selo.test_outra_forma_reprova_e_ensina_a_certa · H=ok · B=falha · prova (asserção)
SeloEEntrega.test_a_entrega_confere_as_formas_aceitas · H=ok · B=ok · não prova (passa na base)
SeloEEntrega.test_a_entrega_reprova_as_outras_formas · H=ok · B=falha · prova (asserção)
SeloEEntrega.test_brief_antigo_ja_selado_reprova_e_sai_ao_corrigir_e_selar_de_novo · H=ok · B=falha · prova (asserção)
SeloEEntrega.test_o_gerador_so_escreve_forma_aceita · H=ok · B=erro · prova (API ausente)
SeloEEntrega.test_o_selo_recusa_a_forma_e_nao_grava · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=3; prova (API ausente)=1; prova (asserção)=4
```
Os três que passam na base guardam o que não podia mudar.

### Mutação
Job "mutação (specs do diff)" do CI no PR (check-run verde no `commit:`), spec `tests/mutantes/v049-prova-arquivo-forma.json`: os 8 declarados morreram, nas guardas abaixo.

| Guarda em `bin/forge-check` | O que barra | Mortos |
|---|---|---|
| 9575 | comando que o leitor não separa | 1 |
| 9578 | número de argumentos, comando, opção e caminho vazio | 4 |
| 9610 | cobrança no selo, só da prova de arquivo | 2 |
| 13338 | reprovação na entrega | 1 |

A rodada local de `bin/forge-mutante` não executou: o semáforo saiu 3 (CPU estrangulada no cgroup). `bin/forge-mutante --cobertura --base 91917c8cd01416cb86b49a5623bd14e5f0d0a895`, rc=0: as três linhas de condição mudadas (9578, 9610, 13339) saem cobertas, e duas linhas da base saem isentas com motivo, coerente com o diff.

### Limites
- A suíte inteira não rodou aqui; vale o CI do `commit:`.
- Uma rodada local que somava o módulo vizinho de selo e entrega passou do prazo de 500 s e não conta como evidência.
- Acessibilidade e permissões de usuário: n/a (ferramenta de linha de comando).
