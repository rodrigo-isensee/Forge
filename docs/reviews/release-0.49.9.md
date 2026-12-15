---
tipo: review
contrato: 1
pedido: release-0.49.9
branch: melhoria/v049-release-0499b
commit: 80ee33d49eb441bb681aad2eea2014928dc09a3c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-15
---
# Review: release-0.49.9

Etapa E2.1: review da leva da 0.49.9 inteira contra a `main`, num parecer só. Leva: `origin/main..80ee33d4` (80ee33d4 é a junção da marca, PR 1503). Sem suíte local (`R-REVIEW`, PARECER-LE-O-CI); cada item já passou pelos seus portões no próprio PR, e aqui leio a leva como conjunto: o que chega à `main`, as interações entre PRs que tocam o mesmo arquivo de controle e as regras afrouxadas.

- ci: 80ee33d49eb441bb681aad2eea2014928dc09a3c verde

Run 49458892299 (`CI`, push na `develop` no 80ee33d4): `árvore do PR já provada (push na develop)` e `checagem rápida` em success. A árvore do 80ee33d4 é a do head 1a81eea0 do PR 1503 (`git diff --stat` vazio), cujo run 49458454816 (`CI`, pull_request) tem 20 jobs em success e só os 5 do push na `develop` pulados: suíte 10/10, instalação, `mutação (lista das specs)` e `mutação (specs do diff)`, bateria (passos, verificações longas, python 3.14, pareceres) e `bateria`; Catraca 49458761329 e Obsoletas 49458454807 em success. Ainda não há PR com a branch `melhoria/v049-release-0499b` (sai na E3.1).

