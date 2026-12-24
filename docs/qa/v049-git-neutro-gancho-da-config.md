---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-git-neutro-gancho-da-config
commit: 05faae2918e56fdd0838e5cbc9b6820415060e1d
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-24
---
# QA: v049-git-neutro-gancho-da-config (PR 1725, E1.3916)

Aprovado. No uso comum o resultado é o mesmo da base. A recusa nova, de cópia com submódulo preenchido, é intencional e está no changelog. Dois recomendados.

- ci: 05faae2918e56fdd0838e5cbc9b6820415060e1d verde

Fora dessa linha ficam a catraca, que espera o rótulo do dono, e a bateria, que espera os pareceres.

afrouxamento real: não. Nenhuma regra, guarda ou asserção existente saiu. Os pulos vão de 41 para 43 por um único teste novo com `skipUnless`, pulado só em git anterior ao 2.54; a catraca conta o decorador duas vezes. O pulo é legítimo: as opções montadas são conferidas em qualquer git pelos outros casos, e a isca viva depende da versão.

## Achados
- A1 (recomendado) bin/forge-check:13363 · (negocio) A recusa por submódulo usa o termo "worktree" sem dar o comando, e sugere esvaziar a pasta mesmo quando a causa é o índice ilegível. Para quem não programa, falta o passo a seguir.
- A2 (recomendado) bin/forge-check:13361 · (negocio) Projeto cujas provas de comando precisam do conteúdo de um submódulo não passa na conferência da entrega: preenchido é recusado, vazio não tem o conteúdo.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.3619: gancho da config não roda | `GanchoDaConfig` | nome fora do UTF-8, `include`, config ilegível | passou |
| E1.3658: submódulo não é aberto e a cópia é recusada | `RepositorioAninhado` | pasta vazia, ausente, ilegível, índice ilegível | passou |
| E1.3665: `docs` e `forge-patch` | `RepositorioAninhado`, `CopiaDoForgePatch` | tempo esgotado, índice ilegível | passou |
| E1.3682: leituras entre commits | `DiffEntreCommits` | mostra só a troca de commit | passou |
| Uso normal preservado | sonda em repositório descartável, base e head | repo comum, worktree, clone | passou |

## Cenários e resultado real
Mesma sonda na base e no head, git 2.53:

| Cenário | Base | Head |
|---|---|---|
| repositório comum, limpo | aceito | aceito |
| worktree, limpa e suja | aceita e recusada | aceita e recusada |
| clone sem `git submodule update` | aceito | aceito |
| worktree de repositório com submódulo | aceita | aceita |
| depois de `git submodule deinit` | aceito | aceito |
| submódulo preenchido e limpo | aceito | recusado, com o nome do submódulo |
| `ignore = all` e commit novo no submódulo | aceito | recusado como mudança fora do commit |

A última linha também muda o comportamento: a opção do comando vence o `ignore` do `.gitmodules`, e a troca de commit passa a aparecer. É mais estrito e não bloqueia o uso comum.

Git antigo: as opções novas do `status` e do `diff` já existiam muito antes do 2.54, e a chave de gancho zerada não tem efeito onde o git não a lê.

## Provas
- Local, git 2.53: `tests.test_forge_patch` e `tests.test_git_neutro`, 76 testes, OK, 1 pulado (a isca viva).
- Vermelho antes do verde, `bin/forge-testes --vermelho 8eb3ce531f9901ec6368f898427d2dd02829c8f7 --modulos test_git_neutro`:

```
vermelho: base=8eb3ce531f99 head=97d721e9c829 módulos=test_git_neutro (restrito por --modulos)
contagem: não prova (passa na base)=24; prova (API ausente)=3; prova (asserção)=15; pulado=1
```

  Os que passam na base são os casos já existentes e os de comportamento preservado.
- `bin/forge-mutante --cobertura --base 8eb3ce531f9901ec6368f898427d2dd02829c8f7`: só linhas `coberta`, nenhuma condição sem mutante.
- Guardas fora do alcance da cobertura, conferidas no diff contra as quatro specs: a expressão da config, a lista de subcomandos sem leitura, o locale da leitura, a troca para o driver de merge, a opção do `diff` entre commits, os usos da opção de submódulo, o git do `forge-patch` e o tempo esgotado. Todas têm mutante. O diff não muda guarda de shell.
- Mutação: não rodada aqui; no CI do commit revisado, os quatro jobs de `tests/mutantes/v049-git-neutro-gancho-da-config*.json` passaram.
- A isca viva do git 2.54 não foi exercitada aqui; os pareceres de review e de segurança registram a execução no CI, sem pulo.
- Simulação de merge sobre a `develop` atual: sem conflito.
