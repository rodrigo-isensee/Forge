---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-copia-ensaio-e-sinal
commit: f1175a36af7978a15c3481f1f3a2c44d0799045b
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-30
---
# QA: v052, ensaio da limpeza de cópias (E900.1036, PR 1993)

Aprovado, com uma recomendação. O PR ficou só com o ensaio: `limpar --seco` e `varrer --seco` não gravam conteúdo na cópia, o veredito é o da rodada real nos cenários usuais e o sinal no meio do ensaio não deixa pasta temporária.

- ci: f1175a36af7978a15c3481f1f3a2c44d0799045b verde

afrouxamento real: não. O que decide se uma cópia sai não mudou. A busca do PR mesclado não cria ref nem dispara a limpeza do git, o que é mais restrito. Fora do ensaio a ferramenta não instala tratador de sinal, e os cenários de sinal deram o mesmo resultado da develop. Nas specs de mutantes anteriores, os trechos acompanham o código novo e uma guarda passou a ser provada por outro teste; o teste antigo segue na suíte.

Os achados do parecer anterior (`e670a5d`): o da pasta temporária no sinal está resolvido aqui. Os da criação pela metade e do sinal repetido saíram deste PR, com o código da parada, para E900.1029 e E900.1030; nesses dois pontos o head se comporta como a develop.

## Achados

- A1 (recomendado) bin/forge-copia:1798 · reproduzido: com `:` no caminho do TMPDIR, `limpar --seco` e `varrer --seco` dizem que a cópia sem PR e já na develop fica, e a rodada real a apaga; na develop os dois dizem que sai.

## A1: passos, esperado e obtido

Severidade baixa: pede um TMPDIR fora do comum, e a cópia apagada está limpa e com o item acabado.

1. Cópia de branch enviada, sem PR, com o conteúdo já na develop.
2. `TMPDIR` apontando para uma pasta existente com `:` no nome.
3. `forge-copia limpar <cópia> --seco`, `forge-copia varrer --seco` e depois `forge-copia limpar <cópia>`.

- Esperado: o mesmo veredito nos três.
- Obtido no head: os dois ensaios saem com "fica" (sem `vazio: sim`), e a rodada real sai 0 e apaga. O `PATH` de uma entrada só, montado com o caminho da pasta do ensaio, se parte no `:`.
- Obtido na develop: os três dizem que a cópia sai.

## Critério → teste → resultado

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: o ensaio não grava nada na cópia | CT-01 | objeto, ref, config e reflog; tamanho e data | passou |
| CA-2: ensaio e rodada real dão o mesmo veredito | CT-02 | cópia que sai e cópia que fica, com PR, sem PR e sem rede | passou, salvo o A1 |
| CA-3: sinal no meio do ensaio não deixa pasta temporária | CT-03 | SIGTERM, SIGHUP, Ctrl-C e sinal ignorado | passou |
| CA-4: fora do ensaio o sinal age como na develop | CT-04 | clone, worktree, limpar e varrer --apagar | passou |

Permissões e acessibilidade: n/a (ferramenta de linha de comando, sem papel nem tela).

## Cenários e resultado real

Develop `6435b0994` e head `f1175a36a` lado a lado, em repositório, casa, remoto e `gh` descartáveis. `git merge-tree` da `origin/develop` com o head sai sem conflito.

CT-01 e CT-02: lista de arquivos com modo, inode, tamanho, data e conteúdo, antes e depois de cada chamada.

| Cenário | Veredito (ensaio e real no head) | Develop grava no ensaio | Head grava no ensaio |
|---|---|---|---|
| PR mesclado, branch remota apagada | sai e sai | objeto | nada |
| Commit além do PR | fica e fica | objeto | nada |
| Commit só no reflog, contido no PR | sai e sai | nada | nada |
| PR sem a ref no origin; mudança não salva | fica e fica | nada | nada |
| Repositório aninhado estragado | fica e fica, mesmo motivo | objeto | nada |
| Refspec de PR na config, sai e fica | sai e sai; fica e fica | objeto, refs e reflog | nada |
| Worktree | sai e sai | objeto no principal | nada |
| Sem PR, fora da develop | fica e fica | objeto | nada |
| Sem PR, já na develop | sai e sai | só a data de um objeto | só a data do mesmo objeto |
| Cadeia de alternates de 4 e de 5 níveis | sai e sai | objeto | nada |
| Nome de cópia com espaço, `#`, aspas e acento | sai e sai | objeto | nada |
| TMPDIR com espaço, aspas, `#` e `$` | sai e sai | só a data | só a data |
| TMPDIR com `:` | fica no ensaio, sai na real (A1) | só a data | nada |
| Sem rede: PR mesclado | fica e fica | nada | nada |
| Sem rede: sem PR, já na develop | sai e sai | só a data | só a data |
| Sem rede e sem `gh` | fica e fica | nada | nada |
| `gh` com falha; origin ausente | fica e fica | nada | nada |

`varrer --seco` deu o mesmo veredito do `limpar --seco` e não gravou nada além do descrito. `varrer --enviadas --seco`: diz que sai, não altera nenhum arquivo, e o `--apagar` a apaga.

CT-03, um sinal por vez com o ensaio preso em `status`, `rev-list`, `ls-remote`, `fetch` ou `gh pr list`:

- Head: a ferramenta sai pelo sinal recebido, a pasta do ensaio some e a cópia fica sem alteração. Na develop não há pasta.
- SIGHUP ignorado por quem chamou segue ignorado; o SIGTERM depois encerra sem sobra.
- Sinal só na ferramenta com a busca em curso (servidor demorado, 1 e 200 arquivos): o git dela termina com erro, e não sobra pasta nem muda a cópia. Na develop a busca que segue grava na cópia.
- O limite descrito no texto da ferramenta (pacote no meio do recebimento recriar a pasta) não foi reproduzido.
- Os processos abertos continuam vivos após o sinal, como na develop; isso é de E900.1030.

CT-04, sinal fora do ensaio, mesmos cenários nos dois lados e mesmo resultado (código de saída, processos que ficam, estado da cópia): `git clone`, `git switch`, `git worktree add`, `--instalar` (inclusive quem ignora o pedido e sinal repetido), `config`, `status`, `rev-list`, `ls-remote`, `gh pr list`, `fetch` e `forge-check vazio` do `limpar`, e `ls-remote` e `status` do `varrer --apagar`.

## Testes do autor

`python3 -B -m unittest discover -s tests -p test_copia_ensaio_e_sinal.py`: 14 testes, OK. A suíte e a mutação são as do CI: verdes no head, fora o check que espera o parecer.

`bin/forge-mutante --cobertura --base d3521e273d60968bb788428f89c302ac75936cfc`: rc=0, toda condição mudada tem mutante declarado.

Vermelho antes do verde:

```
vermelho: base=d3521e273d60 head=f1175a36af79 módulos=test_copia_ensaio_e_sinal (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v052-copia-ensaio-e-sinal.md, docs/qa/v052-copia-ensaio-e-sinal.md, docs/reviews/v052-copia-ensaio-e-sinal.md, docs/security/v052-copia-ensaio-e-sinal.md
contagem: não prova (passa na base)=5; prova (asserção)=9
```

Os 5 que passam na base são de comportamento que o PR tem de manter. Nenhum teste do módulo cobre o A1 nem o `--enviadas --seco`.
