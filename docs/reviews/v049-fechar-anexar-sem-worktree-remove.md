---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-anexar-sem-worktree-remove
commit: 46775b105c2cdcc1d4fc9c9267a1ba4885374424
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-20
---
# Review: v049 (E1.3116, PR 1624, E1.3107: marca do corte numa cópia sem worktree)

Revalidação pelo delta da volta. Li a saída de `forge-check parecer delta docs/reviews/v049-fechar-anexar-sem-worktree-remove.md`, intervalo `4e2b6afd..46775b10`, com 5 arquivos no domínio: `bin/forge-fechar`, o fragmento `changelog.d/v049-fechar-anexar-sem-worktree-remove.md`, `tests/test_fechar_marca_sem_worktree.py` e as duas specs `tests/mutantes/v049-fechar-marca-sem-worktree.json` e `-2.json`. Não reli nada fora disso. A volta trata o A1 de QA e de segurança (o hook de envio na cópia da marca) e o meu A1 (mutantes repetidos).

## Parecer
Aprovado.

- **Meu A1 (recomendado) foi resolvido.** As duas trocas do rm da cópia que repetiam outras specs saíram de `v049-fechar-marca-sem-worktree.json` e de `-2.json`. A guarda do rm segue coberta, uma vez cada, em `tests/mutantes/v0480-d4-corte-contador-4.json:79` (marca) e em `tests/mutantes/v0481-corte-completo-2.json:79` (anexar). Os lugares liberados agora cobrem as guardas novas.
- **A1 de QA e de segurança: o hook de envio roda nos três casos (R-VERIFY).** Em `copia_da_marca` (`bin/forge-fechar:2047`):
  - O `core.hooksPath` local agora é lido com `--local --includes`, então o valor que vem de `include.path` da config local também vai para a cópia.
  - Se não há `core.hooksPath` local, global nem do sistema, a cópia aponta para o `hooks/` do diretório comum por caminho absoluto, o mesmo diretório que a worktree antiga dividia.
  - Se há global ou do sistema, a cópia não recebe valor local, e o global vale nela como valia antes.
  - As leituras `git config --global|--system|--local` restringem o escopo e não enxergam o `/dev/null` que o caminho neutro (`git_ambiente`, `bin/forge-fechar:157`) injeta por `GIT_CONFIG_*`. O push da cópia segue no caminho de envio, com os ganchos ativos.
  - Os três testes novos (`.git/hooks` sem `core.hooksPath`, include e global) refazem as sondas da segurança e exigem o `gancho refs/heads/<marca>` no envio.
  - A falha do `config` do `hooks/` comum para antes de enviar, e `test_hooks_path_do_diretorio_comum_que_falha_nao_envia` prova isso.
- **Guardas do delta: um mutante por linha.** São cinco linhas, cada uma com mutante que o CI matou:
  - o `if git config "$escopo"`, contra o hooks/ comum por cima do global;
  - o `elif` do hooks/ comum;
  - o `|| return 1` desse config;
  - o `if valor=` com `--includes` (e a troca do `--includes` pelo `--local` puro, que o teste do include mata);
  - o `|| return 1` do config local, com o texto do `de` realinhado.
  
  O `for escopo` não é guarda.
- **Afrouxamento real?** Não. A volta só estreita: a cópia passa a levar o hook que a primeira versão perdia nos casos de include e de `.git/hooks`, e nenhuma guarda nem mutante de guarda viva sai. Os dois retirados eram duplicatas.
- Limite visto, sem gatilho: um `core.hooksPath` global que só vale por `includeIf "gitdir:..."` casa aqui e pode não casar na pasta temporária. Nenhuma config do Forge nem da `forge-copia` usa `includeIf`, e não provei que a worktree antiga casava. Por isso não é achado.
- Tamanho (H1): a volta soma cerca de 10 linhas de produção. O item segue bem abaixo de 150 linhas e com um comportamento só.
- Regras "ferramenta" (suíte, mutação, catraca, instalação, neutralidade): valem pelo CI do head, abaixo. Nas regras "leitura" que alcançam o delta (nomes, comentário de contrato, regra citada pelo ID), não achei desvio. O comentário da função foi atualizado com os três casos.
- Afetados rodados à mão no head: `python3 -m unittest tests.test_fechar_marca_sem_worktree` deu 9 testes, OK, e `shellcheck bin/forge-fechar` deu rc=0. Não rodei mutação local: vale a do CI no mesmo sha.
- Commits da volta: dois `fix(fechar)` em Conventional Commits em português, com a etapa citada. O fragmento em `changelog.d/` foi atualizado e o `CHANGELOG.md` ficou intocado.

- ci: 46775b105c2cdcc1d4fc9c9267a1ba4885374424 verde
Run 50680600625 (headSha conferido): suíte 10/10, mutação das quatro specs do diff, instalação, bateria (passos, verificações longas, python 3.14, pareceres), catraca e catraca (conferência) e árvore já provada, todos verdes. Fica pendente só "bateria (espera parecer)", que espera os pareceres.
