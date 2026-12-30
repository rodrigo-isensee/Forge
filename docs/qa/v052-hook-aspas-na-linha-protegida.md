---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-hook-aspas-na-linha-protegida
commit: d605f237ff16b044581920b646ffb8f86317fbbd
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 0
data: 2026-12-30
---
# QA: v052, aspas na linha protegida (E900.1073, PR 2000)

- ci: d605f237ff16b044581920b646ffb8f86317fbbd verde

afrouxamento real: não. Toda recusa da base observada no lado a lado segue no head, a leitura literal continua ao lado da nova e nenhum teste existente mudou.

## Achados
- A1 (recomendado) hooks/conformidade.py:1961 · um caso da edição, sem relação com aspas e igual na base, ainda não é modelado pela conferência; anterior a este diff; detalhe no relatório ao coordenador.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Edição com aspas de outra forma que muda a linha recusa | test_aspas_de_outra_forma_nao_tiram_a_linha e lado a lado | curvas, retas, mistas, duplas e simples | passou |
| replace_all troca o mesmo trecho que o Edit | os dois testes novos e Edit real | várias formas no mesmo arquivo | passou |
| MultiEdit: cada edição sobre o resultado da anterior | os dois testes novos e lado a lado | segunda edição com aspas de outra forma | passou |
| Edição honesta perto de linha protegida segue livre | test_aspas_fora_da_linha_seguem_livres e lado a lado | acrescentar antes e depois, texto comum | passou |
| O texto previsto é o que o Edit grava, nas aspas | comparação byte a byte com o Edit real | troca de aspas no texto novo | passou |
| Recusas que já existiam seguem | os 5 testes anteriores do módulo | n/a | passou |

## Cenários e resultado real

### Ferramenta Edit em arquivo de rascunho
- Trecho pedido com aspas de outra forma casa com o do arquivo. Quando o trecho do arquivo tem aspa curva, o texto novo recebe a curva do mesmo tipo (duplas e simples em separado, apóstrofo incluído); quando é reto, o texto novo fica como foi pedido.
- Com replace_all e várias formas no arquivo, só a forma do primeiro trecho que casa é trocada.
- O modelo do head, sobre as mesmas edições, dá o mesmo texto da ferramenta, byte a byte, nas edições de aspas dos três rascunhos (o caso do A1 entrou no modelo na forma que a ferramenta aplicou). O da base não dá em nenhum.
- MultiEdit não existe nesta sessão: não foi medido com a ferramenta, só pelo teste e pelo lado a lado.

### Base e head lado a lado (projeto e casa descartáveis)
- Muda a linha, com aspas curvas na linha reta, retas na curva, simples, mistas e replace_all: base recusa e head recusa.
- MultiEdit cuja segunda edição vem com aspas curvas, e remoção da linha inteira com aspas curvas: base libera (saída 0), head recusa (saída 2).
- Edição que só acrescenta nota, mas cujo texto novo grava aspas curvas numa linha reta: base libera, head recusa. É correto: a ferramenta grava a linha com bytes diferentes. O mesmo pedido, com o texto novo na forma do arquivo, sai 0 nos dois.
- Honestas (acrescentar antes e depois da linha, corrigir texto comum, título vizinho, replace_all só no texto comum): saída 0 no head.

### Testes e provas
- `python3 -m unittest -q tests.test_historico_sem_remover_selo`: 7 testes, OK.
- Vermelho antes do verde, `forge-testes --vermelho 15d93b6c49de42a3d3e88e649d4c1ef7a6a15f0f --modulos test_historico_sem_remover_selo`:

```
vermelho: base=15d93b6c49de head=d605f237ff16 módulos=test_historico_sem_remover_selo (restrito por --modulos)
revertidos à base: changelog.d/v052-hook-aspas-na-linha-protegida.md, docs/hooks.md, hooks/conformidade.py
tests.test_historico_sem_remover_selo.HistoricoSemRemoverSelo.test_aspas_de_outra_forma_nao_tiram_a_linha · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=6; prova (asserção)=1
```

  O teste de uso livre passa na base por desenho: guarda contra recusa nova indevida.
- Mutantes: `bin/forge-mutante --cobertura --base 15d93b6c49de42a3d3e88e649d4c1ef7a6a15f0f` sai 0, com as três condições mudadas cobertas e um mutante por operando. A rodada é a do CI do mesmo head: check `mutação (specs do diff)` verde.
- CI do head: os checks concluídos estão verdes; pendentes só os que esperam parecer e rótulo.
- Acessibilidade: não se aplica (sem tela).
