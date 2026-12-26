---
tipo: qa
contrato: 1
pedido: release-0.50.8
branch: melhoria/release-0.50.8
commit: 087f5a47435f5d1d1606ec68f4440d272d2dae3f
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-26
---
# QA: release-0.50.8 (leva contra a main)

**Aprovado. O A1 está fechado.** A entrada do #1785 no CHANGELOG e a linha dele no corpo do PR 1814 agora dizem o que o projeto recebe: o `forge-init` sabe escolher o comando pelo lockfile, mas o comando ainda não aparece em projeto nenhum, até o dono aplicar o patch no modelo. Nesta volta mudou só uma linha de texto; os ensaios de `60e9574f87da562cc9ce6bbffd1feefb722b6901` seguem valendo e não foram repetidos.

afrouxamento real: não

- ci: 087f5a47435f5d1d1606ec68f4440d272d2dae3f verde

Run 51943243122 do head revisado: no `gh pr checks 1814`, 23 jobs verdes, 5 pulados (os de push na develop e a cobertura informativa) e pendente só o `bateria (espera parecer)`.

## Achados
- A2 (recomendado) docs/propostas/k152-pre-push.md:1 · o patch do modelo, que só o dono aplica, segue pendente; sem ele, a escolha do comando pelo lockfile (#1785) não tem efeito em projeto nenhum. O CHANGELOG e o corpo do PR 1814 já declaram isso.

## Delta desta volta
`forge-check parecer delta` lista `60e9574f87da562cc9ce6bbffd1feefb722b6901..087f5a47435f5d1d1606ec68f4440d272d2dae3f` e, no domínio, só o `CHANGELOG.md` (uma linha).

| Conferência | Resultado |
|---|---|
| `CHANGELOG.md:21`: diz que o `forge-init` escolhe pelo lockfile e que o comando ainda não aparece no projeto, citando o patch | passou |
| O patch citado existe (`docs/propostas/k152-pre-push.md`) e o modelo `templates/projeto/.githooks/pre-push.local` segue sem o comando de instalar (contagem 0), como o texto diz | passou |
| Corpo do PR 1814, "Para quem atualiza": mesma ressalva, e vale para projeto iniciado a partir da versão que levar o patch | passou |
| Corpo do PR 1814, "Regras afrouxadas na versão": o #1785 aparece como "ainda sem efeito nos projetos" | passou |
| A promessa antiga ("grava no pre-push.local o comando") saiu do `CHANGELOG.md` e de `changelog.d/` | passou |
| `scripts/conferir-release.py --base origin/main`: base 0.50.7, release 0.50.8, sem fragmento pendente; `forge-check docs --base develop`: ok | passou |

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E2.2-1: a leva contra a main, os 21 PRs juntos | CT-01 | dois PRs no mesmo arquivo | passou (volta anterior) |
| E2.2-2: a seção 0.50.8 diz só o que foi entregue | CT-02, CT-11 | promessa sem efeito no projeto | passou (A1 fechado) |
| E2.2-3: projeto novo | CT-03 | lockfile do npm | passou (volta anterior) |
| E2.2-4: atualização da 0.50.7 | CT-04, CT-05 | filtro do git, só a data mudada | passou (volta anterior) |
| E2.2-5: a volta | CT-06 a CT-08 | mesclada ou não, escondido, esparso | passou (volta anterior) |
| E2.2-6: falta algo para quem atualiza | CT-09, CT-11 | notas publicadas | passou |
| Regras afrouxadas declaradas | CT-10 | contra a main | passou (volta anterior) |

## Cenários e resultado real
CT-01 a CT-10 rodaram em `60e9574f87da562cc9ce6bbffd1feefb722b6901`, em repositórios, `HOME` e Forge publicado descartáveis, com dublês para a recusa dentro do Claude, o terminal e o comando `claude`. Resumo:

- CT-01 e CT-02: a marca traz só versões, `CHANGELOG.md`, `changelog.d/` e a spec de mutante; nenhuma entrada perdida ou repetida.
- CT-03 a CT-05: projeto novo, atualização da 0.50.7 (com e sem filtro do git) e recusa quando só a data mudou.
- CT-06 a CT-08: volta mesclada ou não, com arquivo escondido, checkout esparso e filtro.
- CT-09: sem migração.
- CT-10: `tests/catraca.py --modo regras --base b189aec35` saiu 0, com os 18 testes de valor esperado trocado da tabela do corpo.
- CT-11 (esta volta): as conferências de texto da tabela "Delta desta volta".

## Regras afrouxadas na versão (contra a main)
Nenhuma regra protegida afrouxada. Mudam o que uma ferramenta aceita:

| PR | O que passa a ser aceito | afrouxamento real | Conferido por |
|---|---|---|---|
| #1808 | na volta, arquivo com filtro igual ao objeto guardado e filtro posto depois do commit | não | diff; CT-06, CT-08 (no mesmo PR, a data mudada passa a ser recusada) |
| #1784 | a volta conclui com checkout esparso, registrando menos | não | diff; CT-07 |
| #1790 | o laço de espera sai quando só falta parecer ou rótulo, sem dar aprovado | não | corpo, parecer de review da leva |

Os demais apertam ou mudam só texto.

## Mutação e testes
- Nenhum teste nem código novo nesta volta.
- `tests/mutantes/release-0.50.8.json` (`bin/forge-voltar-versao:150`): o job `mutação (specs do diff)` do run 51943243122 passou no head revisado; a saída com o mutante morto, lida na volta anterior, era do job 160590189660.

## Limites
- Não rodado aqui: suíte e mutação completas (valem as do CI), sessão real do Claude com o plugin trocado, skills e agentes mudados em uso, pasta de `.forge/` fora do cone esparso (coberta pelos testes do CI).
- Nesta volta não apliquei o patch K152 nem rodei o `forge-init` de novo: o código e o modelo não mudaram.
- Os corpos dos PRs de promoção e para a `main` não foram conferidos; esta etapa cobre o do PR 1814.
- O nome com caractere de controle cru na lista da volta já é o A1 dos pareceres de review e de segurança desta leva; não repito como achado meu.
- Acessibilidade: não se aplica (ferramenta de terminal).
