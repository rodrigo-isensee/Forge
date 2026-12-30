---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-publicar-confere-contrato
commit: 7ebc2996e4a02f63a9feb80c52186a17fd1ca421
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-30
---
# QA: v052, o publicar e a leitura do parecer conferem o contrato (PR 1999, E900.1070)

Base: `15d93b6c49de42a3d3e88e649d4c1ef7a6a15f0f`. Head testado: `7ebc2996e4a02f63a9feb80c52186a17fd1ca421`. Primeira rodada.

- ci: 7ebc2996e4a02f63a9feb80c52186a17fd1ca421 verde

Checks concluídos e verdes, inclusive as dez partes da suíte, a instalação e a mutação das duas specs do diff; pendentes só a espera do parecer e a do rótulo.

afrouxamento real: não. O diff só acrescenta violações ao `parecer publicar` e à leitura do parecer publicado; em nenhum caso da matriz abaixo o head aceita o que a base recusava.

## Achados

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E900.1070: valores fora do aceito, base e head lado a lado | CT-01 | zero, vazio, ausente, repetido, aspas, acima de 1, espaço, comentário | passou |
| E900.1070: pareceres da base seguem aceitos | CT-02 | todos os arquivos de parecer e os modelos | passou |
| E900.1070: a recusa diz o que corrigir | CT-03 | mensagem | passou |
| E900.902: publicar e leitura dão a mesma resposta | CT-01, CT-04 | os dois caminhos | passou |
| Teste novo vermelho antes do verde (R-QA) | CT-05 | base sem a conferência | passou |
| Cada linha de guarda mudada com mutante | CT-06 | cobertura da spec | passou |

## Cenários e resultado real
- CT-01: matriz própria de 33 formas do campo, em repositório descartável com `gh` falso: publicar com veredito aprovado e reprovado, e leitura no `pr`; 99 medidas na base e 99 no head. No head, são aceitas só a linha `contrato: 1` e as variações com branco a mais depois do espaço (dois espaços, tabulação depois do espaço, espaço ou tabulação no fim). As demais são recusadas nos dois caminhos, sem status gravado no publicar. Entram comentário na linha, colado, em linha própria e em marcação; aspas simples e duplas; espaço antes dos dois-pontos; recuo; maiúscula; dígito de outra escrita; separadores de linha que o leitor do cabeçalho não quebra.
- CT-02: 4634 arquivos de parecer da base com `contrato: 1` passam pela conferência nova, nenhum recusado; os seis modelos de parecer passam. Publicar a linha de hoje grava como antes.
- CT-03: a recusa traz o rótulo do arquivo ou do status e `contrato: esperada a linha `contrato: 1`, uma vez no cabeçalho (ADR-0004)`.
- CT-04: a leitura usada pelo `parecer agregar` passa pela mesma função da leitura do `pr` (conferido no código).
- CT-05: `python3 -m unittest -q tests.test_publicar_contrato`: 6 testes, OK. Vermelho:

```
vermelho: base=15d93b6c49de head=7ebc2996e4a0 módulos=test_publicar_contrato (restrito por --modulos)
revertidos à base: bin/forge-check, changelog.d/v052-publicar-confere-contrato.md
mantidos no HEAD: tests/mutantes/v049-g2-c4-corpo-conferido.json, tests/mutantes/v052-publicar-confere-contrato.json, tests/test_publicar_contrato.py
tests.test_publicar_contrato.NoPr.test_aceito_vale · H=ok · B=ok · não prova (passa na base)
tests.test_publicar_contrato.NoPr.test_fora_do_aceito_nao_vale · H=ok · B=falha · prova (asserção)
tests.test_publicar_contrato.NoPublicar.test_aceito_publica · H=ok · B=ok · não prova (passa na base)
tests.test_publicar_contrato.NoPublicar.test_fora_do_aceito_recusa_sem_chamar_o_gh · H=ok · B=falha · prova (asserção)
tests.test_publicar_contrato.NoPublicar.test_o_corpo_nao_conta · H=ok · B=ok · não prova (passa na base)
tests.test_publicar_contrato.NoPublicar.test_todo_tipo_de_parecer · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=3; prova (asserção)=3
```

Os três que passam na base guardam o que não pode mudar (linha aceita e texto depois do cabeçalho).

- CT-06: `bin/forge-mutante --cobertura --base 15d93b6c49de42a3d3e88e649d4c1ef7a6a15f0f`: rc=0. A condição nova e as duas chamadas têm mutante na spec do pedido; a linha ajustada na spec anterior mantém a guarda e o teste. A rodada de mutantes é a do CI do head (job `mutação (specs do diff)`, as duas specs verdes), sem rodada local, por ordem do brief.

## Acessibilidade e permissões
`n/a`: mudança de linha de comando, sem tela nem permissão nova.
