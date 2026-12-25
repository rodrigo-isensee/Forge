---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-mapa-cobre-no-teste
commit: abbcba5029c82ce5f0a34e2bca11694a72e2f6c1
parecer: reprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 2
data: 2026-12-25
---
# QA: v052, `COBRE` no módulo de teste, 2.ª rodada (E900.118, PR 1746)

Reprovado: a suíte do CI está vermelha neste head, por um teste que este delta escreveu. O comportamento pedido funciona.

Delta julgado: `0e7c9eb29..abbcba502` em `bin/` e `tests/`.

## Achados

- A4 (bloqueante) tests/test_mapa_calculado.py:193 · `CobreNoCorte.afetados` monta `ambiente` sem `sem_manutencao` e roda `git init`: `test_ambiente_git.LeituraEstatica` falha (suíte, parte 6/10, no CI e aqui). Montar o ambiente pelo ponto único.
- A2 (recomendado) bin/forge-testes:1686 · Segue em parte: a forma `COBRE = ("bin/x",)` está na falha, no aviso do mapa e no comentário do topo, mas `--help` não cita `COBRE`: o argparse usa uma descrição fixa. Levar a forma à descrição ou a um `epilog`.
- A5 (recomendado) bin/forge-testes:512 · A varredura nova soma 2 testes ao total: em diff de `tests/` cujo plano na develop dá 999 ou 1.000, o total passa do limite e o corte tira módulo que a develop rodava. Não contar as varreduras no limite.

## Perguntas do pedido

**Quem escreve `COBRE` errado descobre no envio local e entende a forma certa?** Depende do envio. O envio padrão não roda teste (envio leve), então só o CI acusa. Com `FORGE_PREPUSH_SUITE=afetados`, ou rodando `bin/forge-testes --afetados`, sim: em cópia de brinquedo, com um `COBRE` sem a vírgula e outro com caminho errado, o plano cortado manteve `test_testes_tocados.CobreDeclarado`, e a falha disse o motivo de cada um e a forma da tupla. O `--help` não ensina a forma (A2).

**O aviso diz por que o módulo declarante saiu, nos dois cortes?** Sim. Os dois dizem que quem declara entra depois da regra do mapa, só enquanto cabe no limite, e listam os cortados; a abertura muda conforme o corte. Os testes de `CobreNoCorte` cobrem os dois.

**Algum módulo que a develop rodava sai do plano?** Na amostra, não: 54 diffs (arquivo único, três arquivos e cinco fixos), comparando o `bin/forge-testes` da develop com o do head na mesma cópia, sem declaração e com declarações de brinquedo (uma boa, de 300 testes, e uma malformada, de 150). 41 e 46 deles passaram do limite; nenhum perdeu módulo. Fora da amostra, numa sonda de borda, há a janela do A5: plano de 996 a 998 testes fica igual, o de 999 e o de 1.000 perdem o módulo que cita o teste mudado. O CI roda tudo.

**A1, A2 e A3 da 1.ª rodada?** A1 resolvido (`CobreDeclarado` entrou em `VARREDURAS` e aparece no plano cortado). A2 em parte (acima). A3 resolvido no aviso e no comentário do topo; o `--help` é o mesmo ponto do A2.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O `COBRE` malformado não tira do plano local quem já rodava | `CobreNoCorte.test_o_malformado_de_outro_modulo_nao_tira_quem_ja_rodava` | plano sem o `COBRE` abaixo, no limite e acima | passou |
| O declarante entra depois da regra, enquanto cabe, e o aviso diz | `CobreNoCorte.test_o_declarado_fica_enquanto_cabe_e_o_aviso_diz_por_que_sai` | 999 e 1.000 testes no módulo | passou |
| A conferência do `COBRE` sobrevive ao corte | `VarredurasNoPlano.test_o_corte_do_plano_grande_mantem_as_varreduras` | plano acima do limite | passou |
| A falha mostra a forma certa | `CobreDeclarado` e a sonda de brinquedo | tupla sem vírgula, caminho inexistente | passou |
| Guarda de git dos módulos de teste | `test_ambiente_git.LeituraEstatica` | `ambiente` sem o ponto único | falhou (A4) |

## Cenários e resultado real

Testes do delta no head (`test_ambiente_git.LeituraEstatica`, `test_mapa_calculado`, `CobreDeclarado`, `VarredurasNoPlano`): 33 rodados, 1 falha, a do A4.

Vermelho antes do verde, contra o código aprovado:

```
vermelho: base=0e7c9eb2998e head=abbcba5029c8 módulos=test_mapa_calculado.CobreNoCorte,test_testes_tocados.VarredurasNoPlano (restrito por --modulos)
revertidos à base: bin/forge-testes, changelog.d/v052-mapa-cobre-no-teste.md, docs/qa/v052-mapa-cobre-no-teste.md, docs/reviews/v052-mapa-cobre-no-teste.md, docs/security/v052-mapa-cobre-no-teste.md
contagem: não prova (passa na base)=2; prova (asserção)=3
```

Mutantes: os cinco jobs de mutação do diff passaram no CI deste head, o da spec `-4` inclusive; não os repeti aqui. `bin/forge-mutante --cobertura --base 0e7c9eb29` lista todas as condições mudadas como declaradas.

CI de `abbcba502`: suíte com 9 partes verdes e a parte 6/10 vermelha (A4). A rodada seguinte, sobre os pareceres dos outros portões, repetiu a falha.

## Afrouxamento

afrouxamento real: não. Comparado com a develop, nenhuma regra, teste ou guarda sai; a conferência do `COBRE` ficou mais explícita e entrou nas varreduras. O efeito do A5 é só no plano local, e a suíte inteira segue no CI do PR.

Não cumprido, por ordem: `forge-check pr --previo`.
