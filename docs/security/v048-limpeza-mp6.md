---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-limpeza-mp6
commit: b8618c4418f48228fce3dc602b3b7fbaab81fc90
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: v048 (E14.694, PR 1045, 1ª rodada)

Delta lido: ac091284..b8618c44 (`bin/forge-fechar`: `remoto_exato --nomes`, `preso_na_copia` extraído do `limpar_clones`, `limpar_antigos` novo no passo 7; testes `LimparAntigos`; mutantes; fragmento do changelog). Não havia parecer de segurança anterior desta branch: é a 1ª rodada, sem achado anterior a conferir.

- ci: b8618c4418f48228fce3dc602b3b7fbaab81fc90 verde

## Gatilhos
Gatilhos: apagamento de arquivos do usuário fora do repositório (rm -rf em ~/.forge-contrib/wt), entrada vinda do disco e do remoto (nomes de entrada, branch, URL do origin, config do clone).

## Achados
- A1 (recomendado) bin/forge-fechar:809 · Clone de branch enviada e depois apagada no origin sem merge sai: o preso_na_copia usa as refs remotas velhas do clone (--not --remotes), que ainda cobrem o commit sumido do origin. Exija o head alcançado pelas pontas atuais, refs/pull/*/head inclusas.

## Sondas

## Detalhe dos achados
**A1.** Evidência: `bin/forge-fechar:809` aceita a branch ausente de `heads` sem `sha_confere`; `preso_na_copia` (`bin/forge-fechar` na função, linha do `rev-list --exclude='refs/tags/arquivo/*' --all --not --remotes`) só olha o que as refs remotas locais do clone não cobrem, e a `refs/remotes/origin/<branch>` velha continua cobrindo os commits da branch apagada. Sonda (arquivo de sonda no scratchpad, herdando `LimparAntigos`): clone em `melhoria/y`, commit vazio, `git push origin melhoria/y`, `git push origin --delete melhoria/y` na cópia principal, tudo envelhecido 3 dias, `forge-fechar p1 --ref melhoria/x --limpar` → o clone é apagado (`existe depois: False`, `fim: código 0`). Caminho: quem apaga no GitHub a branch de um trabalho não mesclado (abandono, engano) perde a única cópia local depois de 2 dias parada; com PR, o commit sobrevive em `refs/pull/N/head`; sem PR, só no clone. Não é "trabalho não enviado" (foi enviado) e a especificação da E14.691 inclui "branch apagada", por isso não bloqueia; mas o changelog promete "sem commit fora da origem", e com o rebase e o squash desligados no repositório (decisão do dono de 29/11 20:44) o head de branch mesclada já é ancestral da base, então o ramo "apagada" só acrescenta o caso abandonado e o legado de squash. Severidade: baixa (perda acidental, sem atacante). Correção mínima: no ramo da branch apagada, apagar só se `git rev-list <sha> --not <pontas atuais> <merged_heads>` sair vazio, lendo também `refs/pull/*/head` nas pontas desse chamado (uma leitura só do `ls-remote`, já feita por `remoto_exato`); senão, fica. Teste: o da sonda acima (`fica`), e o `test_clone_antigo_de_branch_apagada_sai` continua passando. Esforço: P. Dono: tech-lead (autor da faixa `bin/forge-fechar`).

**Conferências que passaram** (sondas no mesmo arquivo de sonda, base `LimparAntigos`; todas verdes no head):
- Link simbólico em wt apontando para pasta de fora com dados: sai só o link, o alvo fica (`rm -rf --` não segue o operando; `find` sem `-L` mede o próprio link).
- Link em wt para clone de fora, limpo e de branch apagada: sai o link, o `.git` do alvo fica.
- Entrada com `.git` link para o `.git` da cópia principal: fica (comparação com `comum` por `pwd -P`, linha 803).
- Entrada com `.git` link para clone de fora com commit não enviado: fica (`preso_na_copia`).
- Nome de entrada com quebra de linha, `-rf` e `..`: `find -print0` + `read -d ''` + `rm -rf --` com o caminho inteiro; a pasta irmã fica. Caminho com `..` não nasce do `find -mindepth 1 -maxdepth 1`; o nome da branch só entra em `grep -qxF --` e em comparação de igualdade, nunca em caminho nem em comando.
- Worktree (`.git` arquivo) antiga: fica. Clone com stash, com worktree ligada, sujo, com commit local, com HEAD órfão, de outro origin, recente: fica. Leitura do `ls-remote` que falha: `heads` vazio, nenhum clone sai (falha fechada, linha 803). `find` que falha na medida do mtime: fica (linha 798). `HOME` vazio: varre `/.forge-contrib/wt/`, inexistente.
- `fsmonitor` e trava opcional do clone desligados no git do clone (`-c core.fsmonitor=`, `--no-optional-locks`), como no `limpar_clones`.

**Observação, sem achado (por especificação):** pasta solta antiga (sem `.git` no topo) sai inteira, inclusive clone git aninhado com commit não enviado (sonda: `wt/grupo/c2` com commit local, envelhecida → apagada). A E14.691 manda apagar as pastas soltas antigas sem dono aberto; no disco hoje todos os repositórios aninhados em wt são de sonda (origin `file://` de sonda ou sem origin; nenhum aponta para o origin do Forge), e o `forge-copia` cria cópias só no primeiro nível. Se um dia houver cópia aninhada de verdade, a guarda barata é pular a solta que tem `.git` aninhado com o mesmo origin.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: shellcheck no `bin/forge-fechar` (rc 0); testes `LimparAntigos` e as sondas acima rodados localmente no head (verdes); suíte inteira pelo CI do PR 1045 no head (verde). Faltaram no ambiente: gitleaks e semgrep (lacuna; o delta não traz segredo nem configuração com credencial, por leitura).
