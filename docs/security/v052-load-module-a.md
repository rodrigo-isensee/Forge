---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-load-module-a
commit: ae2865a930c5b423f4611837ead3a1790c5e0e8a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: 19 módulos de teste carregam a ferramenta pelo apoio (PR 1965, E900.822)

Sem achado. O diff só troca a forma de carga nos testes; não toca ferramenta, hook, regra, CI nem lista protegida, e o código executado segue sendo o do caminho pedido.

- ci: ae2865a930c5b423f4611837ead3a1790c5e0e8a verde
- afrouxamento real: não; nenhuma asserção sai, cada teste executa a mesma ferramenta da árvore e a carga que falha segue levantando erro

## Gatilhos
Gatilhos: nenhum

## Achados

## Sondas

## Detalhe dos achados
- **O módulo é o do caminho pedido.** `tests/apoio_carregar.py:10` monta o carregador com o caminho recebido e `:14` sempre executa esse arquivo; não há retorno antecipado pelo que já está no registro. Com nome já registrado, o objeto é reaproveitado, mas recebe a origem nova (`:12`) e o código do caminho pedido roda nele, como no carregador antigo. Prova: `test_nome_ja_registrado_executa_de_novo_no_mesmo_objeto`.
- **Sem sobra de outro teste.** Atributo antigo só sobreviveria em nome repetido, e isso já era assim. Os 19 nomes usados no processo da suíte aparecem uma vez cada em `tests/`; o vigésimo, `fc`, roda em subprocesso próprio (`tests/test_teto_do_registro.py:92`).
- **Nome e caminho hostis.** Comparei o apoio com o carregador antigo em 192 combinações: 7 nomes (comum, vazio, com ponto, com `../`, com espaço, com caractere nulo, de módulo da biblioteca padrão), 9 conteúdos, 3 estados do registro e 3 caminhos inválidos. O nome não vira caminho. Em 122 o resultado foi igual. Nas outras 70 os dois falham e deixam o mesmo registro; muda só o tipo do erro (63 com o nome registrado como nulo, 7 com módulo que se retira do registro e falha). Nenhuma carga que antes falhava passou a ser aceita.
- **Registro depois de falha.** O módulo novo sai e o que já estava fica (`tests/apoio_carregar.py:16`), também em erro de sintaxe, saída e interrupção. Os dois lados têm teste e mutante.
- **Caminho de importação.** O subprocesso segue isolado e só ganha a pasta `tests/` da própria árvore (`tests/test_teto_do_registro.py:91`, com `cwd` na raiz). Nenhum módulo de `tests/` tem nome da biblioteca padrão nem de módulo de `bin/` ou `hooks/`, então nada é encoberto.
- **Superfície.** Nomes e caminhos são constantes dos testes, sem entrada externa. Sem segredo, dependência, rede nem custo novo.

## Riscos aceitos e ferramentas
Nenhum risco a aceitar. Usados: leitura do diff inteiro, a comparação local acima e `tests/test_apoio_carregar.py` (5 testes, verdes). A suíte e a mutação são as do CI, lidas pelo estado dos checks. Não rodei varredura de segredos local: a ferramenta não está no ambiente.
