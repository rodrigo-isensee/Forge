---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-catraca-renomear-teste
commit: fd9faa6e08a38bbca96f8a03f34ca5eb86a5da46
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-30
---
# QA: v052, teste só renomeado na catraca (PR 2038, E900.1350)

afrouxamento real: sim. O teste sem asserção à vista, renomeado com o mesmo `def` na mesma classe do mesmo módulo, deixa de pedir o rótulo, mesmo que outra linha do módulo passe a anular o nome novo (caminho que já existe hoje sem renomear).

## Achados

- A1 (recomendado) tests/catraca.py:885 · o par pelo corpo refaz o `ast.dump` a cada candidato e cresce com o quadrado: num módulo sintético, 10 testes sem asserção trocados levam 0,08 s, 61 levam 1,1 s e 300 levam 33 s. No tamanho real (máximo de 16 por módulo) não pesa.

## Sobre o achado

Teste de negócio de A1: não (o custo só aparece em caso sintético). Correção mínima, se feita: guardar o resultado de `_sem_o_nome` por `def`.

## Critério → teste → resultado

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Renomear teste real passa; na base barra | CT-01, CT-02 | teste sem asserção à vista, módulo de controle | passou |
| Dois renomeados no mesmo commit | CT-03 | mais de um par | passou |
| Um nome novo para dois apagados | CT-04 | um novo serve a um só | passou |
| Apagar, esvaziar, pular | CT-05 a CT-07 | decorador, corpo e classe | passou |
| Mover de classe ou de módulo | CT-08 | classe e módulo | passou |
| Trocar por outro sem relação | CT-09 | corpo diferente | passou |
| Nome com valor esperado ou argumento mudado | CT-10 | literal e argumento | passou |
| Mensagem diz o motivo | CT-11 | saída da CLI | passou |
| O tempo não cresce | CT-12, CT-13 | maior módulo real e pior caso sintético | passou no tamanho real; ver A1 |

## Cenários e resultado real

Rodados em 0667929e. O head fd9faa6e é o merge da develop 7b8e773c sobre ele: o patch-id do diff contra a develop é o mesmo antes e depois (0e40fc4b), e os testes locais não foram refeitos.

Commits de verdade numa cópia descartável, com `regra_testes_afrouxados` do head e da base (`6405e843`) sobre os módulos reais `tests/test_forge_controle.py` e `tests/test_hooks_conformidade_formas.py`.

| CT | Ataque | Head | Base |
|---|---|---|---|
| 01 | renomear um teste real | passa | barra |
| 02 | renomear num módulo de controle | passa | barra |
| 03 | dois renomeados | passa | barra os 2 |
| 04 | um nome novo para dois apagados | barra 1 | barra 2 |
| 05 | apagar | barra | barra |
| 06 | esvaziar renomeando (`pass`, só docstring) e sem renomear | barra | barra |
| 07 | pular renomeando (decorador, `skipTest` no corpo, classe pulada) | barra | barra |
| 08 | mover de classe, de módulo, renomear também a classe | barra | barra |
| 09 | trocar por outro sem relação | barra | barra |
| 10 | nome com valor esperado mudado; nome com argumento a mais | barra | barra |

CT-11: na CLI (`--modo regras`, repositório pequeno com o módulo real), renomear dá rc=0 no head e rc=1 na base; apagar dá rc=1 nos dois, com "testes `test_*` caíram de 44 para 43" e "foi apagado ou renomeado". Nos ataques com renome, o motivo impresso é "foi apagado ou renomeado".

CT-12: maior módulo real (`tests/test_forge.py`), head x base, máquina com carga de cerca de 27: de 1 a 700 renomeados, 2,3 a 3,0 s no head e 2,1 a 3,5 s na base; de 1 a 300 trocados sem par, 3,3 a 4,2 s no head e 2,7 a 5,0 s na base. CT-13: ver A1.

Fora do critério, sem achado: anular o nome depois do `def` (`nome = None`) ou pôr o teste numa classe homônima sombreada passa no head também com renome. A base já aceita as duas formas sem renomear, então não há caminho novo para tirar um teste de execução.

A catraca inteira sobre a cópia do repositório passou de 150 s na máquina local e não deu veredito; a CLI foi provada no repositório pequeno (CT-11).

## Testes, vermelho e mutação

- `python3 -B -m unittest -q tests.test_catraca_renomear_teste`: 9 testes, OK.
- `tests.test_catraca.TestesAfrouxados` e `tests.test_catraca.AssercaoNoAjudante`: OK.
- `bin/forge-mutante --cobertura --base 6405e843401b0e7b7f8ed76587f17d6d5440ac37`: as três linhas de guarda mudadas (tests/catraca.py:855, :883 e :885) cobertas.
- Mutação: check-run `mutação (specs do diff) (tests/mutantes/v052-catraca-renomear-teste.json)` com sucesso no head.

```
vermelho: base=6405e843401b head=0667929eafb7 módulos=test_catraca_renomear_teste (restrito por --modulos)
revertidos à base: changelog.d/v052-catraca-renomear-teste.md, tests/catraca.py
mantidos no HEAD: tests/mutantes/v052-catraca-renomear-teste.json, tests/test_catraca.py, tests/test_catraca_renomear_teste.py
contagem: não prova (passa na base)=6; prova (asserção)=2; prova (exceção)=1
```

Os 6 que passam na base guardam recusas que já existiam.

## CI

`gh pr checks 2038`: suíte, mutação e instalação verdes no head; faltam só o parecer e o rótulo.

- ci: fd9faa6e08a38bbca96f8a03f34ca5eb86a5da46 verde
