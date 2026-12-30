---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-hook-git-limpo
commit: 460731eaa677d09f62fd7575ae3b0ee198856bfa
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-30
---
# QA: v052, o hook de parecer lê o remoto pelo git comum (PR 1986, E900.1005, revalidação)

Aprovado. Saiu uma linha de preparo repetida no teste do hook; nenhum caso saiu, o código do hook não mudou e os testes seguem lendo a configuração do usuário de teste.

afrouxamento real: não. `hooks/` é igual ao do head aprovado antes; a linha removida criava um link que o preparo da classe base, vindo da develop, já cria no mesmo caminho e com o mesmo destino.

- ci: 460731eaa677d09f62fd7575ae3b0ee198856bfa verde

## Delta testado
`forge-check parecer delta docs/qa/v052-hook-git-limpo.md`, intervalo fa9f8e86566c..460731eaa677, sem o que veio da develop (d46c45daec07): só `tests/test_hook_promocao_sai_do_rascunho.py`, uma linha a menos. A junção com a develop não tem resolução manual (`git show --remerge-diff` vazio).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Nenhum caso de teste saiu | CT-19 | contagem por arquivo, classe e nome | passou |
| Os testes do hook leem a configuração do usuário de teste, não a de quem roda | CT-20, CT-21 | pasta do usuário de quem roda com comando que deixaria marca | passou |
| Convive com o que veio da develop, sem mudar o código do hook | CT-20 | promoção aprovada e recusada, pelo hook inteiro | passou |

## Cenários e resultado real
Sem rede e sem promoção de verdade: repositório, remoto, `gh` e `ssh` descartáveis.

| CT | Cenário | Resultado |
|---|---|---|
| CT-19 | casos de `tests/test_*.py` lidos por AST, sem importar, contra o head aprovado antes e contra a develop | do head aprovado: 13736 para 13782, 0 saíram, 46 entraram; da develop: 13768 para 13782, 0 saíram, 14 entraram. O módulo do delta: 31 e 31 |
| CT-20 | o módulo do delta com a pasta do usuário de quem roda trocada por uma cuja configuração git deixa uma marca e falha | `Ran 31 tests in 57.874s`, `OK`; a marca não foi criada |
| CT-21 | o preparo dos testes, lido com o ambiente sem `GIT_CONFIG_GLOBAL`, como o hook lê | o link resolve para a configuração da pasta temporária; `core.sshCommand` tem um só valor, de escopo global, o `ssh` falso do teste |

Vermelho antes do verde e mutação: o delta não traz teste novo nem guarda mudada; a suíte e a mutação são as do CI do head, verdes. Fora delas, só esperam `bateria` (o parecer) e `catraca` (o rótulo).
