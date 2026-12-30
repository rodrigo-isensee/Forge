---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-ensaio-igual
commit: 6cc00526af997ba28486ebdb55431da21e70c4b7
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, o ensaio do fechamento para onde a rodada real para (E900.985, PR 1991)

## Escopo lido
O diff de `2f3d3289c` a `6cc00526a`: `bin/forge-fechar`, o teste novo, a spec nova de mutantes, as duas specs antigas ajustadas e o fragmento do changelog.

## Os cinco consertos
- **I2312-0573 (faixas só ASCII):** a ordem do C passa a valer no script e nos programas chamados; um `LC_ALL` herdado vira `LANG`, então a língua e o conjunto de caracteres continuam. Sonda em `en_US.utf8`, por `LC_ALL` e por `LANG`: a letra acentuada casava a faixa antes do trecho e não casa depois.
- **FECHAR-REF-COM-REFS:** `--ref` e item de `--lote` com `refs/` param na leitura dos argumentos, antes de qualquer chamada, com a forma certa na mensagem. No lote, a recusa também alcança o nome completo de uma branch protegida, que a comparação pelo nome curto não via.
- **FECHAR-DRYRUN-SEM-INDEX-LOCK:** a conferência da rodada real virou função e o ensaio chama a mesma. O texto, a ordem interna (lock, depois cópia principal) e o "só avisa, nunca apaga" são os de antes.
- **PROMOVER-DRYRUN-SEM-P1:** a leitura da versão e a tabela de promoções viraram função, chamada pelas duas rodadas, com a mesma frase de erro.
- **FECHAR-DRYRUN-FETCH-SEM-REFSPEC:** sem o refspec padrão, a busca pedida leva o destino; com ele, a mensagem é a de antes. O teste executa a busca pedida e confere que a parada some.

Cada um faz só o que a lista pede.

## Ordem das paradas no ensaio
- Fechamento: lock, cópia principal, pedido, branch, 1c, 2b. As duas primeiras seguem a ordem da rodada real.
- Promoção: o ensaio confere o P2 antes da versão do P1; a rodada real faz o inverso. Com as duas falhas juntas, muda só qual aparece primeiro: as duas saem com 1 e, corrigida uma, a outra aparece na repetição. Nenhuma parada fica escondida atrás de uma saída 0. O aviso de caminho protegido sai antes da parada da versão, o que ajuda quando a tabela não carrega.

## As duas specs antigas
- `tests/mutantes/v048-fechar-rele-pr-resto.json`: muda só o texto procurado, que acompanha a mensagem; a troca e o teste são os mesmos.
- `tests/mutantes/v049-fechar-dryrun-copia-da-branch.json`: a mutação tira a chamada da função nova, que contém a conferência da cópia principal; o teste que a mata é o mesmo e segue provando essa parada no ensaio. A guarda da rodada real tem mutante próprio, sem mudança.
- Nenhum mutante saiu. As três specs do diff estão verdes no CI.

## O que o autor declara que ainda diverge
Nenhum dos pontos segura a entrega. São anteriores ao diff, estão fora dos cinco consertos e, em todos, a rodada real para sem mesclar:
- marca fora da `develop`: o P1 real recusa; o ensaio não confere;
- busca curta pedida no 2b real em clone sem refspec: a parada se repete, com orientação incompleta;
- falta da `origin/develop` no ensaio: o 2b real para.

O ensaio com saída 0 continua não sendo garantia de que a rodada real passa nesses três casos.

## Afrouxamento
afrouxamento real: não. As conferências da rodada real foram movidas para funções sem mudar condição nem saída; o ensaio ganha paradas, os argumentos ganham recusas e as faixas aceitam menos caracteres. Nenhuma entrada antes recusada passa a ser aceita.

## Provas
- `python3 -m unittest -q tests.test_fechar_ensaio_igual`: 13 testes, OK.
- A suíte e a mutação são as do CI; não foram refeitas aqui.

## Parecer
Aprovado, sem achados.

- ci: 6cc00526af997ba28486ebdb55431da21e70c4b7 verde

O único check pendente é o que espera o parecer.
