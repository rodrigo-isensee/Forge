---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-abrir-pr-arquivos
commit: f478aec3916cb2b5f40a3c6cffbb4e4223398475
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (PR 1003, E14.317, 1ª rodada)

Escopo: diff `1bc33680..f478aec3` (`bin/forge-abrir-pr`, `tests/test_forge_abrir_pr.py`, `tests/mutantes/v048-abrir-pr-arquivos.json`, `docs/indice-forge.md`, fragmento do changelog).

## Gatilhos
Gatilhos: controle do Forge (guarda de escopo do PR pelo brief selado, antes do cliente do GitHub).

## Resumo
- Nomes do diff não injetam nada no cliente: a criação do PR segue com lista de argumentos sem shell e corpo pelo stdin (`bin/forge-abrir-pr:174-175`); os nomes só viram linhas `brief:` no stdout. Sonda local com nomes `bin/a<LF>b`, `bin/$(touch PWNED)`, `-x.py` e `bin/ç.py`: o git os devolve entre aspas com escape C, todos acusados como fora, rc=1, gh não chamado, nenhum arquivo criado (falha fechada).
- Brief ilegível sai 2 sem gh (`:135-138`, teste `test_brief_ilegivel_sai_2_sem_gh`); o conteúdo do brief nunca é impresso (só o tipo do erro).
- Defeito provado: renomear um arquivo fora do escopo para um caminho declarado passa sem falta, porque `git diff --name-only` com detecção de renomeação lista só o destino (`:155`); a remoção simples do mesmo arquivo é acusada (A1, S1).
- O caminho do `--brief` não fica preso a `docs/briefs` nem ao selo: qualquer arquivo legível serve, inclusive um brief escrito pelo próprio autor com `arquivos: *` (A2). Sem vazamento de conteúdo; é bypass da guarda, que já é opcional.
- Testes: `tests.test_forge_abrir_pr` na cópia de revisão, 21 testes OK.
- CI do head f478aec3 na leitura: suíte 3/5 pendente, o resto verde (suíte 1, 2, 4 e 5, bateria, catraca, instalação); não afirmo CI verde, e o parecer reprova por A1.

## Achados
- A1 (bloqueante) bin/forge-abrir-pr:155 · `diff --name-only` com renomeação lista só o destino: `git mv fora.py bin/fora.py` (fora.py fora da linha arquivos:) sai 0 e abre o PR; o `git rm` do mesmo arquivo sai 1. Corrigir com `--no-renames` e teste de renomeação.
- A2 (recomendado) bin/forge-abrir-pr:135 · `--brief` lê qualquer caminho, sem exigir `docs/briefs` nem conferir o selo (`selo_do_brief` do forge-check): o autor passa um brief próprio com `arquivos: *` e a guarda aprova. Prender ao diretório dos briefs ou ao selo.

## Sondas
- S1 · repo do teste com fora.py na base; na branch `git mv fora.py bin/fora.py`, commit, push; `forge-abrir-pr x --corpo corpo.md --titulo 'feat: x' --brief brief.md` (arquivos: lib.py, bin/) · espera: rc=1 com `brief: fora.py fora da linha arquivos:` e sem gh · obtido: rc=0, gh pr create chamado 1 vez

## Detalhe dos achados
**A1.** Evidência: `bin/forge-abrir-pr:155` (`fc.git(raiz, "diff", "--name-only", f"{mb}..HEAD")`), usado em `fora_do_brief` (`:76-82`). O git tem `diff.renames` ligado por padrão, então a renomeação vira uma linha só, com o caminho novo; a origem, apagada da árvore, não passa pela guarda. Caminho de ataque: o agente autor (o ator que a guarda de escopo vigia) tira da árvore um arquivo fora do brief (teste, hook, regra) movendo-o para uma pasta declarada; a guarda aprova e o PR abre. A remoção direta do mesmo arquivo é acusada, então é furo de requisito ("lista os arquivos do diff fora dela"), não escolha. Severidade: baixa a média (os portões de review, a catraca e as invariantes seguem depois), bloqueante por ser defeito provado em controle com gatilho. Correção mínima: `"diff", "--name-only", "--no-renames", f"{mb}..HEAD"` na linha 155 (lista origem e destino; a montagem do corpo passa a listar os dois, o que é mais fiel), mais um teste `git mv` de arquivo fora para pasta declarada esperando rc=1 com a origem acusada, e um mutante que tire o `--no-renames`. Esforço: P. Dono: tech-lead (autor da E14.232).

**A2.** Evidência: `bin/forge-abrir-pr:135` lê `Path(a.brief)` sem conferir pasta nem selo. Caminho de ataque: o autor escreve um arquivo com `- arquivos: *` no Entregar e o passa em `--brief`; tudo casa pelo glob. Sem ganho de confidencialidade (o conteúdo não é impresso; `--brief /etc/hostname` deu rc=1 acusando `lib.py`, falha fechada). O ganho do autor é igual a omitir o `--brief` (teste `test_sem_brief_o_diff_nao_e_conferido`), por isso recomendado. Correção mínima: recusar com rc=2 o brief cujo caminho resolvido (`Path.resolve()`) não esteja em `docs/briefs/` do repositório de contribuição, ou conferir o selo com `selo_do_brief` do forge-check; o aproveitamento pleno vem quando quem chama (Jarvis ou `forge-fechar`) passar o brief obrigatoriamente. Esforço: P. Dono: tech-lead.

Observação sem caminho de ataque: `tests/mutantes/{pedido}[^/]*\.json` (`:80`) aceita specs de pedido de prefixo igual (pedido `v04` aceita `v048-x.json`); o `pedido` é dado pelo próprio autor.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas de varredura de segredos, SAST e de workflows ausentes no PATH desta estação (lacuna registrada; revisão manual e sondas locais).
