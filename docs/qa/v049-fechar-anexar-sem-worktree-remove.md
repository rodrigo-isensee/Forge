---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-anexar-sem-worktree-remove
commit: 46775b105c2cdcc1d4fc9c9267a1ba4885374424
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-20
---
# QA: v049 FECHAR-ANEXAR-SEM-WORKTREE-REMOVE (PR 1624, E1.3117), volta

- ci: 46775b105c2cdcc1d4fc9c9267a1ba4885374424 verde
Lido do `gh pr checks 1624`: run 50680600625 (headSha 46775b10, concluído com sucesso): suíte 10/10 (python 3.12), instalação 3.14, bateria (python 3.14, passos, pareceres, verificações longas, suíte verde), teto de pulados, as 4 specs de mutação do diff e a lista das specs, todos verdes. `bateria (espera parecer)` aguarda este parecer; `catraca` e `catraca (conferência)` passam.

## Escopo da volta
`forge-check parecer delta` (4e2b6afd..46775b10): `bin/forge-fechar`, o fragmento de changelog, as duas specs de mutação e `tests/test_fechar_marca_sem_worktree.py`. Só isso foi testado. O parecer anterior (reprovado, A1) está no histórico do git.

Afrouxamento real: não há. O diff não toca `tests/config.json`, invariantes nem regra com ID. O A1 (R-VERIFY) era a única perda de guarda, o hook de envio que a worktree dividia e a cópia nova deixava de rodar; a correção devolve o hook nos três caminhos (hooksPath local com includes, global ou do sistema, e o `hooks/` do diretório comum quando nenhum existe).

## A1 da rodada anterior: resolvido
`copia_da_marca` agora lê o `core.hooksPath` local com `--includes` (caso `include.path`), preserva o global/do sistema (não o sobrepõe) e, sem nenhum, aponta a cópia ao `$comum/hooks` (caso `.git/hooks`). A falha ao gravar esse caminho para sem enviar (`|| return 1`).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1: pre-push em `.git/hooks`, sem hooksPath | `test_gancho_em_git_hooks_sem_hooks_path_roda_na_marca` | hooks/ do diretório comum levado à cópia | passou; cai na base |
| A1: hooksPath por `include.path` | `test_hooks_path_por_include_roda_na_marca` | include da config local | passou; cai na base |
| A1: falha ao gravar o hooksPath comum | `test_hooks_path_do_diretorio_comum_que_falha_nao_envia` | cópia incompleta não envia | passou; cai na base |
| A1: hooksPath global vale | `test_hooks_path_global_vale_na_marca` | o hooks/ comum não sobrepõe o global | passou; passa na base (guarda da correção, travada pelo mutante M10) |
| O1 a O4 do parecer anterior | os testes já listados (marca, anexar, sem pasta, init e config falhos) | sem worktree, cópia some, nada enviado em falha | passaram no head; o CI do head confirma |

## Cenários e resultado real
Vermelho antes do verde, `bin/forge-testes --vermelho 4e2b6afd0723e0c8067eccc55023f6887a8b54cf --modulos test_fechar_marca_sem_worktree` (a base é o head do parecer anterior, que tem o código sem a correção):

```
vermelho: base=4e2b6afd0723 head=46775b105c2c módulos=test_fechar_marca_sem_worktree (restrito por --modulos)
revertidos à base: bin/forge-fechar, changelog.d/v049-fechar-anexar-sem-worktree-remove.md, docs/qa/..., docs/reviews/..., docs/security/...
mantidos no HEAD: tests/mutantes/v049-fechar-marca-sem-worktree-2.json, tests/mutantes/v049-fechar-marca-sem-worktree.json, tests/test_fechar_marca_sem_worktree.py
... test_gancho_em_git_hooks_sem_hooks_path_roda_na_marca · H=ok · B=falha · prova (asserção)
... test_hooks_path_do_diretorio_comum_que_falha_nao_envia · H=ok · B=falha · prova (asserção)
... test_hooks_path_por_include_roda_na_marca · H=ok · B=falha · prova (asserção)
... test_hooks_path_global_vale_na_marca · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=6; prova (asserção)=3
```
Dos 4 testes novos, 3 falham na base. O de hooksPath global passa na base porque o global já vale na cópia por herança da config; ele guarda a correção contra uma regressão (o `ganchos` do diretório comum por cima do global), e o mutante M10 o derruba. Os outros 5 que passam na base são testes antigos.

Cobertura do diff, `bin/forge-mutante --cobertura --base 4e2b6afd0723e0c8067eccc55023f6887a8b54cf`:
```
base=4e2b6afd0723 mb=4e2b6afd0723 rev=46775b105c2c
texto sem mutante · bin/forge-fechar:2048 · local comum url chave valor escopo ganchos
coberta · bin/forge-fechar:2056 · v049-fechar-marca-sem-worktree-2.json:M10
coberta · bin/forge-fechar:2060 · v049-fechar-marca-sem-worktree-2.json:M11
coberta · bin/forge-fechar:2060 · v049-fechar-marca-sem-worktree-2.json:M12
coberta · bin/forge-fechar:2059 · v049-fechar-marca-sem-worktree.json:M4, M5, M8
```
A linha 2048 é a declaração `local`, sem guarda: sem mutante aceitável.

Mutação: o `forge-mutante` local recusa pela carga (`load1/nproc 1.00, teto 0.75; nada foi executado`), como o brief previa. Vale a mutação do CI no head: os jobs `mutação (specs do diff)` das specs `v049-fechar-marca-sem-worktree.json` e `-2.json` do run 50680600625 (headSha 46775b10) passaram, junto com `v0480-d4-corte-contador-4.json` e `v0481-corte-completo-2.json`. O log do job não pude baixar do sandbox (host do blob negado), então vale o check-run verde, sem a lista por mutante (M4, M5, M8, M10, M11, M12 são os novos ou alterados).

Leitura do código: a condição `A && B || C` solta foi trocada por `if` no segundo commit (46775b10); o `for escopo in --global --system` deixa `ganchos=""` se algum escopo define o hooksPath, e o `elif` só grava o hooks/ comum quando `ganchos` não está vazio.

Janela de carga: o teste foi rodado um por vez (28 s de vermelho); sem rodada longa, carga sem relevância para o veredito.