## Escopo lido
- `git merge-base origin/main 80ee33d4` = ac9fee9e (merge do #1482, anexo da 0.49.8). `git log --first-parent origin/main..80ee33d4`: 21 junções, os 20 PRs da tabela do corpo do PR 1503 mais o próprio #1503.
- `git diff --shortstat origin/main 80ee33d4`: 165 arquivos, +7952 -151; fora de testes, pareceres e fragmentos, 16 arquivos de código e skill (+574 -54), mais `CHANGELOG.md` e os dois manifestos.
- Arquivos de controle por junção (`git diff <merge>^1 <merge>`): `bin/forge-check` (#1447, #1486, #1491), `bin/forge-testes` (#1485, #1487, #1496), `bin/forge-copia` (#1487, #1488), `.github/workflows/ci.yml` (#1447), `.github/workflows/diario.yml` (#1498), `bin/forge-fechar` (#1495), `scripts/promover-homolog.py` (#1481), `bin/forge-abrir-pr` (#1473), `hooks/agentes.py` (#1480), `bin/forge-init` (#1478), `bin/forge_erros.py` (#1470), `bin/forge-ritmo` (#1490), `bin/forge_voltas.py` (#1494), `scripts/jarvis` (#1485).

Ferramentas no 80ee33d4 (citadas, não refeitas à mão):
- `bin/forge-changelog conferir-release`: "ok: changelog.d/ sem fragmentos pendentes", rc=0.
- `scripts/conferir-release.py --base origin/main`: "versão base: 0.49.8 | versão da release: 0.49.9", rc=0.
- `bin/forge-changelog conferir --base origin/main`: "arquivos da fábrica alterados: 81 | versão base: 0.49.8 | versão do PR: 0.49.9", rc=0.
- `git diff --check origin/main 80ee33d4`: limpo.
- `bin/forge-mutante --conferir --base origin/main`: rc=1, só por 22 linhas "id de mutante repetido" em três specs (A1 abaixo); nenhuma falta de trecho.

## Checklist
1. Faz o que a etapa pede: a leva é a da marca (20 PRs, contador 20 de 20, diretriz 34), a versão sobe 0.49.8 -> 0.49.9 nos dois manifestos e `changelog.d/` fica só com o `README.md`. O review da marca (`docs/reviews/v049-release-0499.md`) já conferiu fragmento a fragmento contra a seção `[0.49.9]`.
2. Regras: nada na leva toca `homolog` nem `main` sem o dono (`R-MAIN`); o #1495 trata o passo do CI da promoção sem execução de CI na marca como o `cancelado` que já existia (decide o CI do PR de promoção), sem novo caminho de aceite. O #1447 aperta o agregador `bateria` (`mutacao-lista` e `mutacao` no `needs` e no `success`), e o `checks_ruins` do `forge-check` passa a ler a família de matriz pelo sufixo ` (*)`, exigindo cada perna em pass.
3. Interações no mesmo arquivo: em `bin/forge-check`, #1447 (`checks_ruins`, `JOBS_DO_AGREGADOR`), #1486 (`parecer_publicado_na_volta`, `superado_na_pasta`, uma linha em `linhas_de_entrega` e o texto do `entrega`) e #1491 (`montar_brief`, `gravar_brief`, `cmd_brief_gerar`) mexem em trechos disjuntos. Em `bin/forge-testes`, #1485 e #1487 só acrescentam módulos ao `MAPA` e o #1496 muda `planejar` e `main`: sem sobreposição. Em `bin/forge-copia`, o #1488 usa a `base_de_objetos` do #1487 e extrai dela `cruza_o_sandbox` e `objetos_da_url`, com a mesma conta nos dois lados.
4. Legibilidade e erros: as guardas novas que li (#1486, #1488, #1495, #1496) falham fechado (git ou registro que falha não ancora; base sem `forge.conferida`, com link ou alternates clona sem ela e avisa; caminho pedido que não é arquivo segue na suíte completa).
5. Segurança: o parecer é do `security-engineer` (E2.4); a leitura da base de objetos pelo `--reference-if-able` (#1487, #1488) foi revisada lá nos PRs, citada sem refazer.
7. Testes: cada PR trouxe os seus; a suíte inteira e as specs do diff rodaram no CI do PR 1503 (acima).
9. Commits: Conventional Commits em português, com a etapa em cada junção.

## Regras afrouxadas (tabela do corpo do PR 1503, para o PR da `main`)
Cinco PRs da leva têm o rótulo `afrouxa-regra`, conferidos com `gh pr view` nos 20: #1486, #1447, #1491, #1498 e #1496; nenhum outro. Afrouxamento real só no #1486 e no #1496, os dois relidos no diff.

| PR | Arquivo de controle tocado | Declarado no PR | Afrouxou de fato |
|---|---|---|---|
| #1486 | `bin/forge-check` | sem afrouxamento real (catraca) | **R-REVIEW (parecer preso ao `Revisar-sha:`)**: o `forge-check entrega` passa a aceitar, na volta com o portão retomado sem brief selado novo, o parecer do head ancorado pelo registro do `parecer publicar` (commit da branch, sha256 do texto, veredito não trocado), um caminho de aceite que não existia. A barreira do E50.6 fica (o papel autor da volta segue exigindo a linha `parecer conferido` do Jarvis) |
| #1496 | `bin/forge-testes` | não afrouxa: ferramenta local do autor, por decisão do dono | **R-TETO / R-QA, só a verificação local do autor**: caminho pedido sem mapa deixa de cair na suíte inteira local e roda só o que os outros caminhos acham (zero teste: rc 0), pela decisão do dono de 10/12 18:45. O plano do diff e o CI do PR com a suíte inteira não mudam |
| #1447 | `.github/workflows/ci.yml`, `bin/forge-check` | sem afrouxamento real (catraca) | nenhuma: o agregador `bateria` passa a exigir também `success` dos jobs `mutacao-lista` e `mutacao` (aperta) |
| #1491 | `bin/forge-check`, `tests/catraca.py` | sem afrouxamento real (catraca) | nenhuma: cache das conferidas por conteúdo do pedido, com o K-166 reconferido no `--gravar`; a catraca passa a proteger `bin/forge_check_*` (aperta) |
| #1498 | `.github/workflows/diario.yml` | não afrouxa regra protegida | nenhuma: a spec lenta passa a falhar nomeada (`timeout 900`) em vez de sair `cancelled`; o `diario.yml` não é check exigido |

Conferência no diff: o #1486 acrescenta `parecer_publicado_na_volta` e `superado_na_pasta` e liga o novo caminho por `ancorado = ancorado or ...` em `linhas_de_entrega`; o selo exige `commit:` em `trabalho_da_branch`, o contexto do tipo e o sha256 do texto normalizado no registro de publicados, recusa o superado na pasta, o frontmatter mudado por CR e o veredito trocado, e o papel autor da volta só passa com o parecer trazido. O #1496 só ativa a lista `sem_mapa` quando há caminho pedido (`planejar(pedidos, sem_mapa=...)`); o plano do diff (`planejar(caminhos)`) segue sem ela, e o módulo de teste apagado e o caminho que não é arquivo seguem na suíte completa. As duas leituras batem com a tabela.

## Achados
- A1 (recomendado) tests/mutantes/v049-brief-gerar-cache.json:37 · Spec do #1491 repete 5 ids de mutante (do 4.º ao 8.º) de outras specs do pedido v049 (v049-brief-cache-modulo.json, v049-ci-validate-pino.json); `forge-mutante --conferir --base origin/main` sai rc=1 e a rodada do pedido recusa. Renomear os ids; o CI roda spec a spec e não pega.

## Parecer
Aprovado no 80ee33d4. A leva chega à `main` coerente: os PRs que dividem arquivo de controle mexem em trechos disjuntos ou se apoiam um no outro de forma declarada (#1488 sobre o #1487), as guardas novas falham fechado e a tabela das regras afrouxadas, conferida contra os rótulos e os diffs, nomeia os dois afrouxamentos reais (#1486 em `R-REVIEW` e #1496 na verificação local do autor) para o PR `homolog` -> `main` (E3.1). O A1 é de ferramenta interna, sem efeito nos projetos nem no CI: recomendado, vira cartão depois do merge (`R-REVIEW`). As outras repetições que o `--conferir` mostra (4 ids em `tests/mutantes/v046-ci-lote-e1.json` contra `v046-pr-hook-prazo.json`, 2 em `v0479-meta85-forge-check-7.json` contra `v0478-ae1-onde-5.json`) já estavam na `main` e só aparecem porque as specs foram tocadas na leva; a mesma classe de erro foi corrigida durante o #1447 (a8be3edf) e voltou no #1491.
