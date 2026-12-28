---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-une-arvore
commit: fc21b0c3280bad58b51bffe3e89e862213870e7e
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-28
---
# QA: v049, a cópia nova divide os blocos iguais com o repositório principal (E1.4189, QA E1.4250)

Aprovado no PR 1895, sem achado. Nas provas abaixo a união não mudou arquivo da cópia nem do repositório principal, escrever depois num lado não alcançou o outro, e a cópia nova ficou com 46,0 MB próprios.

- ci: fc21b0c3280bad58b51bffe3e89e862213870e7e verde

afrouxamento real: não. O diff de código só acrescenta um passo depois da linha `criei`. Nenhuma recusa, conferência ou código de saída do `forge-copia` mudou, e o teste que já existia só ganha um módulo na lista esperada.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Une o que é igual | classe `Une`; sonda em árvore pequena | vazio, trecho de 16 MiB, tamanho ímpar, nome com espaço e acento | passou |
| Não muda conteúdo nem permissão | `U2SoComparando`, `U3Sha256`, `U4SoLeitura`; sonda | 1 byte diferente no início e só no último trecho; modos 0000, 0444 e 0755 | passou |
| Não segue link nem trava em FIFO | `U1SemLink`; sonda | link no arquivo e na pasta, FIFO nos dois lados, outra montagem | passou |
| A principal não é tocada | `U4SoLeitura`, `U5Fontes`; medida real | `.git`, `.env*`, `.lixo`; hardlink para fora da cópia | passou |
| Escrita depois não vaza | sonda com o kernel | escrever, truncar, mudar modo e apagar | passou |
| Falha só avisa | `U7FalhaNaoDerruba`, `NoClone`; sonda | sem suporte, erro por arquivo, fonte ausente | passou |
| Tetos | `U6Tetos` | 60 s e 200 mil entradas, com relógio falso | passou |
| Menos de 50 MB | medida real em xfs | cópia nova do Forge | 46,0 MB |

## Cenários e resultado real

### Medida e não alteração na cópia do Forge
Cópia nova criada pela forma padrão com a vigente, que ainda não une; antes de rodar qualquer teste nela, chamei o `unir` do head com o repositório principal como fonte.

```
antes: 73.3 MB proprios
antes: 5.7 MB de inodes
forge-copia: união de blocos: 6399 arquivos, 16.5 MB iguais, 1.5 s
fds a mais: 0
depois: 40.3 MB proprios
depois: 5.7 MB de inodes
copia: 11704 entradas; mudou: nada
principal: 6946 arquivos; mudou: nada
```
A comparação cobre modo, dono, grupo, número de links, inode, tamanho, mtime, ctime e sha256. No principal, só os caminhos que a cópia também tem. O principal estava numa branch de trabalho; o número varia com o quanto ele difere da cópia.
Carga na rodada, do `cpu.stat` (o `cpu.pressure` não existe aqui): `usage_usec` de 57020065055 a 57137776657, `throttled_usec` de 118133616340 a 118435305208.

### Árvore pequena, com o kernel de verdade
- Passada e repetição: 9 arquivos unidos, nenhum campo mudado em nenhum lado, nenhum fd a mais. O `filefrag` mostra bloco compartilhado nos iguais e nenhum no de 1 byte diferente, em `.env` e em `.env.local`.
- Escrita no mesmo inode, na cópia e na fonte: só o lado escrito mudou. Truncar, mudar o modo e apagar também ficaram num lado só.
- Fonte em outra montagem (pasta do sistema, só de leitura): 14 arquivos pulados, um aviso, nada mudou.

### Disco que não sabe dividir
Não há no sandbox disco sem suporte em que eu possa gravar, então o erro foi simulado sobre a árvore pequena: `EOPNOTSUPP` e `ENOTTY` encerram na primeira chamada; `EINVAL` e `EPERM` pulam arquivo a arquivo. Nos quatro, um aviso e nada mudado. O teste `test_com_o_ioctl_de_verdade_a_copia_sai_inteira_em_qualquer_sistema_de_arquivos` roda no CI sem o kernel falso; não li no log qual das duas saídas aconteceu lá.

### Testes, vermelho e mutantes
- `tests.test_forge_copia_unir`: 34 testes, `OK`.
- Vermelho antes do verde:

```
vermelho: base=28756934c2ee head=1c53297529f8 módulos=test_forge_copia_unir (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v049-copia-une-arvore.md, docs/reviews/v049-copia-une-arvore.md, docs/security/v049-copia-une-arvore.md
contagem: prova (API ausente)=32; prova (asserção)=1; prova (exceção)=1
```
- `bin/forge-mutante --cobertura` sobre a base do brief: todas as linhas de guarda que ele lista saem `coberta`; a saída é `declarado, não provado`.
- A prova da mutação é a do CI no head revisado: os cinco jobs das specs `tests/mutantes/v049-copia-une-arvore*.json` concluíram com `success`. Não baixei o log deles.

## Junção com a develop
`git merge-tree` do head com a develop em `3239cbb1e`: sem conflito.

## O que não foi verificado
- btrfs, usuário que não é administrador e a cópia de um projeto com os arquivos reais dele.
- O `clone` pela linha de comando com o kernel de verdade numa cópia que una blocos: o caminho inteiro está coberto por `NoClone`.
- O teto de 60 s com a máquina real.
