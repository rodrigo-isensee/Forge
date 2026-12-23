---
tipo: qa
contrato: 1
pedido: release-0.50.5
branch: melhoria/release-0.50.5
commit: 0945e1b581b4ac88f29c022cc7e3df5a874431bc
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 2
bugs_baixos: 0
data: 2026-12-22
---
# QA: release-0.50.5 (PR 1667, marca da 0.50.5, E2.8)

Só o delta `8e91fd51..0945e1b5`: o merge do PR 1668 (VD-3 em `bin/forge-check`, testes e mutantes) e o fragmento anexado ao `CHANGELOG.md`. O resto do parecer anterior segue valendo, menos a linha do #1641 e o A1.

Aprovado: o A1 fechou no arranjo que medi. Fica aberta outra porta da mesma guarda, o A3, que o parecer de segurança (A4, E2.10) apontou e eu reproduzi com sonda própria. É bloqueio perdido contra a 0.50.4, mas está numa linha que o delta não mudou: aqui vira recomendado (G1.2, `R-REVIEW`). O `forge-check parecer publicar` recusou a versão em que ele barrava. A aprovação não declara a versão livre do A3.

- ci: 0945e1b581b4ac88f29c022cc7e3df5a874431bc verde

No `commit:`, o run 51216639846 passou (suíte partes 1 a 10, teto de pulados, bateria, instalação, mutação) e a catraca do run 51216639983 também. O run 51216639125 da catraca falhou: a conferência com "há 1 rodada(s) mais nova(s)" e o agregador dela em seguida; o brief o isenta.

Afrouxamento real: sim (#1641, pelo A3; o #1668 devolve o bloqueio do A1 e não cobre este). `docs/regras/` e `tests/config.json` não mudam na leva.

| PR com rótulo `afrouxa-regra` | O que muda | Regra afrouxada |
|---|---|---|
| 1635 | `forge-check pr` e `parecer`: documento do contrato no estrito e slug como pedido | nenhuma |
| 1641 | VD-3 procura a prova onde o doutor a grava, em mais de um cache | VD-3: um cache com conteúdo que levanta erro derruba a prova dos outros (A3) |
| 1650 | hook conformidade: custo de CPU com heredocs | nenhuma |
| 1652 | release publica a marca sem-guarda | nenhuma |
| 1659 | cache de versão de outro plugin passa de silêncio a aviso | nenhuma |
| 1661 | prova de sessão em curso, sem chamador | nenhuma |
| 1668 | VD-3 soma o cache da primeira pasta com o marcador e trata o cache que não abre | nenhuma: devolve o bloqueio do A1; incompleto (A3) |

A tabela do PR 1667 diz que o #1641 só afrouxava pelo caso que o #1668 devolve; com o A3, precisa de correção.

## Achados

- A2 (recomendado) templates/projeto/.claude/settings.json:38 · projeto novo na 0.50.5 nasce sem versao-nova e abertura no denyWrite e a migração não o alcança; pendência já com o dono, declarada no corpo do PR.
- A3 (recomendado) bin/forge-check:13643 · (negocio) com atraso provado, um segundo cache com versão de 5000 dígitos faz a marca só avisar (JSON fundo: erro interno) onde a 0.50.4 bloqueia: repo de dentro, clone sem marcador e worktree.

## Sobre os achados
- A1 (bloqueante da volta anterior): fechado. Repositório git dentro do projeto sem marcador volta a dar bloqueio.
- A3: severidade média, porque exige um arquivo forjado em `.forge/run/` e não é silencioso. Vai ao dono: aceitar o risco ou consertar (`R-DECISAO`). `versao_em_tupla` roda fora do `try` de `ler_o_cache`, e a recursão do JSON não está entre os erros tratados. O conserto é do dev do Forge, em PR próprio para a `develop`, com teste dos dois conteúdos e mutante. O conserto proposto pela segurança não foi testado por mim.
- Não registrei o A3 em `docs/qa/bugs/` nem em `achados-recorrentes.md`: o brief limita a entrega a este arquivo.
- Os recomendados A1 e A3 do parecer `docs/qa/v049-vd3-repo-aninhado.md` seguem lá; o primeiro (repo sob subpasta marcada sem cache) eu reproduzi, e a 0.50.4 se comporta igual.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E2.8: o A1 fechou no arranjo medido | CT-07 | repo git dentro do projeto | passou |
| E2.8: projeto 0.50.4 atualizado segue bloqueando com atraso provado | CT-08 | raiz, repo de dentro, subpasta, worktree, clone, sem marcador | passou |
| E2.8: idem, com um segundo cache de conteúdo inválido | CT-09 | número enorme, JSON fundo, lixo | falhou (A3) |
| E2.8: o fragmento anexado não deixa pendência | CT-06 | fragmentos, versão | passou |

## Cenários e resultado real
Projeto criado pelo `forge-init` da tag `v0.50.4` no scratchpad, atualizado pelo `forge-upgrade` do `commit:` (rc=0, `.forge/versao` 0.50.5, as duas entradas no fim do `denyWrite`, árvore limpa). Depois, `forge-check pr x` pela CLI das duas versões, com cache `defasado` e `ultima` 0.99.0.

CT-07 e CT-08:

| Onde | 0.50.4 | 0.50.5 |
|---|---|---|
| raiz; repo git dentro sem marcador; subpasta | bloqueia | bloqueia |
| worktree ligada; clone da área; marcador removido | segue | bloqueia |
| marcador ainda em 0.50.4 (raiz e repo de dentro) | bloqueia | bloqueia |
| repo sob subpasta marcada sem cache | segue | segue |

CT-09, atraso provado num cache e conteúdo inválido no outro (o do ponto ou, na worktree, o do projeto):

| Conteúdo | Onde | 0.50.4 | 0.50.5 |
|---|---|---|---|
| `ultima` com 5000 dígitos | repo de dentro, clone sem marcador, worktree | bloqueia | avisa |
| 200000 colchetes abertos | repo de dentro, clone sem marcador, worktree | bloqueia | erro interno |
| texto que não é JSON | repo de dentro, clone sem marcador, worktree | bloqueia | bloqueia |

Na raiz, com um cache só e inválido, as duas versões se comportam igual (aviso; no JSON fundo, erro interno).

Testes à mão: `tests.test_vd3_sem_marca tests.test_migracao_0_50_5 tests.test_changelog`: 168 testes, OK (passam com o A3: o arranjo não tem teste). `scripts/conferir-release.py --base origin/main`: release 0.50.5, sem fragmentos pendentes.

## O que não rodou
- Mutantes: `forge-mutante tests/mutantes/v049-vd3-repo-aninhado.json` recusado pelo semáforo da máquina em todas as tentativas (load1/nproc 1.00, teto 0.75): nada executado. As outras três specs não têm resultado aqui. `bin/`, `hooks/` e `tests/` são iguais aos de `ea38145f`, onde o parecer do #1668 registra 31 mutantes mortos no CI.
- `forge-mutante --cobertura --base 8e91fd51`: linhas 2925, 13622, 13626 e 13633 com mutante declarado.
- Vermelho antes do verde: a marca não escreve teste; o dos testes do #1668 está no parecer dele.
- Python 3.12: as sondas rodaram em 3.14; o 3.12 é o do CI.
- Suíte inteira: lida no CI.

Janela de carga (`cpu.stat` do cgroup; `cpu.pressure` não existe), do começo ao fim das tentativas de mutante: `usage_usec` 79197915688 para 81928198720, `nr_throttled` 182343 para 189169, `throttled_usec` 43911078844 para 46905113882.
