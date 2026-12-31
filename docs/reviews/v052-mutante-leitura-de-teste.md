---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-mutante-leitura-de-teste
commit: 7d54081c9fcb55aa36a284aef8883c9f75ae6e36
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-31
---
# Review: nome do teste lido como no unittest e guarda do YAML só coberta quando muda (PR 2045, E900.1443)

Diff lido inteiro: ae85059e5d84c669901dd5d1289de9eda6cbe410..7d54081c9fcb55aa36a284aef8883c9f75ae6e36.

## Achados
- A1 (recomendado) bin/forge-mutante:1104 · reproduzido: aspa sem par num heredoc do `run: |` (ou `$'it\'s'`) inverte a leitura das aspas; o mutante que muda `echo 'a # b'` depois dela sai `sem mutante`. Recusa a mais, nunca a menos; o limite escrito no PR só fala do texto do heredoc, não do comando que vem depois.
- A2 (recomendado) bin/forge-mutante:1167 · reproduzido: mutante que tira a 1.ª guarda e muda a 3.ª, com a 2.ª intacta dentro do `de`, ainda cobre a 2.ª. Igual à base e raro, mas o PR e o changelog dizem que só cobre a guarda cujo conteúdo muda.
- A3 (recomendado) bin/forge-mutante:63 · visto: o `--help` e `skills/qa-testing/referencia.md:46` descrevem a guarda `if:`/`run:` do YAML sem a condição nova; quem recebe `sem mutante` por trocar só o comentário ou a linha vizinha não acha o motivo ali.

## Parecer
Aprovado, sem bloqueante.

- **Nome do teste:** a leitura acompanha o carregador do `unittest`. Em 28.203 conferências sobre módulos gerados ao acaso (classe, função, atribuição, tupla, anotação, herança e `if`/`else`), o head não recusou nenhum teste que o `unittest` acha; a base recusava 2.073. Os aceitos que o `unittest` não acha caíram de 4.504 para 3.089.
- **YAML:** a troca só no comentário, na linha em branco ou na linha vizinha deixa de cobrir a guarda. Dos 354 trechos de mutante de YAML do repositório que ainda batem, 10 mudam de resultado. Li os 10: todos perdem uma guarda que não alteravam, e nenhum perde a que altera. A exceção à regra é a do A2.
- **Os 9 mutantes realinhados (M9, M10, M11, M14 a M17, M20 e M24):** seguem provando a mesma guarda; nenhum ficou mais fraco. A troca de cada um tem o mesmo efeito de antes. No M9 a condição passou a olhar várias definições, e o LT13 prova a parte nova (`all` contra `any`).
- **Testes e mutantes:** a cobertura do diff não aponta condição sem mutante. Os testes de nome comparam a ferramenta com o `unittest` de verdade.
- **Tamanho:** 80 linhas a mais e 24 a menos em `bin/`, dentro do limite por item.

afrouxamento real: sim, pequeno, só no nome do teste; o rótulo é necessário. A maior parte é conserto de recusa errada, mas a conferência também passa a aceitar alguns nomes que não existem e que a base recusava: o teste que só está no ramo do `if` que não rodou, e qualquer teste de um nome que recebe outro valor (1.153 dos casos gerados). O que segura: na rodada dos mutantes, o teste que não existe deixa o controle vermelho (saída 2). No YAML nada afrouxa, só aperta.

## Provas
- `python3 -m unittest tests.test_mutante_leitura_de_teste`: 21 testes, OK.
- `bin/forge-mutante --cobertura --base ae85059e5d84c669901dd5d1289de9eda6cbe410`: rc 0, nenhuma condição sem mutante.
- Sondas próprias, na base e no head: módulos gerados contra o `unittest`, os mutantes de YAML do repositório e 13 trechos de YAML à mão.
- Suíte e mutação do diff (as quatro specs): as do CI, sem refazer.

- ci: 7d54081c9fcb55aa36a284aef8883c9f75ae6e36 verde
