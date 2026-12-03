---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-git-grep-teto
commit: ba74f871906f1a97883b12f973b1bab590d50acf
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-03
---
# Review de segurança: v048 (E14.1498, PR 1150, E14.1473 git-grep-teto)

- ci: ba74f871906f1a97883b12f973b1bab590d50acf verde (`gh pr checks 1150` rc=0, run 47116568795 e catraca 47118711323: bateria, catraca e conferência, instalação, suíte 1/10 a 10/10, teto de pulados e árvore já provada em `pass`; os `skipping` são os jobs de push na develop e a cobertura informativa)
- 1.ª rodada; diff lido: `bin/forge-check` (`versoes_que_citam`, `lote_do_git`, `blobs_das_pastas`, `subcomando_do_git`, a mensagem de tempo esgotado), `bin/forge-testes`, `tests/apoio_volta_unica.py`, os mutantes, a prova do corpus e o teste novo.

## Gatilhos
Gatilhos: controle do Forge (`bin/forge-check pr`, detector de parecer reprovado escondido), sem credencial, dependência nem workflow.

## Achados
- A1 (recomendado) bin/forge-check:12505 · a mensagem de tempo esgotado imprime o 1.º argumento do git sem `sem_controle`/`nome_seguro`; no `show <sha>:<caminho>` o caminho vem da árvore da branch e pode ter quebra de linha ou ESC: imita outra linha da saída lida pelo agente. Envolver em `sem_controle(...)`.

## Detalhe dos achados
**A1** · evidência: `bin/forge-check:12505` com `subcomando_do_git` (`bin/forge-check:658`); antes, `e.cmd[3:5]` era sempre o par constante `-c core.fsmonitor=false` de `GIT_NEUTRO`, sem texto da branch. Sonda local: `subcomando_do_git(['git','-C','/r','-c','a=b','show','<sha>:docs/security/nl\nforge-check: ok\x1b[2K.md'])` devolve o `\n` e o `\x1b` crus na mensagem. · caminho de ataque: quem escreve na branch revisada cria um parecer com nome de arquivo com quebra de linha; se o `git show` desse caminho estourar os 5 s (máquina carregada, que é o cenário deste PR), a saída do `forge-check` ganha uma linha forjada lida pelo agente. Exige o tempo esgotado naquela chamada: probabilidade baixa. · severidade: baixa · correção mínima: `sem_controle(subcomando_do_git(e.cmd))` na linha 12505 (a convenção do arquivo para saída lida por modelo, como o `PedidoFora` duas linhas abaixo) e um caso no `TempoEsgotado` com `\n` no argumento · esforço: P · dono: autor do PR (software-engineer).

Sem achado no núcleo do controle. O que sustenta:
- Equivalência (o risco era o falso "nenhuma", rc 1, que dispensa a busca em `reprovados_escondidos`): o filtro por blob (`bin/forge-check:3598`) é substring de bytes, superconjunto do `git grep -F --all-match` sem `-i` (casamento por linha implica a substring; nem `reprovado` nem nome de branch têm quebra de linha; o grep sobre árvore não aplica filtro nem textconv). O grep final roda com os mesmos commits e pathspec `:(literal)` só dos caminhos que citam (`bin/forge-check:3602`), subconjunto das pastas: a saída é a do grep antigo restrita a um superconjunto dos acertos.
- Sonda diferencial local (função nova com `GREP_DIRETO_ATE=-1` contra o grep das árvores inteiras, nas 3 pastas com barra final): nomes com quebra de linha, Latin-1 inválido, BOM, aspas e barra invertida, `-` no início, `:`, subpasta funda, blob binário com NUL, CRLF, symlink citando os dois textos dentro da pasta e symlink em outra pasta: saídas idênticas (código 0, mesmas 17 linhas, mesma ordem).
- Falha fechada: `rev-list`, `cat-file --batch-check` e `--batch` que falham ou respondem fora do pedido (cabeçalho com outro id, outro tipo, tamanho curto, objeto `missing`) dão 2, que `reprovados_escondidos` conta como escondido; árvore malformada faz o `rev-list` com caminho falhar antes. Pasta ausente (`missing`) ou que é arquivo é pulada, igual ao grep com a barra final que os chamadores passam (`bin/forge-check:2303`, `:3670`). O corte em 50 commits é escolhível pelo autor da branch, mas os dois ramos têm a mesma saída.
- Recomendação sem cartão, não explorável: `lote_do_git` guarda em memória todos os blobs distintos das pastas da leva; um autor hostil com blobs grandes só derruba o `forge-check` do próprio PR (estouro de 5 s ou de memória sai diferente de zero: falha fechada), sem ganho.

Rodado aqui no head ba74f871: os testes `tests.test_forge_check_versoes_citam` e `tests.test_conferencia_dois_pedidos`, os mutantes de `tests/mutantes/v048-git-grep-teto*.json` e a sonda diferencial acima.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, testes do item, mutantes declarados e sondas locais; sem varredor de segredos nem SAST no PATH (lacuna do ambiente; o diff não traz credencial).
