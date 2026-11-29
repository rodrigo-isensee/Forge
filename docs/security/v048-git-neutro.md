---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-git-neutro
commit: 86cfe853e49d9faa8006ffd030db4046f592fb90
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (melhoria/v048-git-neutro, PR 996, 1.ª rodada)

Gatilhos: hook fora do sandbox, execução de comando pela config de repositório do agente (SEG-GIT-FORA-DO-SANDBOX, G1), arquivo protegido (bin/forge-check).

Escopo lido: diff `62d6f42f..86cfe853` (bin/forge-check `git()`, `git_sem_filtros`; tests/test_git_neutro.py; tests/apoio_volta_unica.py; bin/forge-testes; mutantes; prova de custo) e todo comando git que o forge-check e os hooks rodam (inventário dos subcomandos e das opções de cada chamada).

O que a mudança fecha, conferido: `core.fsmonitor`, `core.hooksPath` e os filtros clean/smudge/process (com `required`) de `.gitattributes` e `info/attributes` não rodam mais pelo `git()` (bin/forge-check:601-640). Prova: `python3 -m unittest tests.test_git_neutro`, 8 testes OK no head, incluindo o caso de abuso S4 pelo hook conformidade. A falha de leitura da config fecha (128 sem rodar). O nome de filtro com `=` passa pelo `--config-env`.

O que fica aberto: os drivers de merge (A1, provado de ponta a ponta pelo hook), a verificação de assinatura (A4) e a busca preguiçosa (A5). Esses dois últimos foram provados só no `git()` direto: nenhuma chamada de hook alcançada nesta rodada os aciona. Textconv e diff externo: toda chamada com conteúdo passa `--no-ext-diff --no-textconv` (por exemplo, bin/forge-check:653, 1213, 1375, 1559, 3835, 4264, 4607). As de `--name-only` e `--raw` não acionam o driver. O `show` só lê blob `ref:caminho`, sem textconv. Sem achado aqui. `--no-optional-locks`: o `status` (hooks/vigia.py:451, bin/forge-check:11109) pode regravar o índice da pasta, mas não executa comando. Sem caminho de ataque, logo sem achado.

CI do head 86cfe853 (run 46244626109): vermelho. Três partes da suíte falham: test_ambiente_git (A2), test_hooks_volta_corpus (A3) e test_fechar_corte.test_marca_que_nao_mede_nao_envia (parte 1/5). Este último fica fora do domínio de segurança: o tech-lead decide se é da mudança.

## Achados
- A1 (bloqueante) bin/forge-check:601 · drivers de merge da config da pasta (`merge.<d>.driver`, ligados por `info/attributes`) rodam no `merge-tree` do `git()`; o hook parecer, fora do sandbox, executa o comando ao conferir `gh pr create` numa pasta do agente. explorável: S1
- A2 (bloqueante) tests/test_git_neutro.py:31 · CI vermelho: test_ambiente_git.test_nenhum_modulo_roda_git_sem_o_ponto_unico recusa o `env_limpo()` do teste novo, que não é montado com `sem_manutencao` (run 46244626109, parte 3/5)
- A3 (bloqueante) tests/apoio_volta_unica.py:235 · CI vermelho: test_hooks_volta_corpus mede 6092098 passos do interpretador, acima do teto de 6090934; a medida gravada no PR (6090474) não fecha no CI (run 46244626109, parte 4/5)
- A4 (recomendado) bin/forge-check:601 · `log.showSignature=true` mais `gpg.program` da config da pasta rodam o programa no `log` e no `show <commit>` do `git()`; incluir `-c log.showSignature=false` fixo em `GIT_NEUTRO` (sem leitura nem processo a mais)
- A5 (recomendado) bin/forge-check:601 · num clone parcial (promisor), o `cat-file -e` de um objeto ausente pelo `git()` roda o `remote.<n>.uploadpack` da pasta; fora do `GIT_REDE`, levar o `SEM_TRANSPORTE` de hooks/conformidade.py:305 para o `git()` e `GIT_NO_LAZY_FETCH=1` no ambiente
- A6 (recomendado) hooks/agentes.py:1124 · `cat-file --batch-check` em `Popen` fora do ponto único, sem `GIT_NEUTRO` nem bloqueio de transporte (busca preguiçosa, A5); o mesmo em hooks/pesado.py:70; cartão, fora do delta

## Sondas
- S1 · s6.sh: repo com .forge/versao, merge.m.driver=touch marca, `f merge=m` em info/attributes, parecer desatualizado por merge; hook parecer.py com `cd <repo> && gh pr create --base develop --head melhoria/x` · espera: marca ausente · obtido: marca criada (rc 2)

