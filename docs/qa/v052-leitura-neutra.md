---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-leitura-neutra
commit: 111dd90d8e8e8bbec81abe02da313e11a5b93728
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 1
data: 2026-12-30
---
# QA: v052, leitura da cópia com pasta comum neutra (PR 2026, E900.1255)

Aprovado, sem bloqueante. Dois defeitos recomendados, reproduzidos em repositórios de teste.

afrouxamento real: não. Nenhum controle atual fica mais fraco: os `status` de `bin/` e `hooks/` que li passam `--ignore-submodules=dirty` e os `diff` sem a opção que conferi comparam dois commits. O A1 muda a resposta do `git()` sem essa opção, caminho que não achei em uso.

- ci: 111dd90d8e8e8bbec81abe02da313e11a5b93728 verde

Lido por `gh pr checks 2026`: suíte (10 partes), instalação, verificações longas, catraca (conferência) e mutação das specs do diff passam; `bateria` e `catraca` esperam parecer e rótulo. Os estados de parecer (`pareceres`, `parecer-seguranca`) não são CI e não entram nesta linha.

## Achados
- A1 (recomendado) bin/forge_git.py:177 · os `core.*` por `-c` chegam ao submódulo no `status` sem `--ignore-submodules`: `core.filemode=false` só no submódulo sai `M sub` (git puro e base: limpo); `core.excludesfile` ou `filemode=false` no projeto de cima escondem mudança do submódulo
- A2 (recomendado) bin/forge_git.py:248 · a correção indicada para reftable falha quando há worktree ligada: `git refs migrate --ref-format=files` responde `migrating repositories with worktrees is not supported yet` (git 2.53.0); a mensagem não diz que antes é preciso removê-las

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 repositório comum e worktree: resposta igual à do git puro ou recusa clara | CT-01, `CopiaComum` | subpasta, sem commit, raso, `--shared`, sparse | passou, com a ressalva do A1 no submódulo |
| CA-2 configuração estranha | CT-02, `ConfigMudadaDepoisDaLeitura` | include, `config.worktree`, `core.*` | passou; diferenças esperadas abaixo |
| CA-3 nu, sha256 e reftable recusam com motivo e sem estrago | CT-03, `RecusasNovas` | pasta `.git`, layout `.bare`, worktree de nu | passou; A2 na correção indicada |
| CA-4 `forge-mutante --trecho` funciona | CT-04 | pasta temporária ainda sem repositório | passou |
| CA-5 nenhum controle mais fraco | CT-05 | chamadores de `status` e `diff` | passou |

## Cenários e resultado real
Sondas: `git()` do head contra `git -C` puro, `HOME` falso, em repositórios descartáveis.

- CT-01, iguais ao git puro: sujo na raiz e em subpasta, `diff`, `merge-tree` com conflito, `packed-refs`, worktree ligada (caminho absoluto e relativo), `--separate-git-dir`, sem commit, raiz e `.git` por link, clone raso, `--shared`, `alternates` relativo, sparse sem cone, sparse-index, fora de repositório, submódulo limpo e sujo.
- CT-02, iguais: `core.autocrlf` (também por `include` e `config.worktree`), `filemode`, `excludesfile`, `quotepath`, `attributesfile`. Diferentes por a config da cópia deixar de valer: `status.showUntrackedFiles=no`, `status.renames=false`, `diff.noprefix`, `core.abbrev`. São esperadas pelo objetivo; a frase do PR de que a cópia comum responde como o git sem proteção é mais larga que o real.
- CT-03: nu, pasta `.git`, raiz do layout `.bare`, sha256 e reftable saem 128 com motivo e `Corrigir:`; `rev-parse` e `log` seguem; os arquivos do repositório nu ficam os mesmos e sha256 e reftable seguem limpos no git puro. Worktree de repositório nu e do layout `.bare` respondem igual.
- Projeto comum que cai na recusa sem querer: quem tem `init.defaultRefFormat=reftable` na config global (todo repositório novo é recusado, reproduzido) ou criou o repositório em sha256. São os casos que o PR declara. `safe.bareRepository=explicit` não recusa a cópia comum.
- `diff` e `merge-tree` entre commits em repositório nu respondiam no git puro e agora saem 128: declarado no PR.
- CT-04: `bin/forge-mutante --conferir --base 8a868fa30419639c5442d002aaf29ddb0b61013c --trecho <patch de uma linha>` terminou com `conferidas: o trecho de cada spec do diff está no lugar`, rc 0.
- Acessibilidade e E2E de tela: não se aplicam.

## Testes e mutação
- `python3 -m unittest tests.test_leitura_neutra` no head: `Ran 27 tests in 4.608s`, `OK`. Os outros módulos e a suíte: só o CI (máquina carregada).
- Mutação: não rodei à mão; vale o CI do sha, check-runs `mutação (specs do diff)` das quatro specs, todos verdes. `forge-mutante --cobertura --base 8a868fa30419639c5442d002aaf29ddb0b61013c`: rc 0, sem linha descoberta.
- O mutante da spec `v048-git-neutro-3.json` declarado equivalente (ambiente sem transporte na rede): aceito, porque `rede_do_usuario` regrava as duas variáveis (`bin/forge_pareceres.py:572`).

Vermelho antes do verde (rodado como root), saída de `bin/forge-testes --vermelho 8a868fa30419639c5442d002aaf29ddb0b61013c --modulos test_leitura_neutra`:

```
vermelho: base=8a868fa30419 head=111dd90d8e8e módulos=test_leitura_neutra (restrito por --modulos)
revertidos à base: bin/forge-check, bin/forge_git.py, changelog.d/v052-leitura-neutra.md, tests/apoio_copia_forge_check.py
contagem: não prova (passa na base)=14; prova (API ausente)=1; prova (asserção)=11; prova (exceção)=1
```

Os 27 passam no head; 13 provam a mudança e os 14 restantes guardam o que já valia.
