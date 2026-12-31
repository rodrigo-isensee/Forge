---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-testes-mais-lentos
commit: d2751abbadab9b4e82856b81b0e71f0014df7252
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-31
---
# Review de segurança: v052, testes mais lentos sem recompilar (PR 2046, E900.1453)

Aprovado, sem achado. O diff só toca testes, uma spec de mutação, um documento e o fragmento do changelog; nenhum arquivo de `bin/`, `hooks/`, `scripts/` ou workflow muda.

- ci: d2751abbadab9b4e82856b81b0e71f0014df7252 verde
- afrouxamento real: não. Nenhum controle muda: os testes chamam o mesmo script, com os mesmos argumentos, e nenhuma asserção saiu.

## Gatilhos
Gatilhos: controles do Forge (só os testes deles)

## Detalhe dos achados
**Onde fica o compilado.** Fica em `bin/__pycache__/` da cópia onde o teste roda, e não numa pasta temporária do teste. O brief pedia "só em pasta temporária do teste": ao pé da letra isso não se cumpre; a outra metade (não gravar nem ler compilado de fora da cópia) se cumpre, porque o caminho sai do próprio `tests/apoio_forge_check_rapido.py:15`. Não é achado, pelos motivos abaixo.

- **Não é novo:** o lançador já existia na base, usado por cinco módulos de teste, e `hooks/_comum.py:2502` já carrega o mesmo script pelo mesmo mecanismo, que usa o mesmo cache. O diff só aumenta quantos testes passam por ele.
- **Não vai para o repositório:** `.gitignore:1` ignora a pasta, e o `forge-copia` já trata esse compilado como gerado, que não segura a cópia.
- **Não alcança o uso normal:** o `forge-check` chamado direto não lê compilado do programa principal. Quem o carrega como módulo já lia e gravava esse arquivo antes do diff.
- **Compilado velho:** o cache só vale com o mesmo tamanho e o mesmo segundo do fonte. O caso realista é a troca de mutante, e `bin/forge-mutante:639` já dá uma data única a cada escrita, também para o filho isolado.
- **Compilado plantado:** quem grava em `bin/__pycache__/` da cópia já grava no próprio script ao lado; não há ganho para o atacante.

**Modo isolado.** Com `isolado=True` o filho mantém o `-I`, e o lançador não põe a pasta do script no caminho de busca (`tests/apoio_forge_check_rapido.py:21`), igual à chamada direta. Prova em `tests/test_suite_partes.py`, `test_o_isolado_e_o_mesmo_programa_que_o_python_menos_i`; os mutantes L1 a L3 têm o job de mutação verde no CI. Uma cópia do script feita por um teste segue rodando direto.

**Descrição.** O corpo do PR e `docs/engineering/testes-mais-lentos.md` dizem "bytecode em cache", o que é certo, mas não dizem a pasta; quem a diz é o cabeçalho de `tests/apoio_forge_check_rapido.py`. Nenhum dos dois afirma que a pasta é temporária. É omissão sem efeito de segurança, e não peço mudança.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodada à mão a classe de teste nova: 2 testes verdes. Os módulos tocados inteiros foram rodados por outra instância deste papel, na mesma cópia (relatou 459 testes verdes; não repetidos aqui), e pelo CI do head. Ficou de fora uma sonda opcional que trocava a pasta pessoal do usuário: um hook a recusou, ela não é exigida e não foi refeita.
