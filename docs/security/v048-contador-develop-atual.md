---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-contador-develop-atual
commit: c82fac2c2cfc774255550f58ddfcc6af76e67b57
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-28
---
# Review de segurança: contador pela develop do origin (v048 E14.5, rodada 1)

1ª rodada completa no head `c82fac2c`, sobre `9479650b..c82fac2c`: `bin/forge-contador` (o `ref_padrao` novo, `git` sem prompt), `bin/forge_estado.py` (o motivo do contador na frente, com teto), testes e specs de mutante. Revisão estática e local, em paralelo ao code review e ao QA. As sondas rodaram só em repositórios locais em `/tmp/claude-0` e numa porta fechada de `127.0.0.1`, sem rede externa.

Evidência própria em c82fac2c: `python3 -m unittest tests.test_forge_contador tests.test_forge_status_estado`: `Ran 58 tests ... OK`. A suíte inteira fica para o CI do PR. Na hora deste parecer, `gh pr checks` mostrava os jobs `pending` e nada verde, então este parecer não afirma CI verde.

## Gatilhos
Gatilhos: endpoint externo (chamada de rede nova ao remoto `origin`: `git ls-remote` e `git fetch` em `bin/forge-contador:41` e `:46`), no contador cujo número vai para a promoção.

## Achados
- A1 (bloqueante) bin/forge-contador:41 · ls-remote casa o padrão refs/heads/develop pela cauda, e o código pega a 1ª linha; um ramo a/refs/heads/develop no origin vem antes na ordem e o contador conta por ele, diz "develop do origin em <sha da isca>" e sai 0, com ou sem a develop real.

## Sondas
- S1 · origin com a develop real e um ramo órfão `a/refs/heads/develop` (plugin.json 5.0.8); `forge-contador` sem --ref num clone · espera: a versão da develop real (0.1.1) com o sha dela · obtido: `5.0.9: sem contagem de 20 (develop do origin em 70bd592512a2)`, rc=0 (sha da isca)
- S2 · o mesmo origin sem a develop, só com `a/refs/heads/develop` · espera: rc=2 com o motivo, sem número · obtido: `5.0.9: sem contagem de 20 (develop do origin em 70bd592512a2)`, rc=0

## Detalhe dos achados
**A1.** Evidência: `bin/forge-contador:41` pega `.partition("\t")[0]` da saída inteira de `git ls-remote --exit-code origin refs/heads/develop`. O `ls-remote` trata o argumento como padrão casado pela cauda: `refs/heads/a/refs/heads/develop` também casa, e a saída vem em ordem de nome, com `refs/heads/a/...` antes de `refs/heads/develop`. Sondas S1 e S2 (script em `/tmp/claude-0/sondas-sec29b.sh`). Caminho de ataque: quem pode criar ramo no `origin` (colaborador, ou o token do bot que os agentes usam) cria `a/refs/heads/develop`, ou qualquer nome que acabe em `/refs/heads/develop` e venha antes de `develop` na ordem. A partir daí, `forge-contador` e `forge-check status` passam a mostrar a versão e a contagem que a isca quiser, com a fonte declarada "develop do origin", e esse número vai para a promoção. É o mesmo defeito que o pedido corrige (contar por uma develop errada), agora com a etiqueta de certo. Com a develop real apagada (S2), o contador também não falha fechado. Severidade: baixa, porque exige escrita no `origin` e o ganho é a integridade do número da versão. Bloqueia por ser defeito de comportamento provado num controle com gatilho. Correção mínima: ler as linhas da saída e aceitar só aquela cujo nome, depois do `\t`, é exatamente `refs/heads/develop`. Se não houver essa linha, `Erro` (rc=2, sem número). Isso pode ser feito com `nome == "refs/heads/develop"` num laço sobre `splitlines()`. Teste: origin com `a/refs/heads/develop` ao lado da develop real conta pela real; origin só com a isca sai 2. Esforço P. Dono: tech-lead (autor da E14.1).

**O que foi conferido e está certo (pedido no brief).**
- *Sem FETCH_HEAD, sem tags.* `bin/forge-contador:46` usa `fetch -q --no-tags --no-write-fetch-head origin develop`. Sonda local: depois do fetch, `.git/FETCH_HEAD` não existe e a tag nova do remoto não foi trazida. O fetch atualiza `refs/remotes/origin/develop` (atualização oportunista do refspec configurado) para o valor certo. Não é problema de segurança, mas a docstring diz "só leitura".
- *Remoto fixo.* O nome `origin` vem fixo no código, e o `--ref` não desvia a busca. Um `url.<x>.insteadOf` na config da cópia desvia sim (sonda local: o contador contou por outro repositório). Para isso, porém, é preciso escrever no `.git/config` ou no `~/.gitconfig` da própria pessoa. Esse acesso já dá execução de código pelo git (hooks, `core.sshCommand`), e um clone não traz `.git/config`. Sem caminho realista novo, não há achado. Fixar a URL quebraria reescritas legítimas (https para ssh).
- *Falha fechada.* Com `ls-remote` falho, `origin` sem develop ou fetch falho, o contador sai 2 com o motivo e sem número (sonda com porta fechada: rc=2). Se o sha lido sumir entre o `ls-remote` e o uso (develop reescrita), `git show` falha, o fallback `tag --merged <sha>` também falha e o contador sai 2. A exceção é A1.
- *Sem prompt nem segredo exibido.* `GIT_TERMINAL_PROMPT=0` e `stdin` nulo em `bin/forge-contador:23`-`24` e `:31`. Com uma credencial na URL do `origin`, o motivo mostrado tira o usuário e a senha (o git limpa a URL). O `forge_estado.py:166` corta o motivo em 160 caracteres.
- *Teto.* `bin/forge_estado.py:159`-`162`: o contador lento vira "não verificável" com o teto de 20 s. Ele não trava o `forge-check status`.
- *Custo (R-CUSTO).* A rede nova é o próprio remoto git do projeto, sem serviço cobrado.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura estática, sondas locais com git e o interpretador, e os testes do delta. Varredura de segredos e SAST não se aplicam ao delta, que não traz segredo, dependência nem workflow.
