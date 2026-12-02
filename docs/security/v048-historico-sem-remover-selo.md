---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-historico-sem-remover-selo
commit: 91ca41499d8a880e966e0156e39a4197e677e8ea
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-02
---
# Review de segurança: v048 (PR 1128, Histórico só cresce, 1ª rodada, E14.1277)

Diff `41d07b80...91ca4149` contra a develop. 1ª rodada desta branch, sem parecer anterior a revalidar. Fecha o A3 do parecer de segurança do #1127 (`docs/security/v048-volta-conta-pelo-historico.md`, sondas S3 e S5). Revisor: security-engineer, que não é o autor.

- ci: 91ca41499d8a880e966e0156e39a4197e677e8ea verde via 59f52baf28c0a241a57127ca6ee7d352e40af5cc

No sha revisado, o run 46817283413 está verde: bateria, suíte 1 a 10, instalação, teto de pulados e árvore provada. O run da catraca 46817283378 falhou e foi refeito verde em 46817344122. O descendente `59f52baf` só acrescenta o parecer de QA, e todos os checks dele estão verdes.

## Gatilhos
Gatilhos: controle do Forge (`hooks/conformidade.py`, nova trava HISTORICO-SEM-REMOVER-SELO), fonte da contagem de voltas do R-QA.

## A3 do #1127
Está fechado. A correção mínima pedida era barrar a linha de portão que some pelo Write, pelo Edit e pelo MultiEdit.
- `remove_linha_protegida` (`hooks/conformidade.py:1673`) aplica a edição ao arquivo de hoje e compara o multiconjunto das linhas de `LINHA_PROTEGIDA` (`:68`).
- O `arquivo` recusa como `TRAVA` (`:2418`).
- A S3 é o caso `edit-tira-o-selo`, recusado. A S5 (Edit com `new_string` vazio sobre a linha `brief selado`) é o mesmo caso.
- Com o `hooks/conformidade.py` da base, o teste novo falha: 34 linhas `FAIL`, contadas por mim no clone de revisão.

Além do pedido, a guarda cobre:
- o `parecer conferido` e a `DECISÃO DO DONO`;
- o Bash (`historico_pelo_bash`, `:2422`, chamado em `:2068`, `:2384` e `:2393`);
- a sessão do Forge, como trava.

## Caminhos listados pelo autor
| Caminho | Fechado | Teste (`tests/test_historico_sem_remover_selo.py`) |
|---|---|---|
| Write sem a linha, Write que muda a decisão, `content` não texto | sim | `write-sem-o-selo`, `write-muda-a-decisao`, `write-conteudo-nao-texto` |
| Edit que tira a linha, trecho dela, `replace_all`, sem `new_string` | sim | `edit-tira-o-selo`, `edit-trecho-do-parecer`, `edit-replace-all`, `edit-sem-new-string` |
| MultiEdit que tira a decisão | sim | `multiedit-tira-a-decisao` |
| `sed -i`, também depois do `cd` | sim | `sed-i`, `sed-i-depois-do-cd` |
| `>` e `>>` | sim | `redirecao`, `redirecao-acrescenta` |
| `tee`, `cp` (arquivo e pasta), `mv` origem, `ln -sf`, `dd of=`, `truncate`, `rm`, `rm -r docs/pedidos`, `find -delete` | sim | um caso por caminho (`tee` a `find-delete`) |
| `python3 -c`, heredoc, `perl -i`, `awk -i inplace` | sim | `python-c`, `python-heredoc`, `perl-i`, `awk-inplace` |
| `git checkout HEAD -- <pedido>` | sim | `git-checkout` (o `git restore` foi sonda minha, recusado) |
| Sessão do Forge: Edit, Write, `sed -i`, `python3 -c`, `rm`, `rm -r docs`, `find docs -delete` | sim | `test_na_sessao_do_forge_vale_como_trava` |
| Controles livres (acrescentar, ler, gravar fora, mover para outra pasta, pedido sem linha, mesmo texto fora de `docs/pedidos/`) | livres | `test_acrescentar_ler_e_gravar_fora_seguem_livres` |

