---
tipo: qa
contrato: 1
pedido: release-0.50.5
branch: melhoria/release-0.50.5
commit: 8e91fd51e247d6f048ca93662f72fda4f8cc83d9
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 1
bugs_baixos: 0
data: 2026-12-22
---
# QA: release-0.50.5 (PR 1667, marca da 0.50.5, E2.2)

Leva: origin/main (`3d635469`) até o commit da marca `8e91fd51`, 29 merges. Cada PR já tem parecer de QA próprio na develop, que não reavaliei; aqui julguei o conjunto: a atualização de um projeto 0.50.4, o projeto novo na 0.50.5, a espera de dependências e a marca.

Este parecer substitui o `aprovado` que publiquei antes no PR 1667 para o mesmo `commit:`. Eu não tinha sondado o A1; o review (E2.1) o apontou e eu o reproduzi.

- ci: 8e91fd51e247d6f048ca93662f72fda4f8cc83d9 verde

`gh pr checks 1667` no `commit:`: verdes a suíte partes 1 a 10, teto de pulados, árvore já provada, bateria (passos, pareceres, python 3.14, verificações longas, suíte verde falta parecer), instalação, mutação (lista e specs do diff), catraca e catraca (conferência); pendente só `bateria (espera parecer)`.

Afrouxamento real: sim (só o #1641, pelo A1). `docs/regras/` e `tests/config.json` não mudam na leva.

| PR com rótulo `afrouxa-regra` | O que muda | Regra afrouxada |
|---|---|---|
| 1635 | `forge-check pr` e `parecer`: documento do contrato no estrito e slug como pedido | nenhuma |
| 1641 | VD-3 procura a prova onde o doutor a grava | VD-3: deixa de bloquear no repositório git dentro do projeto (A1) |
| 1650 | hook conformidade: custo de CPU com heredocs | nenhuma |
| 1652 | release publica a marca sem-guarda | nenhuma (nada lê a marca para liberar) |
| 1659 | cache de versão de outro plugin passa de silêncio a aviso | nenhuma |
| 1661 | prova de sessão em curso, sem chamador | nenhuma |

Os corpos dos seis PRs dizem "sem afrouxamento real (catraca)"; a tabela do PR 1667 precisa corrigir a linha do #1641.

## Achados

- A1 (bloqueante) bin/forge-check:13620 · repo git dentro do projeto, sem `.forge/versao` próprio: com atraso provado no cache do projeto, a 0.50.4 dá `atrasada` e a 0.50.5 dá `ok` calada. A VD-3 só olha `copias_de_estado`, não as pastas acima (#1641).
- A2 (recomendado) templates/projeto/.claude/settings.json:38 · projeto novo na 0.50.5 e `--ligar-sandbox` saem sem versao-nova e abertura no denyWrite; como grava 0.50.5, a migração nunca o alcança. Aplicar o patch do modelo antes da promoção, ou criar outra migração.

## Sobre os achados
- A1: alcance restrito a quem roda o `forge-check` no repositório de dentro (pasta atual ou `--raiz`); na raiz do projeto as duas versões bloqueiam. Severidade alta porque um bloqueio some sem aviso. Dono: autor do #1641 (dev do Forge), em PR próprio para a `develop`, com teste desse arranjo e mutante; depois, só o delta aqui. O review propõe somar a primeira pasta acima com `.forge/versao`; não testei esse conserto.
- A2: o review do PR 1657 já o apontou e o Jarvis decidiu em 22/12 16:26 não prender a marca ao patch. Não é regressão, não bloqueia; vira cartão.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E2.2: a migração 0.50.5 roda num projeto 0.50.4 | CT-01 | sandbox ligado, sem as entradas | passou |
| E2.2: a migração pode rodar duas vezes | CT-02 | entradas já presentes | passou |
| E2.2: a cópia nova não cria `deps-espera` (PR 1665) | CT-03 | lockfile sem modelo, duas cópias | passou |
| E2.2: interação do doutor com o projeto atualizado | CT-04 | árvore git limpa depois dos hooks | passou |
| E2.2: projeto novo na 0.50.5 | CT-05 | denyWrite do modelo | achado A2 |
| E2.2: a marca e a release | CT-06 | fragmentos pendentes, versão, marca sem-guarda | passou |
| E2.2: a atualização não perde bloqueio | CT-07 | repo git dentro do projeto | falhou (A1) |

## Cenários e resultado real
- CT-01: `forge-init` da tag `v0.50.4` (exportada no scratchpad), `git init`, `forge-upgrade` desta cópia: rc=0, commits `migração 0.50.5` e `registra versão 0.50.5` na branch `forge/upgrade-0.50.5`; as duas entradas no fim do `denyWrite`; árvore limpa; o diff toca só `.claude/settings.json` e `.forge/versao`.
- CT-02: segundo `forge-upgrade`: "já está na versão 0.50.5; nada a fazer", rc=0. `migrations/0.50.5/migrar` chamado de novo: "sem mudança em .claude/settings.json", rc=0.
- CT-03: `tests.test_forge_copia_deps` inteiro, com `test_instalar_nao_cria_espera`: OK. No código, `ESPERA_AUTOMATICA = False`.
- CT-04: `hooks/doutor.py` SessionStart e Stop no projeto atualizado: rc=0, `.forge/run/abertura` e `versao-nova` criados, `git status` vazio.
- CT-05: `forge-init` desta cópia: `.forge/versao` 0.50.5 e `denyWrite` sem as duas entradas; `forge-upgrade` diz "nada a fazer"; `forge-upgrade --ligar-sandbox` nele liga o sandbox sem as duas entradas. É o A2.
- CT-06: `scripts/conferir-release.py --base origin/main`: versão base 0.50.4, release 0.50.5, sem fragmentos pendentes. A seção `## [0.50.5]` começa em `### Adicionado`, sem `Guarda: não`, então o `release.yml` não cria a marca sem-guarda nesta versão.
- CT-07: pasta com `.forge/versao`, `git init` nela e em `app/`, cache `versao-nova` com `defasado: true` e `ultima: 0.99.0`; chamada de `comparar_com_o_cache_do_projeto` nas duas cópias do Forge. Saída: 0.50.4 dá `atrasada` na raiz e em `app/`; 0.50.5 dá `atrasada` na raiz e `('ok', '')` em `app/`.

Testes à mão: `tests.test_migracao_0_50_5 tests.test_sandbox_controle tests.test_changelog`: 131 testes, OK, 2 pulados; `tests.test_forge_copia_deps tests.test_vd3_sem_marca tests.test_jarvis_soltar tests.test_versoes_marca_sem_guarda`: 201 testes, OK (passam com o A1: o arranjo do CT-07 não tem teste).

## O que não rodou
- `test_forge_com_o_patch_recusa_find_tar_e_chmod` e `test_modelo_de_projeto_recusa_find_tar_e_chmod_e_o_hook_grava`: pulados (o bwrap não monta aqui); valem como não rodados. A barreira do `denyWrite` não foi provada em sandbox real por este parecer.
- Mutantes: `forge-mutante tests/mutantes/v049-copia-espera-desligada.json` recusado duas vezes pelo semáforo (load1/nproc 1.00, teto 0.75): nada executado. A marca não traz guarda nova; os mutantes de cada PR estão nos pareceres da develop.
- Vermelho antes do verde: não se aplica (a marca não traz teste novo).
- Suíte inteira: não rodada aqui; lida no CI.

Janela de carga (`cpu.stat` do cgroup; `cpu.pressure` não existe): `usage_usec` 35765076646 no começo e 36999870974 no fim da rodada de testes; `nr_throttled` 81128 para 81960 e `throttled_usec` 16383584323 para 16611290907 entre a leitura do meio e a do fim.
