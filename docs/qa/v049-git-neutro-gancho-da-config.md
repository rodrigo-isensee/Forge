---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-git-neutro-gancho-da-config
commit: 3c8ede08dbaa7a7de2000e2426d6adce1b3cec62
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-24
---
# QA: v049-git-neutro-gancho-da-config (PR 1725, E1.3941)

Aprovado. Depois da junção da `develop`, o comportamento para quem usa é o que o parecer anterior (`05faae291`) aprovou. Nenhum achado novo; os dois recomendados seguem abertos.

- ci: 3c8ede08dbaa7a7de2000e2426d6adce1b3cec62 verde

Fora dessa linha ficam a catraca, que espera o rótulo do dono, e a bateria, que espera os pareceres.

afrouxamento real: não. A junção não tira regra, guarda nem asserção. Os pulos vão de 41 para 43 por um único teste novo com `skipUnless`, pulado só em git anterior ao 2.54; a catraca conta o decorador duas vezes.

## Achados
- A1 (recomendado) bin/forge-check:13401 · (negocio) A recusa por submódulo usa o termo "worktree" sem dar o comando, e sugere esvaziar a pasta mesmo quando a causa é o índice ilegível. Para quem não programa, falta o passo a seguir.
- A2 (recomendado) bin/forge-check:13399 · (negocio) Projeto cujas provas de comando precisam do conteúdo de um submódulo não passa na conferência da entrega: preenchido é recusado, vazio não tem o conteúdo.

## Delta
- `git patch-id` de `bin/forge-check`, `bin/forge_patch.py`, `tests/` e `changelog.d/` contra a base é o mesmo antes e depois da junção.
- `bin/forge-testes`: contra a `develop`, o PR segue acrescentando só a linha do `forge_patch` no MAPA.
- Da `develop`, o salvamento da área passou a usar as opções comuns do git; `tests.test_area_git_neutro` passa junto com os testes deste PR.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.3619: gancho da config não roda | `GanchoDaConfig` | nome fora do UTF-8, `include`, config ilegível | passou |
| E1.3658: submódulo não é aberto e a cópia é recusada | `RepositorioAninhado` | pasta vazia, ausente, ilegível, índice ilegível | passou |
| E1.3665: `docs` e `forge-patch` | `RepositorioAninhado`, `CopiaDoForgePatch` | tempo esgotado, índice ilegível | passou |
| E1.3682: leituras entre commits | `DiffEntreCommits` | mostra só a troca de commit | passou |
| Uso normal preservado | sonda em repositório descartável, base e head | comum, worktree, clone, submódulo | passou |

## Uso normal
Conferência da worktree da entrega, na `develop` (`9955b7436`) e no head, git 2.53 (anterior ao 2.54):

| Cenário | Base | Head |
|---|---|---|
| repositório comum, limpo | aceito | aceito |
| worktree limpa | aceita | aceita |
| worktree suja | recusada | recusada |
| clone sem `git submodule update` | aceito | aceito |
| submódulo preenchido e limpo | aceito | recusado, com o nome do submódulo |

A última linha é a mudança intencional, já descrita no changelog.

## Pulados na parte que roda `tests.test_git_neutro`
- Pelas anotações: o módulo rodou na parte 10/10 deste commit, verde. As anotações não trazem a contagem de pulados por parte.
- Pelo teto: o job do teto de pulados passou com `teto_pulados` 1, logo há no máximo 1 pulado na soma das dez partes.
- Inferência pelos metadados (tamanho dos artefatos `pulados-doze-K` na API, sem baixar o conteúdo): o da parte 5 tem 240 bytes, os demais 179, e o da parte 10 tem 182, diferença que o rótulo mais longo explica. Isso indica que o único pulado possível está na parte 5 e que a parte 10 tem 0. É inferência por tamanho, não leitura da lista.

## Provas
- Local, git 2.53: `tests.test_git_neutro`, `tests.test_forge_patch` e `tests.test_area_git_neutro`, 82 testes, OK, 1 pulado (a isca viva).
- `bin/forge-mutante --cobertura --base 9955b74368ebd9dfcfbba47e020c43d367f4be76`: só linhas `coberta`.
- Mutação: não rodada aqui; no CI do commit revisado, os quatro jobs das specs do pedido passaram.
- Vermelho antes do verde: não repetido; testes e código do PR são os do parecer anterior (`patch-id` igual).