## Detalhe dos achados
**A1.** Evidência: o `git()` (bin/forge-check:625-641) zera só as chaves de `GIT_FILTRO` (bin/forge-check:602). O `merge-tree --write-tree` de `arquivos_divergentes` (bin/forge-check:781), de `diff_vazio` (4347) e de `inicio_da_volta` (4873) aplica o atributo `merge=` lido de `.git/info/attributes` e roda `merge.<d>.driver` pelo shell. Em bin/forge-check:3254, o `--attr-source` vazio cobre `.gitattributes`, mas não `info/attributes`, como o próprio comentário de bin/forge-check:600 registra.
Caminho de ataque: o agente sob injeção, dentro do sandbox, monta uma pasta que pode escrever (TMPDIR ou `~/.forge-contrib`). Nela põe `.forge/versao`, `.git/config` com o driver, `info/attributes` e uma branch com parecer desatualizado por um merge da develop. Depois roda `cd <pasta> && gh pr create ...`. O hook PreToolUse (`hook.projeto(pasta, clone_do_forge=True)`, hooks/parecer.py:879) chama `cmd_pr` → `arquivos_divergentes` fora do sandbox, e o comando roda com os privilégios do dono. A sessão S1 usou outra pasta como projeto da sessão: a pasta vem do `cd`.
Severidade: alta, porque é escape do sandbox com execução local. Exige agente comprometido e não exige rede.
Correção mínima: ampliar `GIT_FILTRO` para `^(filter[.].*[.](clean|smudge|process|required)|merge[.].*[.]driver)$`, sem processo a mais, porque `merge-tree` já está fora de `GIT_SEM_FILTRO`. O driver deve receber um valor que **falhe**, por exemplo uma segunda variável com `false`, e nunca vazio. Com driver vazio, `sh -c ""` sai 0 e o merge simulado marcaria "limpo" com o lado de cá, o que abriria a conferência de `arquivos_divergentes`, em vez de cair no conflito que diverge (falha fechada). Zerar todos os `merge.*.driver` cobre também `merge.default` e `merge.<d>.recursive`, que apontam para outro driver pelo nome. Teste: S1 como caso de abuso em tests/test_git_neutro.py, pelo hook e pelo `git()` direto, com `info/attributes` e `.gitattributes`.
Esforço: P. Dono: o autor do PR (tech-lead).

**A2.** O teste novo monta o ambiente por fora do utilitário que test_ambiente_git exige. A correção é usar `sem_manutencao` na montagem, como pede a mensagem do teste. Dono: autor. Esforço: P.

**A3.** O teto do corpus no CI (6090934) fica abaixo do medido (6092098). Remedir no CI e atualizar `MEDIDA_DO_CORPUS` e a prova em tests/provas/v0479-corpus-custo.md. A correção de A1 não deve mudar a conta, porque só altera o regex. Dono: autor. Esforço: P.

**A4.** Sonda local, no `git()` direto: com um commit com cabeçalho `gpgsig` mais `log.showSignature=true` e `gpg.program=<script que cria marca>`, a marca surgiu em `log -1 --format=%H` e em `show --no-patch HEAD`. Não surgiu em `show HEAD:f` nem em `rev-parse`. Há caminho pelo hook se alguma conferência do `cmd_pr` rodar `log` na pasta, por exemplo `commit_junto_do_parecer` (bin/forge-check:2177) e `parecer_anterior` (4594). Nesta rodada não o reproduzi de ponta a ponta, por isso é recomendado. A correção é uma constante em `GIT_NEUTRO`. Dono: autor. Esforço: P.

**A5.** Sonda local, no `git()` direto, num clone parcial (`extensions.partialClone`, `remote.origin.promisor=true`, `remote.origin.uploadpack=<cria marca>`): `cat-file -e <sha ausente>` criou a marca. `rev-list` e `branch -r --contains HEAD` não buscaram. A única chamada de hook com sha de fora já usa o `SEM_TRANSPORTE` (hooks/conformidade.py:2803). `GIT_NO_LAZY_FETCH` só vale no git 2.44 ou mais novo (a estação tem 2.43), então o bloqueio de transporte por `-c` é o que vale hoje. O `SEM_TRANSPORTE` inteiro (hooks/conformidade.py:305-308) bloqueia `protocol.allow`, `protocol.file.allow`, `protocol.ext.allow`, `protocol.git.allow`, `protocol.ssh.allow`, `protocol.http.allow`, `protocol.https.allow`, `protocol.ftp.allow`, `protocol.ftps.allow` e `protocol.fd.allow`, todos com `never`. Dono: autor. Esforço: P.

**A6.** São chamadas de git fora do ponto único, que o test_ambiente_git não pega porque usam `Popen`, ou porque o `rev-parse` não aciona os mecanismos. O risco hoje vem da busca preguiçosa no `cat-file --batch-check`. Vai como cartão para o dono de hooks/agentes.py.

## Riscos aceitos e ferramentas
Nenhum risco aceito. As sondas são locais e passivas: repositórios descartáveis em TMPDIR, um script que só cria um arquivo-marca, nada de rede. Ferramentas da skill ausentes no PATH, registradas como lacuna: gitleaks, zizmor, actionlint, Semgrep CE, osv-scanner. O diff não toca workflow nem dependência.
