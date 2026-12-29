---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-une-arvore
commit: fc21b0c3280bad58b51bffe3e89e862213870e7e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v049, a cópia nova divide os blocos iguais com o repositório principal (E1.4189, review E1.4248)

## Parecer
Aprovado no PR 1895, sem achados. Nas provas abaixo, a união não mudou nenhum arquivo da cópia nem do repositório principal, e a cópia ficou abaixo de 50 MB.

- ci: fc21b0c3280bad58b51bffe3e89e862213870e7e verde

afrouxamento real: não. O diff só acrescenta um passo depois da linha `criei`. Nenhuma recusa, conferência ou código de saída do `forge-copia` mudou, e nenhum teste perdeu asserção: em `tests/test_testes_tocados.py` só entrou o módulo novo na lista.

## Defesas do desenho
| Defesa | Onde está em `bin/forge-copia` | Situação |
|---|---|---|
| U1 link, FIFO, outra montagem | `unir_pastas`: `lstat` dos dois lados antes de abrir, um fd por nível, abertura que não segue link, mesmo `st_dev` | atendida |
| U2 só a chamada que compara | `unir_arquivo`: um único `ioctl`, `FIDEDUPERANGE`, com a cópia como destino; o que difere fica como está, sem plano B | atendida |
| U3 `git status` não é prova | sha256 dos dois lados em toda passada do teste; fica fora do código, como o desenho manda | atendida |
| U4 só leitura | `abrir_regular` e `SEM_LINK`, os dois `O_RDONLY` | atendida |
| U5 a fonte sai do código | `principal_da_uniao`; `.git`, `.env*` e `.lixo` pulados em todo nível | atendida |
| U6 tetos | 60 s, 200 mil entradas, chamadas de até 16 MiB; relógio conferido por item e por trecho | atendida |
| U7 falha não derruba | erro por exceção e por status negativo com o mesmo tratamento; um aviso só; fds fechados | atendida |
| U8 a união não dá confiança | é da união das dependências, a E1.4190 | **fora deste corte**, como o desenho prevê |

A U8 não fica exposta aqui: a união roda antes do `instalar`, não grava `.forge-deps` e não pula instalação nem conferência.

Também ficam para outros cortes, pelo desenho: a cópia `base` como primeira fonte (E1.4194) e a cópia irmã (E1.4190).

## Junção com o PR 1893
O PR 1893 está na develop (`4078f0037`) e não está nesta branch, que parte de `28756934c`. Conferi a junção contra a develop em `3239cbb1e`:
- `git merge-tree` junta sem conflito.
- O 1893 cria `casa_das_deps` e muda `do_modelo`, `para_espera` e `selar`. Este PR não chama nem altera nenhuma delas; as duas mudanças só têm em comum `raiz` e `raiz_do_projeto`, que ninguém alterou.
- `tests.test_forge_copia_unir` na árvore juntada: 34 testes, OK.

## Sem o repositório principal como fonte
Fora de git, ou de dentro da pasta das cópias no Forge, a lista de fontes sai vazia. A cópia nasce igual, com saída 0 e o aviso `união parcial (sem o repositório principal como fonte)`. O teste `test_sem_principal_a_copia_nasce_igual_e_so_avisa` cobre os dois casos. Num projeto, a chamada feita de dentro de uma cópia ainda acha a raiz dele.

## O que rodei
- `tests.test_forge_copia_unir` no head: 34 testes, OK.
- Uma passada real em xfs, na minha cópia, com o repositório principal como fonte: 6399 arquivos unidos, 16,5 MB iguais, 2,2 s. Na cópia, 11510 arquivos comparados antes e depois por sha256, mtime, inode e modo: 0 diferentes. No principal, os 6948 de mesmo caminho: 0 diferentes. Nenhum fd a mais.
- Tamanho próprio dessa cópia depois da união, com o comando do cartão: 40,8 MB mais 5,7 MB de inodes, 46,5 MB.
- A suíte e a mutação são as do CI do head: os cinco arquivos `tests/mutantes/v049-copia-une-arvore*.json` passaram.

O diff soma 114 linhas em `bin/forge-copia`, dentro do limite por item. O texto do PR traz o critério de reversão e diz o que não foi verificado (btrfs, usuário que não é root e a cópia de um projeto); também não verifiquei esses casos.
