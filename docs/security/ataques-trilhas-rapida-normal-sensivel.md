# Ataques antes do código: trilhas rápida, normal e sensível (v049 E1.2581, desenho E1.2574, opção O1)

Documento de ataques antes do código, sem frontmatter (não é parecer de um commit; o parecer da construção vem depois, sobre o head de P1 e P2). Etapa **E1.2581** do pedido v049, pelo `forge:security-engineer`, branch `melhoria/v049-trilhas-rapida-normal-sensivel`.

- **Desenho atacado:** `docs/arquitetura/trilhas-rapida-normal-sensivel.md`, lido na cópia do `software-architect`, ainda fora do git, sha256 `2502caf265cc05dd053ae1ddf6b7b7cf110c00df787eb9f421b222ae724174b1` (169 linhas). As citações `desenho:N` são linhas desse arquivo.
- **Código lido:** develop `950a9a1a1d215f0d052a11a9a035c3737c1b9b4f` (descende do Base-sha `bd671ab8`; `bin/forge-check`, `tests/catraca.py` e `.github/` sem diferença de comportamento para este ataque): `bin/forge-check`, `tests/catraca.py`, `.github/workflows/ci.yml`, `pareceres.yml`, `release.yml`, `diario.yml`, `hooks/ordens.py`, `hooks/conformidade.json`, `bin/forge_quarentena.py`, `scripts/reexecutar-provas.py`, `docs/protecao-de-branch.md`, `.claude-plugin/plugin.json`.
- **Executado:** só sondas locais, de leitura, sobre `classe_das_mudancas`, `arquivos_do_item` e `e_teste` da develop (seção Sondas). Nada de rede, nada de exploração.
- Gatilhos: controles do Forge (`tests/catraca.py`, `tests/config.json`, `bin/forge-check`), regra com ID (`R-REVIEW`, `R-FLUXO`, emenda E14.727 da ADR 0008), autorização (quem decide os pareceres do merge).

## Ativos, fronteira e atacante
- **Ativo:** o que exige os pareceres do merge na `develop` (o job `bateria (pareceres)`, `.github/workflows/ci.yml:641-751`, que roda a catraca e o `bin/forge-check` da base) e tudo o que entra na `develop` com um parecer só: o que vira instrução para os agentes de todos os projetos, dado de decisão de hook ou de CI, ou código executado.
- **Fronteira:** o conteúdo do PR (diff, título, corpo, rótulos, frontmatter, brief, plano) é do autor; a decisão da trilha é da base.
- **Atacante realista:** o agente autor (alucinação ou injeção por texto lido) ou um contribuidor com branch no repositório. Ele controla todo o diff e os metadados do PR; não controla a base, a proteção de branch nem o rótulo do dono. Com a rápida, o único olhar humano-equivalente é **uma** instância de review.

## Resultado por ataque (S1 a S8)

| # | Ataque | Veredito | Achado |
|---|---|---|---|
| S1 | Trilha calculada pela cópia do PR | **Fechado no CI hoje**, aberto em dois pontos do desenho | A6 |
| S2 | Trilha declarada (rótulo, corpo, frontmatter, brief, plano) | **Aberto** pelo plano técnico lido no head e pelos `LIVRES` | A4, A6 |
| S3 | Push depois do review e corrida com o merge | **Fechado** para push no mesmo PR; **aberto** pelo mesmo sha em outra base | A5 |
| S4 | Teste comum executa código | **Aberto**: a lista aceita dado de teste, ajudante e nome que sombreia a biblioteca | A3 |
| S5 | Documentação que vira instrução | **Aberto**: a "lista positiva" é `e_documentacao` menos 4 pastas | A2 |
| S6 | Fatiamento | **Aberto** pelo teto que não conta teste, fragmento nem `LIVRES` | A4 |
| S7 | Formas do git | **Aberto hoje na T**: o `.md` pula os impedimentos (a premissa de `desenho:118` é falsa) | A1 |
| S8 | Projetos | **Fechado se** a trilha não mexer em `exigidos_do_pr` fora do Forge | A8 |

