---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-git-neutro
commit: 955915b6b086a5f45dd8e0898e5d8702a675fdb8
parecer: reprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-24
---
# QA: v049, forge-fechar confere a cópia (PR 1721), revalidação

Reprovado por um item só, de prova: duas linhas de guarda mudadas em `bin/forge-fechar` não têm mutante declarado. O comportamento do delta (`8c0eb0ad9..955915b6b`) passou no que testei; não achei defeito novo.

Afrouxamento real: não. O delta acrescenta uma recusa (gancho definido na config da cópia) e limita o envio às referências pedidas; a recusa de rede só passou a usar uma função comum, e os ganchos e a config do usuário seguem valendo. Nenhum portão, check ou parecer muda.

## Achados
- A4 (bloqueante) bin/forge-fechar:211 · a recusa de rede (`if copia_define ...`) e o resultado da função (linha 176, `[ -n "$ruim" ]`) mudaram e não têm mutante; `--cobertura` não vê shell. Declarar um para cada em tests/mutantes/.
- A1 (recomendado) bin/forge-fechar:650 · segue aberto: o --dry-run não confere a pasta de ganchos, o gancho na config nem o destino do envio.
- A2 (recomendado) bin/forge-fechar:195 · segue aberto: a recusa da pasta de ganchos não mostra o valor achado nem cobre todos os casos.
- A3 (recomendado) bin/forge-fechar:212 · fechado em parte: a mensagem nova, de gancho, usa `--file <arquivo>` e resolve; a de rede segue com `git config --unset-all <chave>`.

## Critério → teste → resultado
Só o delta; o resto vale do parecer anterior.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Cópia comum e worktree seguem | sonda em repositório de brinquedo | com `.githooks`; chave própria só da worktree | passou: seguem; a worktree com a chave recusa e a principal continua passando |
| Gancho na config da cópia é recusado | `EnvioConferido` e sonda | local, worktree, arquivo incluído, leitura que falha | passou |
| Recusa vem antes de qualquer efeito | sonda com o script inteiro | envio real | passou: rc=1, sem log, sem chamada de `gh` ou `forge-check`, referências iguais, sem o passo 1 |
| A mensagem permite corrigir | sonda seguindo a mensagem | local, worktree, incluído | passou: depois de `git config --file <arquivo> --unset-all <chave>` o commit segue nos três |
| Gancho do usuário segue valendo | `EnvioConferido` | config global | passou |
| Envio leva só o pedido | `ProgramaDaCopia` | ajuste local e global que acrescenta tags | passou |
| Guardas do delta têm mutante | leitura do diff contra `tests/mutantes/` | linhas de shell | reprovado (A4) |

## Cenários e resultado real
- O A4 já valia no head do meu parecer anterior (a decisão da recusa de rede também não tinha mutante): deixei passar por confiar no `--cobertura`.
- CI: `gh pr checks 1721` no head 72239347f (o commit revisado mais os dois pareceres), sem falha; pendente só `bateria (espera parecer)`. No próprio 955915b6b a `catraca` saiu vermelha e passa no head; os demais checks dele passaram ou foram pulados.
- Mutantes declarados: as 7 specs passaram no CI (check `mutação (specs do diff)`). A rodada local não executou: `forge-mutante` recusou por CPU estrangulada no cgroup, e não contornei. Por isso o A4 não traz prova de que os dois mutantes que faltam morreriam.
- Na cópia principal e no meu clone de revisão não há chave de gancho na config: a recusa nova não atinge as cópias em uso.
- `tests.test_fechar_git_neutro`: verde no HEAD e vermelho nas 3 obrigações novas sem o código.

```
vermelho: [1/1] test_fechar_git_neutro H 66.8 s, B 55.7 s; 126 s no total
vermelho: base=8c0eb0ad9fdb head=72239347f19c módulos=test_fechar_git_neutro (restrito por --modulos)
revertidos à base: bin/forge-fechar, changelog.d/v049-fechar-git-neutro.md, docs/qa/v049-fechar-git-neutro.md, docs/reviews/v049-fechar-git-neutro.md, docs/security/v049-fechar-git-neutro.md
tests.test_fechar_git_neutro.EnvioConferido.test_conferencia_que_nao_le_recusa · H=ok · B=falha · prova (asserção)
tests.test_fechar_git_neutro.EnvioConferido.test_gancho_na_config_de_qualquer_escopo_da_copia_e_recusado · H=ok · B=falha · prova (asserção)
tests.test_fechar_git_neutro.ProgramaDaCopia.test_envio_leva_so_as_referencias_pedidas · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=43; prova (asserção)=3
```

## Acessibilidade
Não se aplica: ferramenta de linha de comando; a saída é texto puro.
