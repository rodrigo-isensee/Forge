---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-limpeza-mp6
commit: 1d4677fd28bf8e40d0a6774cafd938942b4f993c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: v048 (E14.697, PR 1045, volta 1)

Delta lido (`forge-check parecer delta`): b8618c44..1d4677fd, no domínio só `bin/forge-fechar` (`remoto_exato --pontas` com `refs/pull/*/head`; `preso_na_copia` soma as pontas de `refs/remotes` do clone; `limpar_antigos`: `ls-remote` com `com_teto 10`, solta com `.git` em qualquer nível fica). Testes novos em `tests/test_forge_fechar.py` (`LimparAntigos`) lidos para conferir a prova. A rodada anterior fica no git (b805045b).

- ci: 1d4677fd28bf8e40d0a6774cafd938942b4f993c verde

Gatilhos: apagamento fora do repositório (`rm -rf` em `~/.forge-contrib/wt`), entrada do disco e do remoto (nomes, branch, URL, refs do clone).

## Achados anteriores
- A1 (recomendado) resolvido. `preso_na_copia` (`bin/forge-fechar:739`) junta ao conjunto a conferir as pontas de `refs/remotes` do clone, de modo que a ref remota velha de uma branch apagada sem merge só conta se as pontas lidas agora (`heads`, `tags`, `refs/pull/<n>/head`; `bin/forge-fechar:323`) ou os heads mesclados a alcançam. As falhas fecham: `for-each-ref` que falha põe `erro` na lista, e o `rev-list --stdin` falha e fica; ponta que esta cópia não lê também falha e fica; `pontas` vazia (o `ls-remote` falhou) deixa a ponta velha de fora e o clone fica. Teste: `test_clone_de_branch_enviada_e_apagada_sem_merge_fica` (é a sonda da rodada anterior) e `test_clone_de_branch_apagada_com_pr_sai`.

## Conferências do delta (sem achado)
- `refs/pull/<n>/head` como "na origem": só diz que o objeto existe no origin, e lá ele é guardado pelo PR. Ninguém de fora consegue pôr ali um commit local que não foi enviado, então o filtro não abre caminho para apagar. `refs/pull/<n>/merge` fica de fora (sonda: clone com só a `merge` fica).
- Ponta velha que a cópia principal não leu (sem `fetch`): fica (sonda).
- A solta agora fica com `.git` em qualquer nível, o link quebrado aninhado também (sonda). `find` sem `-L` não segue link, e a falha do `find` faz a solta ficar. A observação da rodada anterior (clone aninhado numa solta) foi fechada pelo `test_solta_com_clone_dentro_fica`.
- O `com_teto 10` no `ls-remote --nomes`, quando estoura, deixa `heads` vazio e nenhum clone sai (`bin/forge-fechar:807`).
- O efeito em `limpar_clones`, que usa o mesmo `preso_na_copia`, é só mais conservador: um clone com ref remota velha não alcançada fica. Não abre caminho de apagar.
- Nada passa a ser apagado fora de `~/.forge-contrib/wt/`: o `find -mindepth 1 -maxdepth 1` e o `rm -rf --` não mudaram.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodei shellcheck no `bin/forge-fechar` (rc 0) e, localmente no head, `LimparAntigos` (16 verdes) e as 3 sondas acima (verdes, num arquivo de sonda que herda `LimparAntigos`). A suíte inteira ficou com o CI do PR 1045 no head (run 46354905504, success). Faltam no ambiente o gitleaks e o semgrep (lacuna; pela leitura, o delta não traz segredo).
