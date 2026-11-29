---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-f5-tamanho-hook
commit: 6782dcb196911c524900f498fcdbdedb26872d57
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 E14.546, PR #1035 (F5 tamanho pela ferramenta, parte do hook), 1ª rodada

Escopo: `7c7c6929...6782dcb1`, um commit (`feat(hooks): gh pr create no Forge recusado acima de 150 linhas de código, com o corte sugerido (v048 E14.531)`): `hooks/parecer.py` (+49 −4), `tests/test_hook_parecer_tamanho.py`, 13 fixtures `tests/hooks/parecer/tamanho-*`, `tests/mutantes/v048-f5-tamanho-hook.json` e `-2.json` (M1 a M14), `docs/hooks-fixtures.md` e o fragmento em `changelog.d/`. Desenho: `docs/arquitetura/f5-tamanho-pela-ferramenta.md`, F5.2.

## Como foi verificado
- ci: `gh pr checks 1035` no run 46304868439 (headSha 6782dcb1). Bateria, catraca e instalação passaram. `suíte (python 3.12, parte 4/5)` falhou em `test_hooks_volta_corpus.CorpusDaVoltaUnica.test_corpus_nos_dois_hooks` (A3). A falha é determinística (contagem de subprocessos e de passos), não de infraestrutura; sem rerun.
- `python3 -m unittest tests.test_hook_parecer_tamanho` (ambiente limpo, `env -i`): 7 testes, OK.
- As 135 fixtures dos hooks que citam `pr create` (as do corpus de hoje e as 13 novas), pela máquina do `tests/test_hooks.py`: OK. A fixture antiga `forge-clone-pr-create-head-ausente-bloqueia.json` não foi editada no diff; continua verde porque a recusa nova ("branch `<x>` não existe localmente, sem o tamanho…") contém o trecho que ela espera. Nenhuma fixture existente mudou.
- `bin/forge-mutante` das duas specs, 1 processo: M1 a M14 morreram (M10 por erro do teste, ver A4). `bin/forge-mutante --cobertura --base 7c7c6929`: as 13 linhas de guarda do diff cobertas, rc=0.
- Sondas com o hook real (fixture derivada de `tamanho-rascunho-151-bloqueia.json`, mesmo repositório, só o comando trocado) e com `parecer.analisar` e `_comum.mensagem` direto.

## O que está certo
- Um comportamento só (recusa na abertura), 53 linhas de código, abaixo do teto do H1.
- A conta não é copiada: o hook chama `forge_check().tamanho_na_abertura` (F5.1, na develop), que usa `contagens_do_intervalo`, `e_codigo`, `linhas_de_codigo`, `corte_do_intervalo` e `recusa_de_abertura`.
- A conferência roda antes do retorno do rascunho, só no clone do Forge e só com base `develop` (sem `--base` conta como develop); develop ou head ausente recusa (falha fechada, ADR 0009 seção 7).
- `corpo_do_arquivo` segue a seção 6 do desenho: caminho literal, `-` recusado, `realpath` dentro da cópia, `O_NOFOLLOW`, `fstat` de arquivo comum, teto de 64 KiB lido com `+1`. A ameaça de corrida entre o `realpath` e o `open` fica com o parecer de segurança.
- Uma guarda, um mutante, um teste de comportamento do ramo de falha; teste por subprocesso no corpus.

## Achados
- A1 (bloqueante) hooks/parecer.py:534 · Opção repetida engana a recusa: o hook lê o 1º `--base`, o gh usa o último. `gh pr create --draft --base homolog --base develop` com 151 linhas passa (S1) e abre na develop. Idem `--body-file a --body-file b`. Corrigir: recusar `--base`, `--head` e `--body-file` repetidos, com fixture.
- A2 (bloqueante) hooks/parecer.py:972 · Requisito do desenho (seção 3) não cumprido: a recusa tem ~300 caracteres e o `mensagem` a corta em 200 (S2); somem o comando do corte inteiro e a exceção. Ela diz "no corpo do PR", mas só `--body-file` vale. Corrigir: texto até 200 que caiba os dois, com fixture.
- A3 (bloqueante) tests/apoio_volta_unica.py:188 · CI vermelho no head: `test_corpus_nos_dois_hooks` (suíte parte 4/5, run 46304868439) dá 4723 subprocessos contra o teto de 4631 e 6152263 passos contra 6094950 (+0,94%, acima do 0,5% que o time decide). Reduza o custo ou meça de novo e peça a autorização do dono.
- A4 (recomendado) tests/test_hook_parecer_tamanho.py:71 · M10 (`if comum` -> `if True`) só morre porque o `os.read` da pasta levanta erro, não por uma afirmação: o teste não prova "não lê". Use um FIFO com escritor aberto e o motivo escrito nele, e afirme o retorno vazio.
- A5 (recomendado) hooks/parecer.py:964 · O head local vem antes de `origin/<head>`: branch local atrasada em relação ao remoto conta menos que o PR que o gh abre (recusa menos). Preferir o mais novo ou o remoto quando existir; hoje só a catraca do F5.3 segura.