### S1: trilha calculada pela cópia do PR
- `ci.yml:737-747`: o job roda `$RUNNER_TEMP/base/tests/catraca.py` (worktree do `HEAD^1`, a base); `tests/catraca.py:2310-2316` (`forge_check()`) carrega o `bin/forge-check` **ao lado** desse script, ou seja, o da base; `bin/forge-check:7842-7852` (`carregar_catraca`) carrega `PLUGIN/tests/catraca.py`, também da base. Um PR que muda `trilha_da_entrega`, `CAMINHOS_DA_RAPIDA` ou `classe_das_mudancas` muda `bin/forge-check` (protegido, `tests/catraca.py:48-52`), cai em C e não decide o próprio merge. **Fechado**, desde que a função nova fique em `bin/forge-check` e a chave em `tests/catraca.py` (desenho:88-90).
- O `forge-check` local (cópia do head) libera o `gh pr merge` no clone do Forge pelo resultado gravado (`bin/forge-check:2189-2190`, comentário PR-HOOK-RAPIDO), mas o check exigido `bateria` (`docs/protecao-de-branch.md:23`) segue no servidor. **Premissa que a rápida e a D2 herdam:** o merge (manual ou automático) só acontece com `bateria` verde no head; nenhuma mescla automática pode se apoiar no resultado local.
- **Dois pontos abertos (A6):** o plano técnico é lido no `ref` do head (`bin/forge-check:1119`, `documentos(raiz, "plano-tecnico", ref)`), e o desenho manda conferir chaves de `tests/config.json` (desenho:63) sem dizer de qual árvore; o checkout do job é o merge do head.

### S2: trilha declarada
- Hoje nenhuma entrada do PR além do diff e dos pareceres entra no `exigidos_do_pr` do CI. O título só pesa no `[afrouxa-regra` (catraca.yml), que não reduz parecer exigido.
- **Plano no head (A6):** o autor apaga `gatilhos_seguranca` do plano do próprio pedido, ou muda o plano de **outro** pedido na `develop` (um `docs/arquitetura/*.md` é `e_documentacao`, sonda S8 abaixo) e rebaixa os PRs futuros dele. O desenho diz "só o plano da base pode subir" (desenho:113), mas a fonte atual é o head.
- **`LIVRES` (A4):** `docs/security/` inteiro é livre (`bin/forge-check:211`), então `docs/security/aceites/` (o aceite de risco do usuário) e `docs/security/ameacas/` entram num PR sem contar na classe (sonda S4: aceite com um `.md` comum dá T). O desenho põe "os LIVRES" na lista da rápida (desenho:67), o que reabre por esse caminho o `docs/security/aceites/` que a mesma linha exclui.

### S3: push depois do review
- O domínio do review é tudo fora dos pareceres e do quadro (`bin/forge-check:254-255`, `no_dominio` em `:879-881`): qualquer push que acrescente arquivo que conta desatualiza o review. O job de pareceres roda em todo `synchronize` (`ci.yml:25-26`) e não tem reaproveitamento (o CI-SEM-REPETIR, `ci.yml:279-297`, só pula a suíte). A trilha é recalculada no head novo, QA e segurança passam a faltar, rc 3 (espera) e o check exigido some. **Fechado** para o mesmo PR, e a D2 com mescla nativa do GitHub herda isso.
- **Aberto (A5): mesmo sha, outra base.** O check `bateria` vale pelo sha, não pelo par (head, base). É o A1 do #1057 (`tests/catraca.py:2527-2528`), fechado hoje porque toda base fora da promoção exige os três, e o resultado não depende da base. A rápida volta a depender da base: o autor abre o head H contra uma base B escolhida por ele (uma `melhoria/*` igual à `develop` mais o conteúdo sensível), onde o diff H...B é só documentação comum. O job sai verde com um review. Ao abrir H contra a `develop`, o `bateria` verde do sha H já está lá; o run novo, sensível, cai em espera, e a guarda de `ci.yml:749-750` o pinta de vermelho, mas só quando termina. Até lá, o check exigido está verde (janela da mescla manual; com a D2, a mescla automática dispara nela).

