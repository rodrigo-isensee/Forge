---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-testes-mais-lentos
commit: d2751abbadab9b4e82856b81b0e71f0014df7252
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-31
---
# Review: v052, forge-check em cache nos módulos mais lentos (PR 2046, E900.1451)

- ci: d2751abbadab9b4e82856b81b0e71f0014df7252 verde

Lido: o diff inteiro contra a `develop` (`697fbeb84ac138cbd9b40a3b7877df6bd045f14e`), 8 arquivos, e `scripts/suite-partes.py`, `scripts/suite-paralela.py` e `scripts/pesos-do-ci.py` para a pergunta do tempo.

## Achados
- A1 (recomendado) docs/engineering/testes-mais-lentos.md:5 · a tabela ordena por tempo da unidade, mas a rodada termina com o processo mais lento da parte mais lenta: dizer que o próximo corte é regerar tests/pesos-d4.json, e só depois acelerar test_fechar_automatico, a unidade que passa a ser o piso

## Parecer
**Aprovado.** O lançador roda o mesmo programa, nenhum teste perdeu verificação e as quatro unidades que o PR mede ficaram mais rápidas no servidor. A rodada ainda não termina antes, e a causa está fora deste diff: os pesos da divisão estão velhos.

afrouxamento real: não. Nenhum teste, asserção ou guarda sai; muda só como o processo do `forge-check` é iniciado, e o script direto segue exercido por outros testes.

### O lançador tem o efeito da chamada direta?
Sim.

| Ponto | Conferência |
|---|---|
| saída e código | o arquivo roda como `__main__`, em processo novo; `sys.exit` e o stdout são os do script |
| ambiente e prazo | `env`, `timeout` e captura de cada auxiliar não mudaram |
| `-I` | continua na linha de comando; o teste novo compara `sys.flags.isolated`, `sys.path`, `sys.argv` e `__name__` com os da chamada direta |
| `sys.path[0]` | só é trocado sem o modo seguro; sob `-I` a chamada direta também não ganha a pasta do script |
| cópia do script num teste | roda direto, sem lançador e sem `__pycache__` |
| bytecode velho | o Python confere tamanho e data do fonte; no `forge-mutante`, que troca o arquivo depressa, cada escrita já leva uma data só dela |

### O que cada teste trocado provava e prova agora
| Auxiliar | Antes | Agora |
|---|---|---|
| `test_volta_por_delta`, `Repositorio.check` | saída e código do `forge-check` com HOME próprio | o mesmo, pelo lançador |
| `test_selo_e_entrega`, `Repositorio.rodar` | o mesmo, com `-I` | o mesmo, com `-I` |
| `test_etapa_do_brief`, `Base.rodar`, `RecusaDoIdDoPedido.pr` e `test_qa_gera_com_aviso_do_review` | saída e código do brief e do `pr` | o mesmo, pelo lançador |
| `test_etapa_do_brief`, `GerarComCumpridas.rodar` | ambiente limpo e `-I` | o mesmo, com `-I` |

Nenhuma asserção desses módulos mudou, e nenhum teste foi pulado ou retirado.

### Tempo no servidor
Segundos nas anotações `forge-tempos`: rodada de base 52959679379 e a primeira tentativa da rodada deste head, 52984781999.

| Unidade (o que sobra do módulo, sem as classes medidas à parte) | Base | Head |
|---|---|---|
| `test_volta_por_delta` | 188,5 | 146,7 |
| `test_etapa_do_brief` | 85,2 | 48,7 |
| `test_conferencia_dois_pedidos` | 88,7 | 80,0 |
| `test_selo_e_entrega` | 27,5 | 21,6 |

São duas rodadas em máquinas diferentes: parte da queda pode ser variação do servidor. Das classes de `test_selo_e_entrega` medidas à parte, a maioria caiu, mas três subiram: `CicloDo878` (37,8 para 42,7), `ParecerDoPortao` (41,6 para 51,8) e `MergeDaBaseDepoisDoBrief` (25,8 para 27,2).

### Qual corte encurta a parte mais lenta
**A divisão das partes, regerando `tests/pesos-d4.json`.** Não é acelerar um teste.

- `suite-partes.py` divide as unidades em 10 partes pelos pesos, e cada parte se divide de novo, pelos mesmos pesos, em até 4 processos. O job dura o que dura o processo mais carregado.
- Os pesos são de 2026-12-19. Das 670 unidades medidas, 152 não têm peso, e várias estão muito abaixo do real: `test_fechar_limpar_clone` pesa 8,5 e leva 156 s; `test_testes_tocados` pesa 110,6 e leva 272 s.
- Na parte 1, a mais lenta (682 s de job), a divisão refeita com 4 processos põe esses dois no mesmo processo, que soma 650 s com o resto dele; o mais leve fica com 338 s. Nenhuma unidade deste PR está entre as pesadas dela.

| Divisão, com os tempos deste head | Processo mais lento |
|---|---|
| parte 1 com os pesos atuais | 650 s |
| parte 1 com as mesmas unidades e pesos medidos | 470 s |
| as 10 partes refeitas com pesos medidos | 345 s |
| 12 partes com pesos medidos | 345 s |

- Mais partes não ajudam: o piso de 345 s é `test_fechar_automatico`, uma unidade só. Depois dos pesos, o corte seguinte é dividir ou acelerar essa unidade.
- Risco baixo: o peso só equilibra, não decide o que roda, e a guarda de completude confere cada teste. `scripts/pesos-do-ci.py` já faz o arquivo.
- Limite: é simulação com os tempos de uma rodada, sem o preparo do job; o ganho real será menor que o da tabela.

### Testes e CI
- No head, nesta máquina: a classe nova de `test_suite_partes` e as classes `GerarComCumpridas` e `RecusaDoIdDoPedido`, 17 testes, OK.
- CI do head verde: as 10 partes da suíte, a instalação, a catraca e a mutação da spec do diff. Ficam pendentes só os que esperam pareceres.
- Da tabela dos 20, li uma das duas rodadas de base (52959679379) e só em parte das linhas; a mediana com a outra rodada não foi refeita.
