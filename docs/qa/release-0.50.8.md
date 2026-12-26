---
tipo: qa
contrato: 1
pedido: release-0.50.8
branch: melhoria/release-0.50.8
commit: 60e9574f87da562cc9ce6bbffd1feefb722b6901
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 0
data: 2026-12-26
---
# QA: release-0.50.8 (leva contra a main)

**Reprovado por uma entrada de texto.** O código passou: projeto novo, atualização da 0.50.7 e volta funcionaram neste head. Mas a seção 0.50.8 do CHANGELOG promete um comportamento do `forge-init` que nenhum projeto recebe (A1), e o corpo do PR 1814 repete a promessa em "Para quem atualiza". O conserto é de texto, sem mudar código.

afrouxamento real: não

- ci: 60e9574f87da562cc9ce6bbffd1feefb722b6901 verde

Run 51940592178 do head revisado: concluído com sucesso, 20 jobs verdes e 5 pulados (os de push na develop).

## Achados
- A1 (bloqueante) CHANGELOG.md:21 · Reproduzido: o forge-init deste head, com package-lock.json, não grava comando de instalar no pre-push.local; o modelo não tem o marcador (patch K152 não aplicado). Reescrever a entrada e a linha do #1785 no corpo do PR 1814.
- A2 (recomendado) docs/propostas/k152-pre-push.md:1 · o patch do modelo, que só o dono aplica, segue pendente; sem ele, a escolha do comando pelo lockfile (#1785) não tem efeito em projeto nenhum.

### A1: passos, esperado e obtido
- **Passos:** pasta nova com `git init`, `package.json` e `package-lock.json`; `bin/forge-init` deste head; abrir `.githooks/pre-push.local`.
- **Esperado, pelo CHANGELOG:** o arquivo grava o comando de instalar do npm.
- **Obtido:** o arquivo não tem a linha `instalar=` nem comando de instalar algum. `grep -c 'instalar\|INSTALAR' templates/projeto/.githooks/pre-push.local` dá 0.
- **Por que os testes passam:** `tests/test_prepush_k152.py` aplica o patch da proposta numa cópia do modelo antes de rodar o `forge-init`.
- **Texto sugerido:** "O `forge-init` passa a escolher pelo lockfile o comando de instalar da stack. Ele ainda não aparece no projeto: falta o dono aplicar no modelo o patch de `docs/propostas/k152-pre-push.md`." No corpo do PR, a mesma ressalva no lugar de "O `pre-push.local` mostra o comando".
- **Dono do conserto:** `tech-lead` (texto da marca).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E2.2-1: a leva contra a main, os 21 PRs juntos | CT-01 | dois PRs no mesmo arquivo | passou |
| E2.2-2: a seção 0.50.8 diz só o que foi entregue | CT-02 | promessa sem efeito no projeto | **falhou (A1)** |
| E2.2-3: projeto novo | CT-03 | lockfile do npm | passou (fora o A1) |
| E2.2-4: atualização da 0.50.7 | CT-04, CT-05 | filtro do git, só a data mudada | passou |
| E2.2-5: a volta | CT-06 a CT-08 | mesclada ou não, escondido, esparso | passou |
| E2.2-6: falta algo para quem atualiza | CT-09 | notas publicadas | ressalva: A1 |
| Regras afrouxadas declaradas | CT-10 | contra a main | passou |

## Cenários e resultado real
Os ensaios rodaram em repositórios, `HOME` e Forge publicado descartáveis, com as tags `v0.50.7` e `v0.50.8` (no head revisado). Como nos testes do repositório, a recusa dentro do Claude, o terminal e o comando `claude` foram trocados por dublês; o resto é o `main` dos comandos.

- CT-01: `git diff --stat 6d5ad1f58 60e9574f8` mostra só versões, `CHANGELOG.md`, `changelog.d/` e a spec de mutante. A junção do #1784 com o #1810 em `bin/forge-voltar-versao` foi exercida nos CT-06 a CT-08.
- CT-02: os fragmentos somam 22 entradas, todas na seção; a 23ª é a nota do limite de 60 s, declarada no corpo. Nenhuma perdida e nenhuma repetida da 0.50.7. A entrada do #1785 não corresponde ao que o projeto recebe (A1).
- CT-03: `forge-init` do head cria o projeto na 0.50.8, e o `forge-upgrade` sai 0 em seguida.
- CT-04: projeto criado pela 0.50.7, `forge atualizar --sim` da 0.50.7: saída 0, ponto de retorno e marca criados, plugin trocado para `v0.50.8` pelo dublê, branch `forge/upgrade-0.50.8`, árvore limpa. Igual com filtro `required` do git.
- CT-05: no head, projeto com filtro e só a data mudada: `forge-upgrade` sai 2 e `forge atualizar` sai 1, ambos mandando rodar `git status`, sem sugerir desfazer.
- CT-06: volta da 0.50.8 sem mesclar (com e sem filtro): saída 0, branch `develop`, versão 0.50.7, árvore limpa. Mesclada (com e sem filtro): saída 0, branch `forge/voltar-0.50.8`, árvore limpa.
- CT-07: volta com `.forge/config.json` em `skip-worktree` e alterado: o arquivo fica como estava e é listado. Com checkout esparso (`.forge` no cone): saída 0.
- CT-08: volta com filtro e só a data mudada: recusa (1), com a mensagem "Salve ou desfaça"; depois de `git status`, sai 0. É o que o corpo descreve.
- CT-09: sem migração: a atualização só muda `.forge/versao`.
- CT-10: `tests/catraca.py --modo regras --base b189aec35` sai 0; aponta 18 testes com valor esperado trocado, os mesmos grupos da tabela do corpo. `hooks/`, `.github/`, `.githooks/`, `docs/regras/`, `tests/config.json` e `templates/` não mudam.

## Regras afrouxadas na versão (contra a main)
Nenhuma regra protegida afrouxada. Mudam o que uma ferramenta aceita:

| PR | O que passa a ser aceito | afrouxamento real | Conferido por |
|---|---|---|---|
| #1808 | na volta, arquivo com filtro igual ao objeto guardado e filtro posto depois do commit | não | diff; CT-06, CT-08 (no mesmo PR, a data mudada passa a ser recusada) |
| #1784 | a volta conclui com checkout esparso, registrando menos | não | diff; CT-07 |
| #1790 | o laço de espera sai quando só falta parecer ou rótulo, sem dar aprovado | não | corpo, parecer de review da leva |

Os demais apertam ou mudam só texto.

## Mutação e testes
- Nenhum teste novo na marca; o mutante `bin/forge-voltar-versao:150` usa teste que já existia.
- `bin/forge-mutante` local: três tentativas sem execução (CPU estrangulada no cgroup). Saída do job de mutação do CI no head revisado (job 160590189660):

```
base=6d5ad1f587a8bd61a0df55a56929cb14d860bcd3 mb=6d5ad1f587a8bd61a0df55a56929cb14d860bcd3 rev=cd154f8bc5116e83cad001d862a57c236590ae7a
forge-mutante: pedido=release-0.50.8 rev=cd154f8bc511 spec=863ddcd077d661caf75494eb11cdbc5613f6eceba661f00c6459124e25962708
M1 · morreu · bin/forge-voltar-versao:150
```

- `scripts/conferir-release.py --base origin/main`: base 0.50.7, release 0.50.8, sem fragmento pendente. `forge-check docs --base develop`: ok.

## Limites
- Não rodado aqui: suíte e mutação completas (valem as do CI), sessão real do Claude com o plugin trocado, skills e agentes mudados em uso, pasta de `.forge/` fora do cone esparso (coberta pelos testes do CI).
- O nome com caractere de controle cru na lista da volta já é o A1 dos pareceres de review e de segurança desta leva; não repito como achado meu.
- Acessibilidade: não se aplica (ferramenta de terminal).
