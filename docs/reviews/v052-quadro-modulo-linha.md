---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-quadro-modulo-linha
commit: 7aad1a8ac3e755127585e0f3cd1795eda0b712d9
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-02
---
# Review: v052, a linha_movida do quadro passa ao módulo próprio (PR 2111, E900.1891)

Lido: o diff inteiro de `4718069b0a4568a75293eea36ccfe6a0b447c9bf` a `7aad1a8ac3e755127585e0f3cd1795eda0b712d9` (11 arquivos).

## O que foi conferido
- **Corpo das funções:** sem o parâmetro `fc` e o prefixo `fc.`, o texto de `linha_movida` (28 linhas) e de `secao_de_destino` (4 linhas) é idêntico ao da base. A chamada interna `secao_de_destino(fc, ...)` é o mesmo parâmetro. O `cmd_movimento` não mudou.
- **Quem chama a `linha_movida`:** o `mover_no_quadro` do `bin/forge-check` e o `ao_anotar` do `bin/forge_erros.py`, os dois pela mesma assinatura de antes. A `secao_de_destino` só era chamada pela `linha_movida`; tirá-la do `bin/forge-check` não deixa chamada solta.
- **Sem o módulo ao lado:** no head, o `ao_anotar` sai com 2 ao abrir o cartão; na base, abria. Reproduzido na `CartaoNoTopo`: 12 testes passam na base sem o módulo e 8 dão erro no head sem ele. Pela leitura, a saída vem antes da troca do quadro e do histórico, então nada é gravado.
- **Isso muda o dia a dia?** Não. Nenhum código de `bin/`, `hooks/` ou `scripts/` chama o `ao_anotar` hoje, só os testes. O módulo é versionado na mesma pasta do `bin/forge-check`, e o `movimento` já exigia esse arquivo na base.
- **Comportamento:** base e head iguais em 2.688 chamadas diretas da `linha_movida` (165 saídas distintas) e em 16 chamadas do `movimento` (códigos 0 e 1), com código, stdout, stderr e arquivos comparados, e data e hora normalizadas. Tudo em quadros de mentira.
- **Mutantes antigos:** 18 mudaram de arquivo, em 5 specs. Cada um tem o mesmo id, guarda e testes, acha o trecho uma vez só no módulo e, aplicado, dá a mesma função mutada que dava na base. Nenhum sumiu, e nenhum outro mutante ficou apontando para o texto que saiu.
- **Mutantes novos e isentas:** os 5 novos acham o trecho uma vez só. As 4 isentas são condições da base que seguem no módulo, com mutante.
- **Testes:** dois casos novos e nenhuma asserção a menos. A troca do nome de carga no teste é necessária: o nome antigo era o do módulo, e o `modulo_do_bin` acharia o script no lugar dele.
- **Tamanho:** 75 linhas de código, dentro do teto de 150, e um comportamento só.

## Parecer
**Aprovado.** Sem achados: é só a mudança de arquivo, sem conserto junto.

- **Testes tocados:** as 3 classes do `movimento`, a `CartaoNoTopo` e o `test_indice_forge`: 66 testes, OK.
- **Mutantes:** `forge-mutante --conferir` e `--cobertura` contra a base saem com 0. A mutação não foi rodada aqui; as 6 specs do diff estão verdes no CI.

afrouxamento real: não. Nenhuma recusa, regra, proteção ou asserção sai, e o módulo é protegido pela catraca como o `bin/forge-check`. Ela pede o rótulo só porque os dois arquivos são de controle.

- ci: 7aad1a8ac3e755127585e0f3cd1795eda0b712d9 verde
