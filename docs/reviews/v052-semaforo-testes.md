---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-semaforo-testes
commit: a5e9ba77bcf91ac51f2a6747b7a505423258b972
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, E900.878 (PR 1977)

## Parecer
Aprovado, sem achados. Os dois testes provam mais do que antes, e nenhuma asserção ficou mais fraca. O diff só toca os dois testes e o fragmento; `bin/` e `hooks/` não mudam.

## Os dois valores esperados trocados
- **`test_uma_so_definicao_da_espera_nos_bin`:** exige mais. Antes, uma busca por texto em três arquivos de `bin/`, só pelo `def` no início da linha. Agora, a leitura sintática de 78 arquivos Python de `bin/` e `hooks/`, com os três de antes entre eles, e o resultado tem de ser uma definição só, no módulo. Também acusa função assíncrona, método, apelido de import e atribuição. O teste tem piso de 60 arquivos lidos, e outro planta 11 formas em duas pastas e confere que cada uma é acusada.
- **`test_forge_mutante_pede_a_vez_antes_da_rodada`:** exige mais. Antes, bastava haver um evento. Agora, o evento tem de existir só na pasta do projeto, com o argumento `--rodada` e o cwd nela.

As asserções de "sem evento" agora olham as duas pastas. A do `forge-testes` segue conferindo argumento e cwd, na pasta da ferramenta, que é o contrato escrito no `pedir_a_vez` dele.

## Prova por defeito plantado
Em cópia descartável, com a pasta da vez trocada em `bin/forge-mutante` e em `bin/forge-testes`:
- o teste da rodada da base passa inteiro (14 OK), ou seja, não via o defeito;
- o do PR reprova em 3 dos 14: a vez do `forge-mutante`, a do `forge-testes` e a do semáforo que falha.

## A lacuna do mapa
Já existia e é aceitável. `bin/forge-testes --listar -- bin/forge-mutante` não traz `test_esperar_a_vez_unica`; o mapa não está no diff, e na base o teste também não se declarava para esse arquivo. O plano local traz `test_semaforo_rodada` e `test_mutante_vez_na_pasta`, que provam o comportamento da vez, e o CI roda a suíte inteira. O PR ainda melhora o mapa: quem muda `hooks/pesado.py` agora roda o teste da vez única.

## Limites aceitos
A varredura não vê apelido por `setattr`, por desempacotamento de tupla nem em programa dentro de texto. O PR diz isso, e a busca antiga também não via apelido nenhum.

## Provas
- No head revisado, `tests/test_esperar_a_vez_unica.py` e `tests/test_semaforo_rodada.py`: 20 testes, OK. A suíte e a mutação são as do CI.

afrouxamento real: não. Nenhum controle muda, porque o diff é só de testes; os dois valores esperados trocados exigem o que exigiam e mais, e nenhum caso saiu.

- ci: a5e9ba77bcf91ac51f2a6747b7a505423258b972 verde
