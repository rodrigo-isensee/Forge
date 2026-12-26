---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-envio-unico-rebase-sem-head-name
commit: 6707db3b35a8031e9e0bbee6209923c2f99d3f20
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-25
---
# QA: v052, PR 1786 (parecer da E900.352)

afrouxamento real: não. Contra a develop, a condição que recusa o envio e as marcas conferidas são as mesmas; muda só o texto da recusa quando a pasta de rebase não tem `head-name`.

- ci: 6707db3b35a8031e9e0bbee6209923c2f99d3f20 verde

## Achados

- A1 (recomendado) bin/forge-enviar-pareceres:44 · (negocio) Em rebase real sem `head-name`, após o `--quit` o HEAD fica solto; rodar de novo diz só `0 PR aberto(s) da branch ;`. A recusa não diz o passo seguinte: resolver, `git add`, `git stash` e `git switch <branch>`.

## Plano e resultado
| Critério (E900.352) | Teste ou sonda | Fronteira protegida | Resultado |
|---|---|---|---|
| sem `head-name`: recusa e saída certas, e a saída funciona | `test_o_comando_sugerido_encerra_o_rebase_sem_head_name`; sondas de rebase real em conflito, nos dois modos | pasta vazia; pasta de rebase real sem o arquivo | passou |
| com `head-name`: segue `--continue` | `test_rebase_com_head_name_segue_com_continue`, `test_rebase_parado_com_o_head_solto_diz_qual`; sonda resolver e continuar | as duas pastas; raiz lida de outra pasta | passou |
| merge pela metade: recusa e saída inalteradas | `test_recusa_cada_marca_de_operacao`; sonda resolver e `merge --continue` | marca que não é de rebase | passou |
| cópia limpa: envia | `test_junta_os_tres_num_envio_so`; sonda após o `--quit` com o HEAD na branch | nenhuma marca | passou, `fim=ok envios=1` |
| aplicação de patches: texto próprio | `test_rebase_apply_com_applying_e_aplicacao_de_patches` | `rebase-apply` com `applying` | passou |

Teclado e acessibilidade: não se aplica (linha de comando).

## Depois do `rebase --quit`, a pessoa consegue enviar?
Sondas em repositórios de brinquedo, git 2.53.0.
- **Pasta de rebase vazia, HEAD na branch:** sim. O `--quit` limpa a marca e a rodada seguinte envia. O texto basta.
- **Rebase real parado em conflito, sem `head-name`:** não só com o texto. O `--quit` encerra e mantém arquivos e índice, mas o HEAD fica solto. A rodada seguinte recusa com `0 PR aberto(s) da branch ; publicar pede um só`, e o `git switch` falha enquanto houver conflito ou mudança preparada. Depois de resolver, `git add`, `git stash` e `git switch <branch>` voltam à branch (conferido). Nada se perdeu.

É **recomendado**, não bloqueante: o comando sugerido faz o que o texto diz, não há perda, e antes a saída sugerida (`--continue`) falhava nesse estado. Teste de negócio: sim (mudaria o texto na tela).

## Vermelho antes do verde
`bin/forge-testes --vermelho a26993d0d7ce95355806e8f33081747d33277dbf --modulos test_pareceres_envio_unico`

```
vermelho: base=a26993d0d7ce head=615a58391487 módulos=test_pareceres_envio_unico (restrito por --modulos)
revertidos à base: bin/forge-enviar-pareceres, changelog.d/v052-envio-unico-rebase-sem-head-name.md, docs/security/v052-envio-unico-rebase-sem-head-name.md
mantidos no HEAD: tests/mutantes/v052-envio-unico-rebase-sem-head-name.json, tests/test_pareceres_envio_unico.py
...test_o_comando_sugerido_encerra_o_rebase_sem_head_name · H=ok · B=falha · prova (asserção)
...test_rebase_apply_com_applying_e_aplicacao_de_patches · H=ok · B=falha · prova (asserção)
...test_recusa_cada_marca_de_operacao · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=33; prova (asserção)=3
```

No head: `python3 -m unittest tests.test_pareceres_envio_unico` deu `Ran 36 tests` e `OK`.

## Mutantes
Os cinco de `tests/mutantes/v052-envio-unico-rebase-sem-head-name.json` cobrem cada condição do diff: a troca do texto sem `head-name`; o `--continue` mantido com o arquivo; a procura a partir da raiz; a restrição às marcas de rebase; e a recusa que continua sem o arquivo. A única linha de condição mudada é a `bin/forge-enviar-pareceres:98`.

```
coberta · bin/forge-enviar-pareceres:98 · (três mutantes da spec) · declarado, não provado
forge-mutante: o semáforo da máquina saiu 3 e a máquina está acima do teto: CPU estrangulada no cgroup. Nada foi executado; tente de novo quando os processos deste container usarem menos CPU.
```

A rodada local foi recusada nas duas tentativas. A prova é a do CI no head de código: check-run `mutação (specs do diff) (tests/mutantes/v052-envio-unico-rebase-sem-head-name.json)`, id 160347940323, `success`. A saída por mutante não foi lida aqui.

## CI e limites
- Check-runs do `commit:`: suíte nas 10 partes, `bateria (verificações longas)`, `bateria (python 3.14)`, instalação, teto de pulados, mutação e `catraca` em `success`; os pulados são os de push na develop.
- Não verificado: uso num PR real e outras versões do git.
