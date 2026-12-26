---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-sem-merge-clone-marcado
commit: 4a8124e89c9f1f9eb01f67826fa448f8f2aa4fd9
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-26
---
# Review: v052, limpeza sem merge aponta a marca do clone (E900.489, PR 1819)

## O que foi conferido
- **O que é apagado não muda.** Quem decide e apaga segue sendo só o `forge-copia limpar`, com a mesma chamada. O código novo roda depois da recusa e só escolhe o texto da pendência. Na sonda com um clone marcado e um limpo, saiu só o limpo, e o código foi 3.
- **Clone com e sem marca.** Com `skip-worktree` ou `assume-unchanged`, a pendência é o `ls-files -v` com a pasta; sem marca, o `status` de antes. O índice lido é o de cada cópia, porque `g` é refeito na volta. A worktree ligada com marca também recebe o `ls-files` (sonda).
- **Índice que não se lê.** Com o índice corrompido, a cópia fica, o código é 3, a pendência é o `ls-files -v` e o aviso diz que o índice não se lê (sonda). O teste novo não tem esse caso; a falha do `ls-files` tem teste na função compartilhada, em `tests/test_fechar_limpar_clone.py`. Índice ausente conta como sem marca: sai o `status`, que mostra a diferença.
- **Reuso.** `indice_sem_marca` e `conferencia` já existiam; nenhuma função nova. A atribuição de `marcado` dentro da função não vaza, porque este caminho termina em `exit`.
- **Spec antiga de mutante.** Mudou só a âncora do texto; a guarda e o teste são os mesmos, e a mutação dela está verde no CI.
- **Tamanho e merge da base.** +7/-2 linhas de código, um comportamento. O merge da develop não alterou os arquivos do item.

Afrouxamento real: não.

## Provas
- `python3 -m unittest tests.test_fechar_sem_merge_marcado tests.test_fechar_limpar_clone.ComandoSugeridoSemMergeProtegido`: 6 testes, OK.
- Cinco sondas no ambiente do teste (índice corrompido, índice ausente, marca com arquivo novo, worktree marcada, marcado ao lado de limpo): todas com o resultado descrito acima ou no achado.
- Mutação: não repetida aqui; as duas specs do diff estão verdes no CI do PR.

## Achados
- A1 (recomendado) bin/forge-fechar:1367 · clone com marca e também arquivo novo: a pendência traz só o `ls-files -v`, que não lista o arquivo novo; antes saía o `status`, que o lista. O motivo ainda sai no stderr do forge-copia. Sugestão: com marca, imprimir as duas conferências.

## Parecer
Aprovado, com um recomendado que não segura o merge. No caso do achado a cópia continua no disco e a recusa do `forge-copia` cita a mudança; o caminho com merge (`limpar_clones`) já se comporta assim, então o ajuste, se vier, vale para os dois.

- ci: 4a8124e89c9f1f9eb01f67826fa448f8f2aa4fd9 verde
