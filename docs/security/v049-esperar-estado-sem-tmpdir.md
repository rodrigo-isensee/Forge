---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-esperar-estado-sem-tmpdir
commit: 1a076e9355a463545bacdd6d5781302d088b3456
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-17
---
# Review de segurança: v049-esperar-estado-sem-tmpdir (PR 1580, E1.2691)

Parecer novo sobre o PR inteiro, da base `1e30b979` ao head `1a076e93`: a skill, o fragmento do changelog, `tests/test_forge.py` e `tests/mutantes/tmpdir-com-recuo.json`. Os commits seguintes trazem só pareceres.

Afrouxamento real: não. O hook `hooks/conformidade.py` não muda no diff. A guarda de texto fica mais estreita: `test_formas_do_recuo` (`tests/test_forge.py:8307`) agora lê a `esperar-estado` inteira e recusa `$TMPDIR` e `${TMPDIR...}` fora da frase do envio (`tests/test_forge.py:8316-8321`), inclusive a forma com recuo, que antes era exigida. Ao sair de `DESCRICOES` (`tests/test_forge.py:8292`), a skill deixou de ser cobrada por `test_nenhum_tmpdir_sem_recuo`. A cobertura passou para a nova função, a sonda S1 do review (`tests/test_forge.py:8323`) prova que ela pega `$TMPDIR` em prosa, e o arquivo de mutantes ganhou a mutação que põe `$TMPDIR/gh` na linha do cache.

## Gatilhos
Gatilhos: texto de skill que manda o agente montar comando com o envio (cache do gh ao lado de `gh pr create`), guarda de teste da conformidade

## Achados

## Sondas

## Detalhe dos achados
Sem achado. Em ordem de verificação:

- **Segredo:** `skills/esperar-estado/SKILL.md:36` só muda o lugar do `XDG_CACHE_HOME`. Essa pasta recebe o cache de respostas do gh. A credencial fica na configuração do gh, que o `XDG_CACHE_HOME` não move. O diff não traz chave, token nem forma de chave.
- **Escrita fora do scratchpad:** a receita nova aponta para `/tmp/claude-<uid>/s/<sessão>/scratchpad`, a pasta da própria sessão. Nesta máquina, `/tmp/claude-0` e `/tmp/claude-0/s` têm modo 0700 e são do dono da sessão. A receita antiga, `${TMPDIR:-/tmp}`, recuava para `/tmp`, que todos os usuários leem e onde qualquer um pode criar o link antes. A nova é mais estreita. Se o agente colar os marcadores `<uid>`/`<sessão>` sem trocá-los, o shell lê `<uid` como redirecionamento de entrada e para na primeira redireção que falha, antes de rodar o comando. Isso não abre caminho de ataque (não há atacante: é erro do próprio agente) e a frase "sem variável" já manda trocar.
- **A trava segue recusando a forma antiga:** sondei o `hooks/conformidade.py` do head como a sessão do Forge com o papel tech-lead (entrada PreToolUse pela stdin, `CLAUDE_PROJECT_DIR` na raiz da sessão). Resultados: `XDG_CACHE_HOME=${TMPDIR:-/tmp} gh pr create --base develop --fill` → rc=2, R-CONFORMIDADE "`${` com ação crítica"; `XDG_CACHE_HOME=$TMPDIR gh pr create ...` → rc=2, R-CONFORMIDADE "`$TMPDIR` com ação crítica"; `XDG_CACHE_HOME=/tmp/claude-0/s/abc/scratchpad gh pr create ...` → rc=0; `XDG_CACHE_HOME=<literal> gh pr view 1580 --json state` → rc=0. O papel dev, nas mesmas linhas, cai antes em "gh pr create é de tech-lead" (R-CONFORMIDADE). A regra do cache, que aceita o literal, segue em `hooks/conformidade.py:1124`, sem mudança.
- **Suíte:** o CI do head `1a076e93` (rodada 50191271153) está todo verde: as 10 partes da suíte, a bateria, a instalação, a mutação das specs do diff e o teto de pulados. Rodei localmente `tests.test_forge.TmpdirComRecuo` no head: 3 testes OK. A mutação local não rodou porque a máquina estava acima do teto de carga. Vale a do CI.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, sonda local do hook do head e a classe de teste no head. Faltou no PATH a varredura de segredos. Isso é lacuna, não achado: o diff tem 6 arquivos de texto, li todos à mão e não vi segredo.
