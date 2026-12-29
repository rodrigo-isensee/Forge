---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-load-module-b
commit: 355eca73abae308e690a8918c378fdf122de4cd2
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: mais 18 módulos de teste carregam a ferramenta pelo apoio (PR 1968, E900.843)

Sem achado. O diff só troca a forma de carga em 18 módulos de teste, mais o fragmento do changelog; não toca ferramenta, hook, regra, CI, lista protegida nem o próprio apoio.

- ci: 355eca73abae308e690a8918c378fdf122de4cd2 verde
- afrouxamento real: não; as 27 cargas seguem com o mesmo nome e o mesmo arquivo, nenhuma asserção sai, e os programas filhos seguem isolados, só com a pasta de testes da própria árvore a mais no caminho

## Gatilhos
Gatilhos: nenhum

## Achados

## Sondas

## Detalhe dos achados
- **Os testes seguem carregando a ferramenta real.** Comparei, pela árvore sintática, a base e o head dos 18 módulos: os 27 pares de nome e arquivo são iguais, inclusive nos programas filhos, e o número de chamadas de asserção de cada módulo não muda. O apoio sempre executa o arquivo pedido e levanta o erro da carga que falha (`tests/apoio_carregar.py:10`, `:14` e `:18`); a análise dele está em `docs/security/v052-load-module-a.md`.
- **Entrada de `tests/` nos programas com `-I`.** São três: `tests/test_forge_pareceres.py:89`, `tests/test_selo_paralelo.py:66` e `:282`. A pasta sai do caminho absoluto da ferramenta que o teste já passa e o filho já executa, sem ler o ambiente nem a pasta atual. Ela está na mesma árvore, com o mesmo dono e o mesmo modo de `bin/`: quem grava nela já poderia trocar a ferramenta ou o teste, então não há ganho para um terceiro.
- **O que o `-I` protege continua.** Rodei o cabeçalho de carga dos três programas numa pasta com iscas chamadas como o apoio e como dois módulos da biblioteca padrão, e com essa pasta também na variável de ambiente do caminho de importação. Nos três, nenhuma isca executou, a pasta não entrou no caminho, e o apoio e a ferramenta vieram da árvore.
- **Nada encoberto.** Nenhum módulo ou pasta de `tests/` tem nome da biblioteca padrão nem de módulo de `bin/` ou `hooks/`. Isso também vale para a entrada nova em `tests/test_forge_estado_briefs.py:12`, que fica atrás de `bin/` e `hooks/`.
- **Superfície.** Nomes e caminhos são constantes dos testes, sem entrada externa. Sem segredo, dependência, rede nem custo novo.

## Riscos aceitos e ferramentas
Nenhum risco a aceitar. Usados: leitura do diff inteiro, as duas comparações locais acima e `tests/test_apoio_carregar.py` (5 testes, verdes). Os 18 módulos, a suíte e a mutação são os do CI, lidos pelo estado dos checks. Não rodei varredura de segredos local: a ferramenta não está no ambiente.