O que rodei no clone de revisão:
- `python3 -m unittest tests.test_historico_sem_remover_selo`: 3 testes OK.
- `bin/forge-mutante` com os dois JSON e `--base 41d07b80`: HS-M1 a HS-M16 mortos.

## Regressão
Sondas próprias no hook, pelo fixture do teste novo. Seguem livres:
- `forge-check anotar` (também por `bin/` e por `python3 bin/forge-check`), `forge-check brief selar` e `forge-check entrega`;
- `cat`, `grep`, `git diff` e `git log` do pedido, e `git add`;
- `python3 -c` que só lê o pedido, `cp` do pedido para fora, `echo` que cita o caminho e `git checkout <branch>`.

Um projeto com pasta `pedidos` fora de `docs/` não é alcançado: `texto_do_pedido` exige `docs/pedidos/<nome>.md` (`:1649`), e `pedidos_no_alvo` só abre `docs/pedidos`. O `mv src/app.js docs/` no projeto recusa pela regra de `docs/security/aceites/`, como já recusava na base.

Sondas que recusam com a mensagem da regra: `git restore` (com e sem `--source`), `git show ... >`, `install`, `rsync`, `unlink`, `shred`, `mv` sobre o pedido, `cp -r` para a pasta, `tar -C`, `git mv`, `git rm`, `bash -c` e `sed -i` por `$PWD/`, `src/../` e `./docs//`. No Edit, recusam o caminho relativo, o `src/../`, o CRLF, o sufixo na linha, o NotebookEdit e a decisão trocada.

## Grafias para cartão
Pela ordem do dono, a grafia que a base já deixava livre vira cartão e não bloqueia. Todas abaixo eram livres na base, que não protegia a saída de linha nenhuma.

Do autor (lista do PR e `docs/hooks.md`):
- editor interativo (`vim -c`, `ed`);
- caminho em variável (sondado: `f=docs/pedidos/p1.md; : > $f` passa);
- caminho montado no programa (sondado: `pathlib.Path('docs','pedidos','p1.md').write_text('')` passa) e script em arquivo;
- `git reset --hard`, `git stash` e `git checkout .`;
- `mv -t`;
- Write/Edit por um link de outro nome;
- `rm -rf` da cópia inteira.

Achadas nesta revisão, para o mesmo cartão:
- Curinga do Bash: `rm docs/pedidos/*.md`, `sed -i '/selado/d' docs/pedidos/*.md` e `docs/pedidos/p?.md` passam (rc 0). `pedidos_no_alvo` (`:1662`) recebe o caminho com o `*` sem expandir, e `texto_do_pedido` não abre o arquivo e devolve vazio. Correção mínima: expandir o curinga do alvo com `glob` antes de ler, como a prova da suíte (S8) já faz.
- Edit e Write com `//` ou `/./` no `file_path` (`{raiz}/docs//pedidos/p1.md`, `{raiz}/docs/pedidos/./p1.md`) passam: o regex de `:1649` não casa. Correção mínima: `os.path.normpath` antes do regex, que não custa `realpath`.
- `echo docs/pedidos/p1.md | xargs rm` passa. É o mesmo caso do caminho fora da linha (variável).

O cartão sugerido pelo autor, `docs/pedidos` no marcador crítico, cobre o curinga, a variável parcial e o programa montado com o literal. Não cobre o `//` no Edit nem o `xargs`.

## Achados

## Sondas

## Detalhe dos achados
Nenhum achado. As grafias acima vão para cartão, pela ordem do dono, e não são achados desta rodada.

## Riscos aceitos e ferramentas
Sem risco aceito. Usei só o `unittest`, o `bin/forge-mutante` e sondas pelo fixture do teste novo (`tests/test_hooks.Fixture`), num diretório temporário fora do repositório. Nenhuma ferramenta externa foi necessária.
