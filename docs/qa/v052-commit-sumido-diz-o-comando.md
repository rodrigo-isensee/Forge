---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-commit-sumido-diz-o-comando
commit: bc6a2b0877c9d4dc993563ef35d72d86672723ad
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-30
---
# QA: mensagem do commit sumido (PR 2007, E900.1115)

- ci: bc6a2b0877c9d4dc993563ef35d72d86672723ad verde
Check-runs do sha lidos pela API: todos concluídos com sucesso ou pulados, fora `bateria (suíte verde, falta parecer)`, na fila; inclui a suíte nas 10 partes e a mutação das specs do diff.

afrouxamento real: não. Só muda o texto da mensagem: nos cenários lado a lado, a `develop` e o head saem com o mesmo código (1) enquanto o commit não é lido, e a linha só some quando ele passa a ser legível.

## Achados
- A1 (recomendado) bin/forge-check:3179 · em clone raso que tem o commit e não tem o pai, o comando da mensagem sai com 0 e a mesma linha volta a cada conferência; a develop também não sai; `git fetch --unshallow origin` seria o comando desse caso

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Seguir o comando da mensagem num clone sem o commit resolve | CT-01 | commit só em `refs/pull/<n>/head` | passou |
| Com vários commits ilegíveis, chega-se ao fim | CT-02 | 3 commits | passou |
| O comando funciona no servidor real | CT-03 | branch apagada | passou |
| Nenhum controle fica mais fraco | CT-01, CT-02, CT-04 | código de saída | passou |

## Cenários e resultado real
Lado a lado em repositório temporário: `bin/forge-check` de bb8a7215 (develop) e do head, rodando o comando copiado da própria mensagem e repetindo a conferência.

| CT | Cenário | develop | head |
|---|---|---|---|
| CT-01 | 1 commit de branch apagada | 3 voltas, a mesma linha | some após 1 comando |
| CT-02 | 3 commits ilegíveis | 6 voltas, a mesma linha | 1 comando por volta (e mais 2, e mais 1, um só); some após o 3.º |
| CT-04 | `pr --previo` | aviso com `git fetch` | aviso com `git fetch origin <sha de 40>` |
| CT-05 | clone raso sem o commit | não sai | some após 1 comando |
| CT-06 | clone raso com o commit e sem o pai | não sai | não sai (A1) |
| CT-07 | primeiro sha que o servidor não tem, seguido de um real | não sai | o comando falha com `not our ref`; a linha segue no primeiro sha, falha fechada como antes |

CT-03, servidor real, só leitura, clone descartável do repositório público. Commit de parecer `41807b1801abd425281523f84234e3caa0b2d898` (PR 991, branch apagada: o `ls-remote` da branch veio vazio e o de `refs/pull/991/head` deu esse sha):

```
antes: fatal: git cat-file: could not get object info
git fetch rc=0 depois: fatal: git cat-file: could not get object info
git fetch origin sha rc=0
tipo: commit
pai: 42beebf3aa0a72bc4d8357634d777b9843e1f6ef
docs/reviews/v048-vigiar-ci.md
```

## Vermelho antes do verde
`tests.test_commit_sumido_diz_o_comando` no head: 1 teste, OK.

```
vermelho: base=bb8a7215926e head=bc6a2b0877c9 módulos=test_commit_sumido_diz_o_comando (restrito por --modulos)
revertidos à base: bin/forge-check, changelog.d/v052-commit-sumido-diz-o-comando.md
tests.test_commit_sumido_diz_o_comando.ComandoDaMensagem.test_o_comando_da_mensagem_traz_o_commit_de_branch_apagada · H=ok · B=falha · prova (asserção)
contagem: prova (asserção)=1
```

## Mutação
Não rodada nesta máquina (carga, por instrução do pedido): vale o check-run `mutação (specs do diff)` do sha, com sucesso, sobre `tests/mutantes/v052-commit-sumido-diz-o-comando.json`. O diff não muda condição; `bin/forge-mutante --cobertura --base bb8a7215926e2070d6f4b3370e4ad6e80c72cf51` não listou nenhuma sem mutante.

## Não verificado
Os quatro módulos de teste com o texto esperado trocado não rodaram aqui; vale a suíte do CI.