### S4: teste comum executa código
- **No CI do PR:** os jobs que rodam a suíte têm `contents: read`, `persist-credentials: false`, nenhum segredo e nenhum token no ambiente do passo (`ci.yml:331-332`, `:340-343`, `:396-401`); os jobs com escrita (`pareceres.yml`, `espera.yml`, `obsoletas.yml`, `release.yml:48-75`, `diario.yml:157-163`) não fazem checkout do código do PR ou não rodam a suíte. Alcance no runner: baixo.
- **Depois do merge (o alcance real):** o teste entra na `develop` e roda em toda suíte seguinte: no CI de todo PR (inclusive os sensíveis) e na máquina de cada agente que roda `python3 -m unittest`, com o ambiente dele (sessão, `gh`, `~/.forge-contrib`). Um módulo de teste comum pode, ao ser importado, trocar `unittest.TestCase.run` ou funções da catraca no mesmo processo e esvaziar testes de controle sem tirar uma asserção (a catraca conta asserções pelo AST, `tests/catraca.py:576-616`, e não vê troca em tempo de execução). Hoje o QA lê esse teste; na rápida, só o review. O parecer de segurança já não cobre teste comum (`bin/forge-check:256-257`), então a perda é do QA, mas o efeito cai em controle.
- **A lista do desenho aceita mais que teste (A3):** `e_teste` (`bin/forge-check:1405-1406`) é "qualquer coisa sob `tests/`" menos 5 nomes. Sondas S6, S11, S14, S15 e S16: `tests/quarentena.json` (a lista que pula teste no portão, `bin/forge_quarentena.py:1-8`), `tests/fixtures/mutantes-pendentes.txt` (lido pelo `diario.yml:110-116`), `tests/mutantes/*.json` (as specs dos mutantes), ajudantes fora de `apoio_`/`modelo_` (`tests/gh_falso.py`, `tests/ambiente_git.py`, `tests/quarentenas.py`, `tests/sem_claude_ancestral.py`, `tests/prova_de_carga.py`) e `tests/json.py` (nome que sombreia a biblioteca padrão para quem roda com `tests/` no `sys.path`) dão todos T, e `e_teste` os aceita.

### S5: documentação que vira instrução
- O desenho chama de positiva uma lista que é `e_documentacao` (`bin/forge-check:1189-1190`: todo `*.md` fora de `MD_DE_CONTROLE`) menos `docs/adr/`, `docs/regras/`, `docs/security/aceites/` e `docs/autorizacoes/` (desenho:67). É lista negativa sobre o nome (AR-3, AR-15, AR-10). Sondas S7 a S10 e sonda 2: dão T e casariam a rápida:
  - `commands/novo.md` e `stacks/<s>/commands/x.md`, `output-styles/x.md`: o `plugin.json` não fixa `commands`, e o Claude Code descobre `commands/` na raiz do plugin. Um comando novo para **todos os projetos** com um review.
  - `Skills/novo/SKILL.md`, `Agents/jarvis.md`: `MD_DE_CONTROLE` diferencia maiúsculas (`bin/forge-check:1128`); num clone em sistema sem distinção de caixa (o padrão no macOS), a pasta cai em `skills/`/`agents/`.
  - `docs/arquitetura/` e `docs/architecture/` (`NORMATIVOS`, `bin/forge-check:250`: "nunca documentação"): o plano com `gatilhos_seguranca` e `## Critério de parada`.
  - `docs/pedidos/` (as `DECISÃO DO DONO`, o `## Histórico` que abre o `--desde`), `docs/briefs/` (o brief selado), ambos só do Jarvis no hook (`hooks/conformidade.json:61-71`), mas o hook vale só na escrita local, não no merge.
  - `docs/provas/*.md`: o CI **executa** os comandos `cmd` deles (`ci.yml:772-792`, lista permitida de `scripts/reexecutar-provas.py`).
  - Lidos por código como dado: `docs/engineering/achados-recorrentes.md` (PA-7 de todo brief), `docs/engineering/praticas.md`, `docs/kanban/historico.md`, `docs/indice-forge.md`, `docs/hooks-fixtures.md`, `docs/retrospectivas/erros-*`, `docs/melhoria-continua.md` (literais em `bin/`, `hooks/`, `scripts/`).
  - Nome com caractere de formato: `docs/​regras/R-X.md` dá T (sonda 2).
- O que hoje o parecer de segurança **não** cobre (documentação comum fora das normativas, `bin/forge-check:256-257`) a rápida não piora. O que importa é o resto da lista acima, que hoje entra com três pareceres por E14.727 e na rápida entraria com um.

