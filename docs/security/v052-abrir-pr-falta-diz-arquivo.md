---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-abrir-pr-falta-diz-arquivo
commit: 5768fca3eabb837792967d3c959d1103ba634c96
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052, E900.369 (PR 1789)

Aprovado, sem achados. A mudança só completa o texto de uma falta que já existia: a falta continua saindo nos mesmos casos, e o PR continua sem ser criado.

Gatilhos: nenhum da lista (a mudança fica em `bin/forge-abrir-pr`; `tests/catraca.py` não muda). Parecer pedido pelo brief.

- ci: 5768fca3eabb837792967d3c959d1103ba634c96 verde

## Achados

## Sondas

## Respostas às perguntas
1. **O nome do arquivo sai escapado no terminal?** Sim. Todo nome passa por `mostrar` antes de entrar na lista (`bin/forge-abrir-pr:115`), a mesma função das faltas do brief e do corpo do PR. Caractere de controle, de formato, separador Unicode, byte fora do UTF-8 e crase saem como `\uXXXX`. O nome com quebra de linha não cria linha nova na saída.
2. **Algum conteúdo fora do UTF-8 passa a ser aceito?** Não. A procura só roda depois que a catraca já falhou na leitura, e o retorno tem sempre uma falta, com ou sem nome achado (`bin/forge-abrir-pr:125-127`).
3. **Alguma conferência deixa de rodar por causa dele?** Não. Os dois modos da catraca, a conferência de mutantes, a do remoto e a do conflito seguem na mesma ordem e somam na mesma lista. Se o git recusa a leitura, a falta sai sem nome; se o tempo do git se esgota, o comando termina com erro antes do `gh`.

## Há afrouxamento real de controle?
**afrouxamento real: não.** Comparado com a develop, nenhuma falta deixou de sair, nenhum código de saída mudou e nenhuma asserção de teste foi retirada.

## Provas
- Comparação da versão da develop com a do PR em 22 repositórios de brinquedo, com `gh` falso: nomes com controle, inversão de direção, separador, crase, traço inicial e byte fora do UTF-8; conteúdo latin-1, UTF-16 e binário; 200 arquivos; mutante quebrado junto. Nos 22, o mesmo código de saída, o mesmo número de chamadas ao `gh` e as mesmas faltas, fora o nome acrescentado. Nenhum caractere das classes que `mostrar` escapa saiu cru.
- Procura que falha (git que recusa e tempo esgotado), simulada: nunca devolve lista de faltas vazia.
- `tests.test_forge_abrir_pr`: 77 testes, `OK`, na cópia de revisão, com os 5 da classe `FaltaForaDoUtf8`.
- Suíte e mutação da spec deste PR (5 mutantes): verdes no CI do commit revisado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, as sondas acima e os testes do diff. Suíte e mutação só no CI.
