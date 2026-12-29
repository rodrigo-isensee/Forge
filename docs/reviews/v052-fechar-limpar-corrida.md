---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-limpar-corrida
commit: 4572465fc37bd7c46419bdcd4938849593acf77e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, E900.804 (PR 1954)

## Parecer
Aprovado, sem achados. O que alguém escreve na cópia entre a conferência e a retirada dela do lugar não some mais: a limpeza confere de novo no `.lixo/` e devolve a que mudou.

## A remoção
- **Um caminho só:** o clone da branch, o clone antigo e a entrada solta saem por `tirar_pelo_lixo`. A conferência depois da troca de nome é a mesma função de antes dela (`item_preso`, `antigo_preso`), com o caminho e o git apontados para o `.lixo/`.
- **Erro na conferência segura a cópia:** git, `find` ou reflog que não se lê conta como preso, como antes. A cópia que outro processo tirou do `.lixo/` no meio também cai aí, e a limpeza a procura pelo dispositivo e inode.
- **Erro na troca de nome:** sem `.lixo/`, com ele sendo link, ou com o destino tomado, a cópia fica no nome e o fechamento sai com pendência. A volta tenta o nome, o nome com a hora e `fica-`; não sobrescreve.
- **Interrupção:** morta antes da marca de conferida, o `forge-copia varrer --apagar` devolve a pasta inteira ao nome; depois da marca, termina a sobra. O arquivo solto interrompido fica no `.lixo/` e o `varrer` só o lista (lido no código dele): não se perde.
- **Remoção que falha:** o comando pendente aponta a sobra já conferida, não o nome, que pode ter sido reocupado.

## As specs de mutação
- **Mesma guarda:** nas seis specs antigas mudam só os trechos procurado e trocado, que acompanham a linha para dentro das funções novas; o texto da guarda é o mesmo. O teste declarado também, salvo na leitura da origin em `v0480-fechar-limpar-clone`, que ganhou um a mais.
- **Trechos no lugar:** todos os mutantes declarados para `bin/forge-fechar` e `bin/forge-copia` acham o trecho uma única vez, no head e na junção com a develop. As oito specs do diff estão verdes no CI, e a `--cobertura` não aponta condição sem mutante.
- **A troca de `|| :` por `|| return 1`** (clone sem commit no HEAD, em `v048-limpeza-mp6-2`): refeita em cópias descartáveis, confere com o corpo do PR.

| Árvore | Troca na guarda | `test_clone_sem_commit_no_head_fica` |
|---|---|---|
| base e head | `\|\| :` | passa: equivalente, o `ls-tree` de `mudanca_na_copia` já segura |
| head | `\|\| return 1` | falha: o mutante solta a cópia, e o teste vê |
| head | `\|\| :` e sem a guarda do `ls-tree` | falha |

A forma nova é mais forte: solta o clone de fato. A mensagem do commit a8713eb4f diz que a forma antiga "virou" equivalente; já era na base, como diz o PR.

## Junto com o PR 1952
Os dois se sustentam.
- **Junção com a develop 452dacc90991d94bc382e593d6355266ce1d77e5:** sem conflito de texto, e o PR 1952 não toca `bin/forge-fechar`.
- **O mesmo `.lixo/`:** o fechamento só tira entradas do primeiro nível de `~/.forge-contrib/wt`, então o `.lixo/` dele é o da pasta das cópias, o mesmo que o PR 1952 passou a usar e que o `varrer` lê fora de um projeto. Os nomes seguem a mesma forma.
- **A trava:** o `limpar` pega a trava da limpeza geral; o fechamento, não. O `varrer --apagar` ainda pode correr junto com ele, e o caso está coberto: a cópia volta ao nome e o aviso diz onde.
- **Ensaiado aqui, na árvore da junção:** `test_fechar_limpar_corrida` 7 e `test_forge_fechar` 73, OK.
- **O CI com a develop dentro precisa provar:** a suíte inteira, com `test_testes_tocados` (a lista fixa com as duas entradas), `test_copia_limpar_trava` e `test_fechar_limpar_corrida` na mesma árvore, e as specs do diff verdes. O verde de hoje não tem o PR 1952.

## Provas
- **Vermelho antes:** o módulo novo sobre o `bin/forge-fechar` da base-sha ec310651ee0971145502711511a7781c49158944 falha em 6 dos 7 testes. O sétimo, o da leitura da origin que imprime e falha, prende uma guarda que já existia.
- **No head:** `test_fechar_limpar_corrida` 7 e `test_forge_fechar` 73, OK. A suíte e a mutação são as do CI.

## Limites declarados no PR, aceitos
- Quem já está dentro da pasta ainda pode escrever entre a segunda conferência e a remoção. A janela não some, encolhe.
- `.lixo/` em outra partição: não ensaiado, nem aqui (o sandbox não deixa montar). Pela leitura, o `mv` copiaria em vez de renomear, e a escrita durante a cópia poderia se perder; exige montar o `.lixo/` à parte.
- O clone com `core.worktree` absoluto, ou `alternates` que não se resolve fora do nome, passa a ficar, com aviso.

afrouxamento real: não. Nenhuma conferência saiu; a remoção ganhou uma segunda, a faxina deixou de tocar o `.lixo/`, e as cópias que mudam de destino passam a ficar, não a sair. A palavra a mais em `test_testes_tocados` só inclui o módulo novo na lista esperada.

- ci: 4572465fc37bd7c46419bdcd4938849593acf77e verde