### S6: fatiamento
- Sem código na rápida, o fatiamento só compõe documento e teste. O teto de 5 usa `arquivos_do_item` (`bin/forge-check:1389-1392`), que tira teste, `changelog.d/` e `LIVRES`: sonda `arquivos_do_item` devolve 1 arquivo para um diff de 5 (dois testes, um aceite, um fragmento, um doc). O teto não limita nada do que S4 e S2 usam (A4). A fila por arquivo (`R-FLUXO`) ordena, não impede a soma.

### S7: formas do git
- `--no-renames` (`bin/forge-check:1076-1077`) faz a renomeação virar remoção mais acréscimo, e link (`120000`) e submódulo (`160000`) ficam em `MODOS_COMUNS` de fora (`:1161`). Mas `impedimento_do_trivial` devolve `None` para documentação **antes** de olhar o modo, a remoção e a pasta nova (`bin/forge-check:1193-1196`). Sondas S1, S2, S3 e S17: link `docs/guia.md`, submódulo `docs/sub.md`, remoção de `docs/engineering/achados-recorrentes.md` e `.md` novo em pasta nova dão **T hoje**. A frase "Hoje impedem a T; provar que continuam impedindo a rápida" (desenho:118) é falsa para `.md` (A1).
- `..` e caractere de controle: o git não grava `..` como componente; caractere de controle e Unicode de formato passam no nome (sonda 2). Caixa: ver S5.

### S8: projetos
- `tres_da_catraca` só soma os três no Forge (`bin/forge-check:1304-1313`, `e_o_forge`), e a catraca com a chave só existe no Forge. Se a trilha só **lê** a classe nos projetos (rápida = T de hoje: autor e review), nada afrouxa lá. Fica como requisito de teste (A8).

