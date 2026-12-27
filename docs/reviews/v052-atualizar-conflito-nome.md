---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-atualizar-conflito-nome
commit: 4e1a5d12a803651bf780a135d9cf052211841dfb
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-26
---
# Review: v052, conflito com nome fora do comum no `forge atualizar` (E900.498, PR 1818)

1.ª rodada, diff `001483881105502a589496723c1070a5a1880660...4e1a5d12a803651bf780a135d9cf052211841dfb`.

## Achados
- A1 (recomendado) bin/forge-atualizar:288 · `trazidos` monta à mão o mesmo comando que o `git_em_bytes` novo (linha 42) agora encapsula: duas cópias das mesmas opções do git. Trocar por `git_em_bytes(projeto, "diff", "--name-only", "-z", antes, "HEAD")`.

## Parecer
**Aprovado.** O comando não quebra mais com nome fora do comum, e a mesclagem é resolvida ou desfeita em todos os casos exercitados. O A1 é só duplicação e não segura o PR.

afrouxamento real: não. Nenhuma regra, asserção ou guarda saiu.

- ci: 4e1a5d12a803651bf780a135d9cf052211841dfb verde

Run 51956692141: as 10 partes da suíte, a instalação e a mutação das duas specs do diff verdes.

### Leitura em bytes com `-z`
Correta. O `git merge` e a lista de conflitos deixam de ser lidos como texto; a lista é separada por NUL, a entrada vazia do fim é descartada e o byte inválido vira escape antes de chegar ao `mostrar`. A comparação com `.forge/versao` continua exata.

### Desfazer quando a lista falha
Correto. O erro sobe para o `integrar_develop`, que chama `desfazer_mesclagem`; ela confere que não sobrou mesclagem aberta e que o HEAD voltou. O teste faz o git de verdade recusar a leitura e confere HEAD, árvore limpa e que nada foi perguntado.

### Trechos trocados na spec antiga
Corretos. Em `tests/mutantes/v052-atualizar-nome-com-controle.json`, os dois mutantes de `trazidos` (byte inválido e entrada vazia) passaram a incluir `arquivos = [`, porque o trecho antigo também casaria com a linha nova. A mudança injetada e o teste são os mesmos. Cada trecho das duas specs aparece uma única vez no arquivo, e no CI os 14 mutantes morreram, os dois de `trazidos` na linha 290, a deles.

### O que foi conferido
- Os módulos `tests.test_atualizar_conflito_nome` e `tests.test_atualizar_nome_na_recusa` no head: 9 testes verdes aqui.
- Seis sondas em repositório descartável, sem defeito:

| Caso | Resultado |
|---|---|
| Conflito em `.forge/versao` mais arquivo novo com byte inválido, com `core.quotePath` falso | Resolvido; nome escapado na lista |
| O mesmo, com `core.quotePath` verdadeiro | Resolvido; nome escapado na lista |
| Conflito em `.forge/versao` e num nome com byte inválido | Desfeito; os dois nomes na mensagem |
| Conflito em nome com quebra de linha | Desfeito; quebra escapada |
| Mesclagem sem conflito que traz nome com byte inválido | Concluída; nome escapado |
| Gancho de commit que recusa e escreve byte inválido | Desfeito pelo tratamento de erro inesperado |

- Tamanho: 12 linhas novas e 4 removidas de código, um comportamento. O corpo do PR e o fragmento batem com o diff.
