---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-load-module-b
commit: 355eca73abae308e690a8918c378fdf122de4cd2
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, mais 18 módulos de teste sem o load_module() (PR 1968, E900.841)

## Sondas

## Parecer
Aprovado, sem achado. O PR troca 27 cargas em 18 módulos de teste pelo `carregar` de `tests/apoio_carregar.py`, que já está na develop e não muda aqui. Não toca código de produção.

**Só a forma de carregar muda.** Comparei a árvore de sintaxe dos 18 módulos entre a base e o head:
- os 27 pares de nome e caminho são os mesmos, contando os três que ficam dentro de programas em texto; a única diferença é o `str(...)` em volta do caminho, que o `carregar` já aplica;
- os 1245 testes, as 2699 chamadas de asserção, falha ou pulo e as condições dos `if` são idênticos e estão na mesma ordem.

**`tests/` no `sys.path`.** Vale para `LEITURA_FILHO`, `INJETOR`, `ESCRITOR` e `tests/test_forge_estado_briefs.py`:
- nenhum dos 572 nomes importáveis de `tests/` coincide com um módulo da biblioteca padrão (lista do Python 3.14.4, o local), com um arquivo `.py` de `bin/` ou `hooks/`, nem com um nome que o código de `bin/` e `hooks/` importa;
- com `-I` e `tests/` no início do caminho, carreguei `bin/forge-check`: de `tests/` só entrou o próprio `apoio_carregar`;
- os três programas recebem o caminho da ferramenta do repositório, então `parents[1] / "tests"` resolve para a pasta certa. Continuam com `-I`, sem a pasta atual nem as variáveis do ambiente no caminho;
- em `LEITURA_FILHO`, a carga termina antes da troca do `subprocess.run`, então a lista de chamadas conferida não ganha nem perde item.

Por isso o que cada teste prova não muda.

**Paridade do `carregar`.** Foi conferida no parecer do PR 1965. A diferença anotada lá pede recarregar o mesmo nome a partir de outro arquivo, e nenhum dos nomes destes 18 módulos aparece em outro lugar de `tests/`.

**Tamanho.** 104 linhas mudadas, um comportamento só: dentro do teto.

- afrouxamento real: não

O motivo: nenhum teste, asserção, guarda, spec de mutantes ou configuração saiu ou ficou mais fraco, e o isolamento dos três programas só ganha uma pasta do próprio repositório.

- ci: 355eca73abae308e690a8918c378fdf122de4cd2 verde

Rodado aqui, só o teste do apoio: `python3 -m unittest tests.test_apoio_carregar`, 5 testes, OK. A suíte e a mutação são as do CI; não li o log delas.