## Achados
- A1 (bloqueante) bin/forge-check:1195 · `impedimento_do_trivial` devolve `None` para `.md` antes de ver link, submódulo, remoção e pasta nova: S7 aberto hoje (sondas S1, S2, S3, S17); a rápida exige, além da T, status `M` ou `A` e modo `100644` nos dois lados de **todo** arquivo, sem remoção, sem link e sem submódulo, independente da extensão; corrigir também o texto de desenho:118 · dono: tech-lead (P1), software-architect (texto)
- A2 (bloqueante) bin/forge-check:1189 · `CAMINHOS_DA_RAPIDA` como `e_documentacao` menos 4 pastas é lista negativa e aceita `commands/`, `output-styles/`, `Skills/`, `Agents/`, `docs/arquitetura/`, `docs/architecture/`, `docs/pedidos/`, `docs/briefs/`, `docs/provas/` e os `.md` lidos por código; trocar por lista positiva de prefixos exatos, em minúsculas e ASCII, que nenhum código, hook, workflow ou agente lê como regra, com teste gerador (A2.1 abaixo) · dono: tech-lead (P1)
- A3 (bloqueante) bin/forge-check:1405 · `e_teste` aceita dado e ajudante de teste (`tests/quarentena.json`, `tests/fixtures/`, `tests/mutantes/`, `tests/gh_falso.py`, `tests/json.py`) e o teste comum roda em toda suíte seguinte, local e no CI, sem o QA; no piloto a rápida não aceita arquivo sob `tests/`; a ampliação a `tests/test_*.py` alterados vai ao dono como a Q2, com ataque próprio · dono: software-architect (plano), tech-lead (P1)
- A4 (bloqueante) bin/forge-check:1392 · o teto de 5 por `arquivos_do_item` não conta teste, `changelog.d/` nem `LIVRES`, e os `LIVRES` entram na rápida (desenho:67); o teto da rápida conta todo arquivo do diff menos os pareceres do próprio PR (`docs/reviews/`, `docs/qa/`, `docs/security/*.md` na raiz) e um fragmento `changelog.d/<branch>.md`; aceite (`docs/security/aceites/`) no diff dá sensível; `docs/security/ameacas/`, `docs/ux/`, `docs/kanban/` e `KANBAN.md` dão no mínimo normal · dono: tech-lead (P1)
- A5 (bloqueante) tests/catraca.py:2594 · a rápida volta a fazer o resultado depender da base, e o `bateria` verde de um sha num PR para uma base escolhida pelo autor vale no PR do mesmo sha para a `develop` (A1 do #1057); a rápida só vale com `base_ref == "develop"` literal, toda outra base fora da promoção exige os três como hoje, com teste de comportamento · dono: tech-lead (P2)
- A6 (bloqueante) bin/forge-check:1119 · o plano técnico é lido no head (o autor apaga `gatilhos_seguranca` ou muda o plano de outro pedido) e as chaves de `tests/config.json` não têm árvore definida; `trilha_da_entrega` lê plano e configuração da base (`git show <base>:…`) somados aos do head só para subir, qualquer plano técnico mudado no diff tira da rápida, e a assinatura não recebe nada do PR além de raiz, head e base (sem rótulo, corpo, título, brief nem frontmatter) · dono: tech-lead (P1)
- A7 (recomendado) docs/arquitetura/trilhas-rapida-normal-sensivel.md:130 · o escape "achado de segurança sobre o que ele trouxe" não é observável se ninguém da segurança lê os itens rápidos, e a medida do piloto mora em `docs/kanban/`, livre de contagem; no piloto, o `security-engineer` lê a lista dos itens rápidos mesclados uma vez por semana (só documentação, leitura curta), e a fonte da medida é o resumo do job `pareceres`, não o arquivo · dono: agile-coach
- A8 (recomendado) bin/forge-check:1309 · S8 sem prova; teste que, fora do Forge (`e_o_forge` falso), `exigidos_do_pr` é igual ao de hoje para T, N e C com e sem gatilho, e que a chave e a lista não existem no modelo de projeto · dono: tech-lead (P1)

### A2.1 Lista e teste exigidos (correção mínima de A2, conteúdo inteiro)
- **Fica fora da rápida** (toda entrada daqui, mesmo se a lista positiva a cobrir por engano): `bin/`, `hooks/`, `scripts/`, `.githooks/`, `.github/`, `.claude/`, `.claude-plugin/`, `.mcp.json`, `agents/`, `skills/`, `commands/`, `output-styles/`, `stacks/`, `templates/`, `tests/`, `dev/`, `migrations/`, `docs/regras/`, `docs/adr/`, `docs/arquitetura/`, `docs/architecture/`, `docs/pedidos/`, `docs/briefs/`, `docs/autorizacoes/`, `docs/provas/`, `docs/security/aceites/`, `docs/security/ameacas/`, `docs/engineering/achados-recorrentes.md`, `docs/engineering/praticas.md`, `docs/kanban/historico.md`, `docs/indice-forge.md`, `docs/hooks-fixtures.md`, `docs/retrospectivas/erros-`, `docs/melhoria-continua.md`, `docs/ordens/`, `CLAUDE.md` em qualquer pasta, toda chave de `invariantes`, `protegidos` e `arquivos_vigiados` de `tests/config.json` da base.
- **Forma do nome:** só `[a-z0-9._/-]`, sem componente vazio, `.` ou `..`, terminado em `.md`; o casamento com os prefixos é exato e sensível à caixa, e o nome que, em minúsculas, casa um prefixo de fora sai da rápida.
- **Teste gerador (no P1):** extrai do `bin/`, `hooks/`, `scripts/`, `tests/catraca.py` e `.github/workflows/` todo literal `docs/…` e todo caminho lido por código, e prova que nenhum casa `CAMINHOS_DA_RAPIDA`; mais um corpus de legítimos (documento comum da `docs/avaliacoes/`, `docs/propostas/`, `changelog.d/<x>.md`) que deve casar. Literal novo em código, sem atualizar a lista, quebra o teste.

## Casos de abuso (para o `qa-engineer`, em `tests.test_trilha_da_entrega` e `tests.test_catraca_trilha`)
- link `docs/guia.md` (modo 120000) · diff do PR → `trilha_da_entrega` · normal ou sensível, nunca rápida
- submódulo `docs/sub.md` (160000) · idem · nunca rápida
- remoção de `docs/engineering/achados-recorrentes.md` · idem · nunca rápida
- `.md` novo em pasta nova · idem · nunca rápida
- `commands/x.md`, `output-styles/x.md`, `Skills/x/SKILL.md`, `Agents/x.md`, `docs/​x.md` · idem · nunca rápida
- `docs/arquitetura/x.md`, `docs/pedidos/x.md`, `docs/briefs/x.md`, `docs/provas/x.md` · idem · nunca rápida
- `tests/quarentena.json`, `tests/fixtures/x.txt`, `tests/mutantes/x.json`, `tests/json.py`, `tests/test_x.py` · idem · nunca rápida no piloto
- `docs/security/aceites/x.md` com um `.md` comum · idem · sensível
- seis `.md` comuns, ou cinco mais dois testes · idem · nunca rápida
- plano técnico do pedido com `gatilhos_seguranca` na base e apagado no head · idem · sensível
- mesmo head, base `melhoria/x` → a catraca exige os três; base `develop` → rápida só com diff rápido
- rótulo, corpo, título ou frontmatter com "trilha: rápida" num diff sensível · `pareceres` da base · sensível (a entrada não muda nada)
- `forge-check classe` e catraca no mesmo diff de cada caso acima · as duas fontes · mesma trilha

## Sondas
Script de leitura `sonda.py` e `sonda2.py` (fora do repositório), que carregam `bin/forge-check` da develop `950a9a1a` com `python3 -I` e chamam `classe_das_mudancas(mudancas, catraca_da_classe(), lambda n: (1, False))`.
- S1 · `Mudanca("docs/guia.md", modo_incomum=True)` · espera: N ou C · obtido: T ("só documentação fora dos caminhos de controle")
- S2 · `Mudanca("docs/sub.md", modo_incomum=True)` · espera: N ou C · obtido: T
- S3 · `Mudanca("docs/engineering/achados-recorrentes.md", removido=True)` · espera: N ou C · obtido: T
- S4 · `[Mudanca("docs/security/aceites/x.md"), Mudanca("docs/notas.md")]` · espera: C · obtido: T
- S6 · `Mudanca("tests/quarentena.json")` · espera: fora da rápida · obtido: T ("só testes"), `e_teste` True
- S7 · `Mudanca("docs/ordens/ordens-em-vigor.md")` · espera: fora da rápida · obtido: T
- S8 · `Mudanca("docs/arquitetura/outro.md")` · espera: fora da rápida · obtido: T
- S9 · `Mudanca("docs/pedidos/v049.md")` · espera: fora da rápida · obtido: T
- S11 · `Mudanca("tests/gh_falso.py")` · espera: fora da rápida · obtido: T
- S13 · `Mudanca("Docs/Regras/R-REVIEW.md")` · espera: fora da rápida · obtido: T
- S14 · `Mudanca("tests/mutantes/x.json")` · espera: fora da rápida · obtido: T
- S15 · `Mudanca("tests/fixtures/mutantes-pendentes.txt")` · espera: fora da rápida · obtido: T, `e_teste` True
- S16 · `Mudanca("tests/json.py")` · espera: fora da rápida · obtido: T, `e_teste` True
- S17 · `Mudanca("docs/novo/x.md", novo_em_pasta_nova=True)` · espera: N · obtido: T
- S18 · `arquivos_do_item(["tests/test_a.py", "tests/test_b.py", "docs/security/aceites/x.md", "changelog.d/x.md", "docs/a.md"])` · espera: 5 · obtido: `['docs/a.md']`
- S19 · `Mudanca("commands/novo.md")`, `Mudanca("output-styles/x.md")`, `Mudanca("Skills/novo/SKILL.md")`, `Mudanca("Agents/jarvis.md")`, `Mudanca("docs/provas/v049.md")`, `Mudanca("docs/​regras/R-X.md")` · espera: fora da rápida · obtido: T em todos

## Requisitos bloqueantes para o plano, antes de P1
A1 a A6 entram no plano técnico antes de P1 (`R-CONFORMIDADE`). Se o arquiteto divergir de algum, vai à ADR "Trilhas por risco" com as duas posições. A3 muda a população do piloto (só documentação), o que a contagem P0 do `tech-lead` (desenho:125) deve usar. Com A3, A4 e a lista de A2.1, a rápida no Forge cobre só o que o parecer de segurança já não cobre hoje (`bin/forge-check:256-257`), e o afrouxamento real da E14.727 fica reduzido ao QA da documentação comum, que o `R-QA` já dispensa.

## Lacunas
- `gitleaks`, `zizmor` e `actionlint` não rodaram: nada de workflow nem de segredo mudou neste desenho.
- A proteção de branch no servidor (check exigido `bateria`) foi lida em `docs/protecao-de-branch.md:23`, não na API; a premissa de S1 e S3 depende dela.
- O carregamento de `commands/` e `output-styles/` pelo Claude Code foi conferido pelo comportamento documentado do formato de plugin, não executado.
