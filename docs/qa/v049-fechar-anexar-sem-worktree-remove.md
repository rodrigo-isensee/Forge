---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-anexar-sem-worktree-remove
commit: 4e2b6afd0723e0c8067eccc55023f6887a8b54cf
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-20
---
# QA: v049 FECHAR-ANEXAR-SEM-WORKTREE-REMOVE (PR 1624, E1.3107)

- ci: 4e2b6afd0723e0c8067eccc55023f6887a8b54cf verde
Lido do `gh pr checks 1624` no head: suíte 10/10 (python 3.12), instalação 3.14, 4 specs de mutação do diff, teto de pulados, verificações longas, passos e pareceres, todos verdes. `bateria (suíte verde, falta parecer)` passa; `bateria`/`catraca` aguardam o parecer, como previsto.

## Escopo e obrigações
Sem CA de UX (pedido de defeito de fábrica). As obrigações vêm do escopo do pedido (E1.3107): (O1) o `forge-fechar --corte` não chama mais `git worktree remove`/`add` na marca nem no anexar; (O2) teste que falha na base; (O3) ataques antes do código: o que a pasta pode apagar, cópia que falha no meio, hook de envio (R-VERIFY); (O4) spec de mutação nova, um mutante por linha de guarda.

Afrouxamento real: há, só no hook de envio (R-VERIFY). O diff não toca `tests/config.json`, invariantes nem regra com ID, e as specs antigas (M11, M16, M32) foram reapontadas sem perda de guarda. Mas a cópia nova é um `git init` que só leva o `core.hooksPath` escrito literalmente na config local: o hook ativo em `.git/hooks` (sem `core.hooksPath`) ou por `include.path` deixa de rodar no push da marca, e rodava com a worktree, que dividia o diretório comum. Reproduzi à mão: repositório com `pre-push` em `.git/hooks` imprime `HOOK-RODOU` no push dele e nada no push da cópia criada como em `copia_da_marca`. O teste do PR só cobre o caso do `core.hooksPath` literal. Concordo com o A1 da segurança.

## Achados

- A1 (bloqueante) bin/forge-fechar:2052 · R-VERIFY: a cópia só leva o core.hooksPath literal da config local; pre-push em .git/hooks ou hooksPath por include.path não roda no push da marca (rodava com a worktree). Reproduzido por QA. Levar o valor efetivo da config e do hooks/, e testar os dois casos.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O1 marca sem worktree, copia some | `test_marca_gravada_sem_worktree_e_a_copia_some` | git que recusa todo `git worktree`; pasta `marca` removida; HEAD do repositório intacto | passou (head); cai na base |
| O1 anexar sem worktree | `test_anexar_sem_worktree_e_a_copia_some` | idem, fragmento tardio entra na seção | passou; cai na base |
| O1 sem pasta temporária | `test_sem_pasta_temporaria_para` | `mktemp -d` falho para com `die` nos dois passos, sem marca no origin | passou; cai na base |
| O3 init falho | `test_init_que_falha_nao_mexe_no_repositorio` | pasta temporária dentro do repositório; config/checkout não caem nele | passou; guarda nova, passa na base (mutantes M1 a M3 a travam) |
| O3 config falho | `test_config_que_falha_nao_envia` | identidade/hook não copiados: nada é enviado | passou; guarda nova, passa na base (mutantes M4 e M5) |
| O3 R-VERIFY hook | no primeiro teste (gancho `pre-push` registra `refs/heads/<marca>`, autor local) | hook de envio roda na cópia | passou só para `core.hooksPath` literal; falha para `.git/hooks` e `include.path` (A1, sem teste no PR) |
| O4 mutantes | specs `v049-fechar-marca-sem-worktree.json` e `-2.json` | uma por linha de guarda | 10 de 10 morreram |

## Cenários e resultado real
Vermelho antes do verde, `bin/forge-testes --vermelho 81c7175cd1637fea9544efa326497e08482b58cd --modulos test_fechar_marca_sem_worktree`:

```
vermelho: base=81c7175cd163 head=4e2b6afd0723 módulos=test_fechar_marca_sem_worktree (restrito por --modulos)
revertidos à base: bin/forge-fechar, changelog.d/v049-fechar-anexar-sem-worktree-remove.md
... test_anexar_sem_worktree_e_a_copia_some · H=ok · B=falha · prova (asserção)
... test_config_que_falha_nao_envia · H=ok · B=ok · não prova (passa na base)
... test_init_que_falha_nao_mexe_no_repositorio · H=ok · B=ok · não prova (passa na base)
... test_marca_gravada_sem_worktree_e_a_copia_some · H=ok · B=falha · prova (asserção)
... test_sem_pasta_temporaria_para · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=2; prova (asserção)=3
```
Os dois que passam na base são guardas do código novo (a base não tinha `copia_da_marca`); cada um está preso por mutante que o derruba.

Cobertura do diff, `bin/forge-mutante --cobertura --base 81c7175cd1637fea9544efa326497e08482b58cd`: todas as linhas de guarda mudadas (2047, 2048, 2050, 2053, 2068, 2069, 2076, 2199, 2201, 2207) saem `coberta`; sem linha sem mutante. A linha 2052 (a leitura da config local) tem mutantes, mas nenhum cobre o hook em `.git/hooks`: é o buraco do A1.

Mutação, `bin/forge-mutante` nas duas specs novas (semáforo local indisponível no sandbox, máquina com folga: seguiu):
```
forge-mutante: pedido=v049-fechar-marca-sem-worktree rev=4e2b6afd0723 ...
M1 · morreu · bin/forge-fechar:2047
M2 · morreu · bin/forge-fechar:2048
M3 · morreu · bin/forge-fechar:2050
M4 · morreu · bin/forge-fechar:2053
M5 · morreu · bin/forge-fechar:2053
M6 · morreu · bin/forge-fechar:2068
M7 · morreu · bin/forge-fechar:2199
M8 · morreu · bin/forge-fechar:2076
M9 · morreu · bin/forge-fechar:2207
M10 · morreu · bin/forge-fechar:2201
```
Spec editada `v0481-corte-completo-2.json`: M9 a M16 todos `morreu` (M11 em 2069, M16 em 2076). A `v0480-d4-corte-contador-4.json` (M32) passou no job de CI `mutação (specs do diff)` do mesmo sha.

Leitura do código: `copia_da_marca` para no `return 1` antes de `config`/`checkout` se `init`, alternates, `remote add` ou `fetch` falham; `rm -rf -- "$tmp/marca"` só apaga dentro do `mktemp -d` e não atravessa os alternates. Não restam chamadas `git worktree` em `bin/forge-fechar`.

Limites declarados no PR: corte real contra o GitHub (R-CUSTO) e config local além de nome, e-mail e `core.hooksPath` (assinatura de commit); este último limite é o que o A1 mostra ser maior do que o PR declara.

Janela de carga (cgroup, `cpu.stat`; sem `cpu.pressure`): início 17:2x UTC usage 83507180931 us, throttled 51285605394 us; fim 17:43 usage 83806441852 us, throttled 51287291744 us (delta de throttled 1,7 s em cerca de 300 s de CPU: sem estrangulamento relevante). Testes pesados rodados um por vez.
