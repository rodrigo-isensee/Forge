---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-f5-tamanho-hook
commit: 6782dcb196911c524900f498fcdbdedb26872d57
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (#1035, F5-TAMANHO-PELA-FERRAMENTA, parte do hook), 1ª rodada

E14.548, 1ª rodada no head 6782dcb1 (base develop 7c7c6929). Lido: o diff inteiro de `hooks/parecer.py` (`corpo_do_arquivo`, `tamanho_na_abertura`, o `--body-file` em `analisar` e a chamada em `conferir`), o parser em que ele se apoia (`opcao`, `bandeira`, `ordem_do_gh`, o laço do `gh pr`), `bin/forge-check:1578` (`tamanho_na_abertura`, diff de três pontos e estrito), `tests/test_hook_parecer_tamanho.py`, as 13 fixtures `tamanho-*` e as duas specs de mutante.

## Gatilhos
Gatilhos: código de controle do Forge (hook `parecer`, portão R-REVIEW na abertura do PR), leitura de arquivo indicado pela entrada do comando.

## Achados
- A1 (bloqueante) hooks/parecer.py:533 · `gh pr new` (alias do create no gh, confirmado no help da versão instalada) não é lido como create: o F5 e todo o `pull_request` ficam de fora e o PR de 151 linhas para a develop passa (S1). Correção: aceitar `create` e `new`.
- A2 (bloqueante) hooks/parecer.py:316 · `opcao` pega a 1ª ocorrência e não pula o valor de outra opção; o gh vale a última e dá a palavra seguinte ao `--title`. `--base homolog --base develop`, `-B homolog -Bdevelop` e `--title -B --base develop` saem da develop e passam (S2 a S4).
- A3 (bloqueante) hooks/parecer.py:535 · a exceção é lida de um arquivo que o gh não usa como corpo: `--body-file corpo.md --body-file vazio.md` e `--title --body-file corpo.md` liberam o PR de 151 linhas sem `teto: excedido` no corpo publicado (S5, S6).

## Sondas
- S1 · fixture tamanho-normal-151-bloqueia com o comando `gh pr new --draft --base develop --title t` · espera: rc 2, acima do teto de 150 · obtido: rc 0
- S2 · mesma fixture, `gh pr create --draft --base homolog --base develop --title t` · espera: rc 2, acima do teto de 150 · obtido: rc 0
- S3 · mesma fixture, `gh pr create --draft --title -B --base develop` · espera: rc 2, acima do teto de 150 · obtido: rc 0
- S4 · mesma fixture, `gh pr create --draft -B homolog -Bdevelop --title t` · espera: rc 2, acima do teto de 150 · obtido: rc 0
- S5 · mesma fixture com corpo.md (a exceção) e vazio.md, `gh pr create --draft --body-file corpo.md --body-file vazio.md --base develop --title t` · espera: rc 2 · obtido: rc 0
- S6 · mesma fixture com corpo.md (a exceção), `gh pr create --draft --base develop --title --body-file corpo.md` · espera: rc 2 · obtido: rc 0

## Detalhe dos achados
Como as sondas rodaram: um script fora da cópia monta, pela máquina do `tests/test_hooks.py` (`Fixture` e `executar_em_lote`), a fixture `tests/hooks/parecer/tamanho-normal-151-bloqueia.json` com o comando trocado e os arquivos `corpo.md` (`teto: excedido, 151 linhas, x`) e `vazio.md` na raiz, e espera rc 2. O corpus de legítimos da família, no mesmo script, se comporta certo: `--base=develop`, `env gh pr create`, `--body` com o texto da exceção e `-F -` recusam com rc 2. `tests.test_hook_parecer_tamanho` no head: 7 testes, OK.

**A1.** Evidência: `hooks/parecer.py:533` compara só `["create"]`; `gh pr new --help` traz `ALIASES gh pr new`. Caminho de ataque: o agente que abre o PR (ou o que copia um comando de outro lugar) escreve `gh pr new`; o hook devolve None em `analisar`, não chama `pull_request` e a recusa do F5 não acontece; também caem as conferências que já existiam ali (resultado gravado do `forge-check pr`), o que torna o alias um contorno geral do portão de abertura. Severidade: alta (controle do Forge contornado por um comando documentado). Correção mínima: `toks[j: j + 1] in (["create"], ["new"])`, com a fixture `tamanho-new-151-bloqueia`. Esforço P. Dono: autor da branch.

**A2.** Evidência: `hooks/parecer.py:316-324` (`opcao`) devolve a 1ª ocorrência de `--base`/`-B` e casa `-B` mesmo quando ele é o valor do `--title`; o gh (pflag) guarda o último valor e consome a palavra seguinte como valor de opção de texto. Caminho de ataque: com a base repetida, ou com o `-B` como valor de outra opção, o hook lê `homolog` ou `--base`, `nome_da_branch` dá outra branch e `tamanho_na_abertura` retorna em `:960`; o gh abre o PR na develop. Severidade: média (exige variação deliberada do comando, que o brief manda cobrir). Correção mínima: ler `--base`, `--head` e `--body-file` do create como o gh lê: percorrer `args` pulando o valor das opções de `CREATE_COM_VALOR` e ficar com a última ocorrência (formas `--x v`, `--x=v`, `-Xv`, `-X=v`); ou recusar o create com qualquer dessas opções repetida, ou com grupo de opções curtas que a contenha (`-dB`). Fixtures `bloqueia` para S2, S3 e S4. Esforço P. Dono: autor da branch.

**A3.** Evidência: `hooks/parecer.py:535` usa a mesma `opcao` para o `--body-file`; `corpo_do_arquivo` (`:970`) lê o 1º arquivo, ou a palavra que o gh deu ao `--title`. Caminho de ataque: o PR acima do teto é liberado pela exceção num arquivo que não vira o corpo publicado; quem revisa o PR não vê `teto: excedido` nem o motivo, que é a razão da exceção ser lida do corpo. Severidade: média. Correção mínima: a mesma leitura de A2 para o `--body-file` (a última, pulando valores), e recusar quando o create também traz `--body`, `--fill`, `--fill-first`, `--fill-verbose`, `--template` ou `-T`, que dão outro corpo. Fixtures `bloqueia` para S5 e S6. Esforço P. Dono: autor da branch.

Visto e sem achado: o caminho do `--body-file` resolve com `realpath` e precisa ficar dentro da raiz (`../` e caminho absoluto fora recusam); o último componente em link falha no `O_NOFOLLOW`; `O_NONBLOCK` com `fstat` faz o FIFO e a pasta não travarem nem liberarem; a leitura para em 64 KiB + 1; `-`, `~`, `$`, crase e curingas recusam. O hard link dentro da cópia para um arquivo de fora e a troca da pasta entre o `realpath` e o `open` só servem para a própria exceção (o texto lido não é exibido nem gravado), sem ganho para quem os monta: não são achado. A develop ou o head ausentes recusam (`test_sem_develop_recusa`, fixture `tamanho-head-ausente-bloqueia`).

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. CI do head 6782dcb1 (run 46304868439): `suíte (python 3.12, parte 4/5)` vermelha (o log do job não foi lido: o download foi negado no sandbox); o resto verde. Ferramentas ausentes no PATH, registradas como lacuna e não instaladas: varredor de segredo e SAST. O diff não toca workflow, dependência nem segredo.

- ci: 6782dcb196911c524900f498fcdbdedb26872d57 vermelho