## Sondas
- S1 · fixture tamanho-rascunho-151 com o comando `gh pr create --draft --base homolog --base develop --title t --body x` no hook real · espera: código 2 com "linhas de código acima do teto" · obtido: código 0, stderr vazio (controle com um só `--base develop`: código 2)
- S2 · `_comum.mensagem("R-REVIEW", recusa_de_abertura(151, corte de bin/a.py 150 e bin/b.py 1, ""))` · espera: o comando `forge-check pr <pedido> --previo` e a exceção na linha · obtido: corte em 200 caracteres em "(os testes de cada parte vão junto dela)…", sem os dois

## Verificação
- ci: 6782dcb196911c524900f498fcdbdedb26872d57 vermelho

## Parecer
Reprovado, por três bloqueantes.

- **A1** (`hooks/parecer.py:534` e `:960`). Problema: o `opcao` devolve a primeira ocorrência, e o `gh` (pflag) fica com a última. Com isso, a guarda nova (`nome_da_branch(base or "develop") != "develop"`) decide sobre uma base que não é a do PR, e o tamanho deixa de ser conferido com uma forma trivial do comando. O desenho pede, na seção 9 (AR-10, AR-11), que as formas do gh que o hook não lê recusem. A catraca do F5.3 ainda não está na develop, então hoje nada segura esse caminho. Sugestão: no `pr create`, `--base/-B`, `--head/-H` e `--body-file/-F` repetidos recusam com `R-REVIEW`. Uma fixture `tamanho-base-repetida-bloqueia` e um mutante na guarda nova. Severidade: bloqueia (controle contornado, sonda S1).
- **A2** (`hooks/parecer.py:972`). Problema: `recusa_de_abertura` (F5.1) monta uma linha de cerca de 300 caracteres. O hook a passa inteira ao `bloquear`, que a corta em `LIMITE_MENSAGEM` (200). No caso mais simples do corpus já se perdem "o corte inteiro: forge-check pr <pedido> --previo" e a forma da exceção. A seção 3 do desenho exige a linha de até ~200 caracteres com os dois PRs e esse comando. Além disso, "no corpo do PR" leva o agente ao `--body`, que este hook recusa, e isso custa mais uma volta. Sugestão: o hook monta a própria linha, ou passa a parte fixa como `cauda`. A linha deve trazer o corte em uma ou duas unidades, o comando e "`teto: excedido, <n> linhas, <motivo>` no --body-file". A fixture deve afirmar o comando e o `--body-file`. Severidade: bloqueia (requisito do desenho, sonda S2).
- **A3** (CI, `tests/apoio_volta_unica.py`, CORPUS-CUSTO-CONTADOR). Problema: com o diff, o corpus dos hooks chega a 4723 subprocessos, 92 a mais que os 4631 do teto, e o interpretador a +57313 passos (0,94%). O teto não tem folga, e o time só decide aumentos até 0,5% no total; acima disso, quem decide é o dono. Sugestão: baixar o custo. As 13 fixtures abrem um repositório cada e rodam o `numstat` da conta. Os casos de corpo (stdin, `--body`, link, fora da cópia) já têm teste direto em `CorpoDoArquivo` e podem sair do corpus. Se ainda passar do teto, faça medida nova, com a prova em `tests/provas/v0479-corpus-custo.md`, e peça a autorização do dono pelo Jarvis. Severidade: bloqueia (CI vermelho no head).
- A4 e A5 são recomendados e viram cartão depois do merge.

Commits: um commit, Conventional Commits em português, com a etapa; tamanho dentro do H1. Itens do Entregar do brief do autor: `hooks/parecer.py`, testes, fixtures e specs presentes no commit; nenhum item sem commit.
