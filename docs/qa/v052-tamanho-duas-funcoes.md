---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-tamanho-duas-funcoes
commit: f9517063f11baaa6b6c50331a9bf4f6b41ed0e29
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2027-01-01
---
# QA: v052, corte sugerido por função (E900.1761, PR 2093)

## Parecer
Aprovado, com um achado recomendado de severidade baixa. Nos casos pedidos pela etapa, a soma por função bate com a do arquivo, e os dois testes novos falham na base e passam no head.

- ci: f9517063f11baaa6b6c50331a9bf4f6b41ed0e29 verde
<!-- `gh pr checks 2093` com o head no commit acima: suíte em 10 partes, instalação, verificações longas, mutação, catraca (conferência) e bateria (pareceres) verdes. Pendentes só os status que esperam parecer ou rótulo: `bateria (espera parecer)`, `catraca (espera rótulo)` e `pareceres` (faltam parecer-qa e parecer-seguranca). Pulados: a cobertura informativa e os jobs que só rodam no push da develop. -->

## Achados
- A1 (recomendado) bin/forge_tamanho.py:164 · um retorno de carro solto seguido de `+` numa linha somada vira linha a mais na leitura em modo texto: o corte sugerido mostra número negativo no contexto (-1). Total, teto e recusa não mudam. Caso artificial.

## Sondas
- S1 · `minha-funcao() {` nova em arquivo de shell · espera: segue no contexto, como antes · obtido: tudo no contexto, soma 3 de 3
- S2 · `function outra {` nova em arquivo de shell · espera: segue no contexto, como antes · obtido: tudo no contexto, soma 3 de 3
- S3 · `def` sem recuo dentro de texto entre aspas triplas · espera: leitura por linha, sem análise de sintaxe · obtido: 2 linhas vão para o nome do texto, soma 3 de 3
- S4 · arquivo sem quebra de linha no fim com função nova · espera: a função leva as linhas dela · obtido: contexto 1 e função 2, soma 3 de 3

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Soma por função igual à do arquivo nos casos da etapa | CT-01 a CT-08 | uma linha removida; arquivo sem função | passou |
| Dois testes novos falham na base e passam no head | CT-09 | base do PR | passou |
| Testes que já existiam estão iguais | CT-10 | `n/a` | passou |
| Mutação pelo check do CI no head | CT-11 | cada linha de guarda mudada | passou |
| Catraca aponta só o arquivo protegido | CT-12 | arquivo protegido | passou |

## Cenários e resultado real
CT-01 a CT-08 rodaram em repositórios descartáveis, com `git diff -U0` de verdade, e o numstat como referência. Número do numstat, depois a divisão no head; na base, tudo ficava no contexto do trecho.

| Cenário | Caso | numstat | divisão no head |
|---|---|---|---|
| CT-01 | uma função nova | 4 | velha 2, nova 2 |
| CT-02 | duas funções novas | 9 | velha 2, um 4, dois 3 |
| CT-03 | classe com métodos | 8 | velha 2, K 6 |
| CT-04 | função com outra dentro | 6 | velha 2, fora 4 |
| CT-05 | linha removida; troca mais função nova | 1; 5 | velha 1; velha 3, nova 2 |
| CT-06 | arquivo sem função | 4 | A 4 |
| CT-07 | shell: duas funções novas; sem função | 10; 2 | velha 2, um 4, dois 4; set 2 |
| CT-08 | `corte_do_intervalo` de ponta a ponta, 4 arquivos, 2 acima do teto com funções novas | 537 | soma das unidades 537; cada arquivo bate com o numstat dele |

Não há caso de permissão, teclado ou falha de API: a mudança é o texto de uma sugestão calculada a partir do diff. A falha do git no corte não mudou.

CT-09, `forge-testes --vermelho aafe24463cf1cbf709e2c2bc8fccab8087c896c6 --modulos test_forge_tamanho` (rc=0):

```
vermelho: base=aafe24463cf1 head=f9517063f11b módulos=test_forge_tamanho (restrito por --modulos)
revertidos à base: bin/forge_tamanho.py, changelog.d/v052-tamanho-duas-funcoes.md
mantidos no HEAD: tests/mutantes/v052-tamanho-duas-funcoes.json, tests/test_forge_tamanho.py
tests.test_forge_tamanho.CorteSugerido.test_duas_funcoes_novas_no_trecho_levam_cada_uma_as_suas_linhas · H=ok · B=falha · prova (asserção)
tests.test_forge_tamanho.CorteSugerido.test_metodo_de_classe_nova_fica_na_classe · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=74; prova (asserção)=2
```

A ponta da develop (f55cc27c22776c2b9ffaca273d1cb906e4e97810) não mudou `bin/forge_tamanho.py`, `bin/forge-check` nem `tests/test_forge_tamanho.py` em relação à base, e a simulação de merge sobre ela não tem conflito.

CT-10: `git diff --numstat` do teste é 13 linhas somadas e 0 removidas.

CT-11: job `mutação (specs do diff)` do CI, verde, spec `tests/mutantes/v052-tamanho-duas-funcoes.json`: os mutantes das guardas em `bin/forge_tamanho.py` nas linhas 139 (decorador e comentário), 141 (função nova), 143 (linha sem recuo) e 166 (contexto zerado) morreram. `bin/forge-mutante --cobertura --base aafe24463cf1cbf709e2c2bc8fccab8087c896c6` lista as quatro como cobertas (rc=0). Não rodei mutação local nem a suíte.

CT-12, `tests/catraca.py --modo regras` contra a base: uma só recusa, `mudança em bin/forge_tamanho.py` (R-CONFORMIDADE, arquivo protegido).

## Afrouxamento
afrouxamento real: não. A catraca recusa porque o arquivo é protegido. A mudança só redistribui, entre os nomes do corte sugerido, linhas já contadas: teto, contagem que reprova, linha de motivo e recusa de abertura ficam como estavam, e nenhum teste existente foi alterado.
