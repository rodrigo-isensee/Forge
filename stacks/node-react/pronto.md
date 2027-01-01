# "Pronto" e convenções verificáveis — stack node-react

O `forge-init` usa o comando abaixo como padrão do "pronto" do projeto (`--pronto` sobrescreve).

Comando sugerido: `pnpm run pronto`

Pronto rápido: `set -ef; readonly IFS="${IFS#??}"; git -c core.quotePath=false diff --name-only "$(git merge-base HEAD origin/develop 2>/dev/null || git hash-object -t tree /dev/null)" HEAD >/dev/null; [ -n "$(git -c core.quotePath=false diff --name-only --diff-filter=d "$(git merge-base HEAD origin/develop 2>/dev/null || git hash-object -t tree /dev/null)" HEAD -- "*.js" "*.jsx" "*.ts" "*.tsx" "*.mjs" "*.cjs")" ] && pnpm exec eslint $(git -c core.quotePath=false diff --name-only --diff-filter=d "$(git merge-base HEAD origin/develop 2>/dev/null || git hash-object -t tree /dev/null)" HEAD --line-prefix=./ -- "*.js" "*.jsx" "*.ts" "*.tsx" "*.mjs" "*.cjs"); [ -z "$(git -c core.quotePath=false diff --name-only --diff-filter=d "$(git merge-base HEAD origin/develop 2>/dev/null || git hash-object -t tree /dev/null)" HEAD -- "*.js" "*.jsx" "*.ts" "*.tsx" "*.mjs" "*.cjs")" ] && [ -n "$(git merge-base HEAD origin/develop >/dev/null 2>&1 || git log -1 --format=%h; git -c core.quotePath=false diff --name-only --diff-filter=D "$(git merge-base HEAD origin/develop 2>/dev/null || git hash-object -t tree /dev/null)" HEAD)" ] && pnpm exec eslint .; [ -n "$(git -c core.quotePath=false diff --name-only --diff-filter=d "$(git merge-base HEAD origin/develop 2>/dev/null || git hash-object -t tree /dev/null)" HEAD)" ] && pnpm exec prettier --check --ignore-unknown $(git -c core.quotePath=false diff --name-only --diff-filter=d "$(git merge-base HEAD origin/develop 2>/dev/null || git hash-object -t tree /dev/null)" HEAD --line-prefix=./); [ -z "$(git -c core.quotePath=false diff --name-only --diff-filter=d "$(git merge-base HEAD origin/develop 2>/dev/null || git hash-object -t tree /dev/null)" HEAD)" ] && [ -n "$(git merge-base HEAD origin/develop >/dev/null 2>&1 || git log -1 --format=%h; git -c core.quotePath=false diff --name-only --diff-filter=D "$(git merge-base HEAD origin/develop 2>/dev/null || git hash-object -t tree /dev/null)" HEAD)" ] && pnpm exec prettier --check --ignore-unknown .; pnpm exec tsc --noEmit`

Só o que mudou (E14.1071): o `eslint` e o `prettier` conferem os arquivos mudados em relação ao merge-base com a `origin/develop`, sem os apagados, e não rodam quando a lista é vazia (ferramenta sem arquivo conferiria a pasta inteira). Sem merge-base, o `git hash-object -t tree /dev/null` (árvore vazia) faz a lista ser o repositório inteiro: nunca confere menos. Lista vazia com arquivo apagado, ou sem merge-base, confere o projeto inteiro (a ferramenta sem arquivo). O programa de cada trecho vem primeiro, para a checagem de PATH da proposta K152 achar a ferramenta que falta. O `tsc` confere o projeto inteiro (tipo não se checa por arquivo) e é o último, para dar o código de saída. O que quebra num arquivo não mudado (apagar módulo que outro importa) só o CI pega. O primeiro `git diff` barra pelo `set -e` quando a lista não sai (falha fechado: nunca passa sem conferir), e cada lista dada à ferramenta leva `./` na frente (`--line-prefix=./`), para nome que começa com `-` não virar opção (E14.1161). Cada `git diff` lê a lista com `-c core.quotePath=false` (cartão I-151): nome acentuado chega à ferramenta como está, e não entre aspas com escapes octais, o nome inexistente que barrava o envio por engano. Nome com aspa, barra invertida, tabulação ou quebra de linha o git ainda põe entre aspas, e os testes não cobrem esse caso: prefira renomear o arquivo. Nome com espaço, com jeito de opção ou com colchete chega como um argumento só (cartão I-157): a abertura `set -ef; readonly IFS="${IFS#??}"` desliga o glob e deixa no IFS só a quebra de linha; é `readonly`, e não `IFS=` (a checagem de PATH lê a primeira palavra do trecho como programa) nem `export` (o IFS iria para o ambiente das ferramentas). Projeto já criado: a atualização não troca o pre-push.local, que é do projeto; copie à mão o comando acima para o `rapido` dele. O comando não leva aspa simples nem crase.

Comando próprio do projeto: ponha em outra linha do `.githooks/pre-push.local`, nunca na linha `rapido`. A abertura `set -ef` desliga o curinga do shell na linha inteira: um comando com curinga juntado a ela (um laço sobre `scripts/*.sh`, por exemplo) pode deixar de conferir e sair com sucesso, sem avisar.

Pronto completo: o comando sugerido, que o autor roda antes de entregar e o CI roda em todo PR. O rápido (lint, formatação e tipos) é o que o `forge-init` grava no `.githooks/pre-push.local`, e o pre-push o roda antes de cada envio que muda código (envio só de texto, parecer ou junção com a develop passa sem ele).

Detecção: `package.json`

Versões: as de Node da matriz `node-version` do CI do projeto; sem matriz, a do `engines` do `package.json` (ou do `.nvmrc`). A stack não roda Python. O autor roda os testes rápidos em cada uma antes de entregar, um log por versão com `head=` e `rc=`; sem o intérprete, a versão não é verde.

Instalação na cópia (`forge-copia --instalar`, `instalar.json`): acha o lockfile na raiz da cópia ou numa subpasta direta, nessa ordem (a raiz, as subpastas em ordem alfabética e, em cada pasta, `pnpm-lock.yaml` antes de `package-lock.json`), e instala só o primeiro, na pasta dele: `pnpm install --frozen-lockfile` ou `npm ci --ignore-scripts`. Com o `package-lock.json`, os scripts de instalação das dependências e do projeto não rodam; quando faltar build, peça-o pacote a pacote (`npm rebuild <pacote>`, a lista permitida) ou rode a geração de código do projeto (como `npx prisma generate`). Sem lockfile não instala e avisa, em vez de falhar. A instalação roda sem as variáveis de ambiente com `TOKEN`, `SECRET` ou `PASSWORD` no nome (como `NPM_TOKEN`), então registro privado que dependa delas não autentica na cópia. Antes de instalar, a cópia tenta o modelo de `node_modules` da chave (lockfile, `.npmrc`, versão maior do `node`, plataforma, argv do instalar e árvore git de cada pacote local): clone de blocos da mesma montagem, conferido contra a âncora, com a marca `node_modules/.forge-deps`; sem modelo ou com qualquer falha, instala como acima e avisa.

Pronto existente: `package.json` com `"pronto":` → `pnpm run pronto`; `package.json` com `"test":` → `npm test`

Ele precisa rodar, e falhar se algo falhar: lint (ESLint) e formatação (Prettier) · type-check (TypeScript `strict`) · testes unitários e de integração · build. Reporte o resultado real.

## Código
- `strict: true`, sem `any` (use `unknown` + validação); sem `@ts-ignore` sem comentário explicando.
- Tipos e schemas (zod) compartilhados entre front e back num pacote único; nada de tipo duplicado à mão.
- Sem `console.log` esquecido; lint e formatação automáticos, e o CI falha se não passarem.

## Entrega
Como a stack preenche o modelo do projeto (skill `ci-cd`, `docs/engineering/feature-flags.md` e `docs/devops/uso.md`):
- Preview: `PREVIEW_PASTA=web/dist`, a pasta que o build do Vite grava no `web/`.
- Flag: lida na partida de `process.env` ou de um JSON versionado (`fs.readFileSync` e `JSON.parse` num `try`), que aceita só os valores esperados (`true` e `false` exatos, ou o tipo do padrão no JSON) e devolve o valor padrão, com aviso no log, para qualquer outro valor, chave ausente ou erro de leitura; o SDK da OpenFeature é opcional e só com provedor local (em memória ou de arquivo).
- Uso: `uso.info({ evento: "uso", funcao, resultado, duracao, versao, dia })` num log próprio do pino, `pino({ base: null, timestamp: false })`, sem hora do envelope (só `dia`), sem pid nem máquina e nunca pelo logger filho da requisição (sem o id dela), só com os campos permitidos; a OpenTelemetry é opcional, com exportador local, nunca hospedado por padrão.

## Pirâmide de testes
| Nível | Ferramenta | Quem escreve | Onde |
|---|---|---|---|
| Unitário | Vitest | `node-backend` / `react-frontend` | junto do código |
| Integração de API | Vitest + Supertest | `node-backend` | `server/` |
| Componente | Testing Library + MSW | `react-frontend` | `web/` |
| E2E | Playwright | `qa-engineer` | `e2e/` |
| Acessibilidade | @axe-core/playwright | `qa-engineer` | `e2e/` |

## Vermelho antes do verde, mutação e contrato
- Vermelho: `git stash push -- <arquivos de produção>` e `pnpm vitest run <teste>` precisa falhar; depois `git stash pop`.
- Mutação (Stryker, gratuito): só nos arquivos do diff, `pnpm stryker run --incremental --mutate "$(git diff --name-only origin/develop -- '*.ts' '*.tsx' | grep -v '\.test\.' | paste -sd,)"`; a meta fica em `docs/engineering/praticas.md`, começa pela pontuação da primeira rodada e só sobe.
- Prova da entrega (META85, `forge-check entrega --mutantes <log> --pronto <log>`, etapa codigo com código): cada comando acima (mutação e pronto) roda com log que abre com o head e fecha com o rc, `git log -1 --format=head=%H > <log>` e, na chamada seguinte, `(<comando>) >> <log> 2>&1 && echo rc=0 >> <log> || echo rc=1 >> <log>`; sem os dois logs verdes no head entregue, a entrega volta antes do parecer. O log do pronto mostra testes rodados (`Ran <n> tests` ou `<n> passed`), nunca a suíte que não rodou; com spec em `tests/mutantes/` na branch, o da mutação traz a linha `forge-mutante: pedido= rev=` do head com o `spec=<sha256>` de cada spec da branch, rodada inteira (sem `--ids`).
- Fila de pesadas (`R-TETO`): o Stryker e o teste de banco (script `test:db` do `package.json`, repositório e migrações contra um banco descartável local) estão no `pesados.json` da stack e rodam um por vez; projeto criado antes disso mantém a lista dele e acrescenta esses comandos à lista `pesados` do `.forge/config.json`.
- Contrato back-front: o esquema (zod em `packages/shared`, ou o OpenAPI gerado dele) é a fonte única; um teste no `server/` valida as respostas reais da rota contra ele e outro no `web/` valida os mocks do MSW contra o mesmo esquema. Sem serviço pago: Pact só com os arquivos de contrato versionados no repositório, sem broker.

## Veredito do vermelho em TypeScript
O `forge-testes --vermelho` do Forge só mapeia Python; em arquivo `.ts`/`.tsx` ele não dá veredito. Aqui o mapa e o veredito são os desta stack, e o uso nunca termina sem veredito:
- Mapa: `<nome>.ts` ou `<nome>.tsx` leva a `<nome>.test.ts`, `<nome>.test.tsx` ou `__tests__/<nome>.test.ts` na mesma pasta; o teste novo ou alterado no diff vale por si.
- Prova: com a árvore limpa, rode `git stash push -- <arquivos de produção>`; só se ele criar entrada (`git stash list` ganhou uma linha; sem mudança o push sai 0 sem criar nada), rode `pnpm vitest run <teste>`, que precisa falhar, e faça sempre o `git stash pop` em seguida, falhe o teste ou não, para não deixar a produção no stash nem aplicar stash alheio; com o pop feito, o teste precisa passar.
- Veredito: `veredito: provado` (falhou sem a produção, passou com ela), `veredito: sem prova` (passou nos dois) ou `veredito: não verificável` com o motivo (sem teste no mapa, teste que não roda isolado, produção que só existe no diff). O `não verificável` e o `sem prova` vão ao parecer (ou, sem parecer, ao relatório do brief) como pendência, não como aprovação.

## Playwright
- Seletores por papel e texto acessível (`getByRole`, `getByLabel`); `data-testid` só em último caso.
- Nada de `waitForTimeout`; use as esperas automáticas e `expect(...).toBeVisible()`.
- Cada teste cria e limpa os próprios dados (via API ou seed), sem depender de ordem.
- Padrão Page Object em `e2e/pages/` para telas reutilizadas.
- Rodar em Chromium por padrão; Firefox e WebKit no CI.
- Acessibilidade: `AxeBuilder` em todas as telas dos fluxos principais, com as tags `wcag2a`, `wcag2aa`, `wcag22aa`.

## Pré-requisitos do sistema
O Chromium do Playwright precisa de bibliotecas do sistema (por exemplo `libnspr4`); sem elas a primeira suíte E2E falha e custa uma rodada de QA.
- Instalação, **uma vez por máquina e feita pelo usuário** no terminal (pede `sudo`; o agente não usa `sudo`, R-CONFORMIDADE): `npx playwright install --with-deps chromium`.
- Pré-voo, só leitura, que o `qa-engineer` roda antes da primeira suíte de ponta a ponta: `ldd "$(find "${PLAYWRIGHT_BROWSERS_PATH:-$HOME/.cache/ms-playwright}" -type f -name chrome -path '*chrome-linux*' | head -n 1)" | grep 'not found'`. Espera: nenhuma linha. Se o `find` não achar o binário, o navegador ainda não foi baixado: o pré-voo vale depois do download.
- Saiu alguma linha `not found`: a etapa para e o `qa-engineer` pede ao usuário, com esta frase:
> Faltam bibliotecas do sistema para o navegador dos testes. Rode no terminal: `npx playwright install --with-deps chromium` (pede a sua senha de administrador). Avise quando terminar.

## Arquitetura de referência (até haver motivo para mudar)
- Monólito modular: `server/` (Node + TypeScript, módulos por domínio) e `web/` (React SPA); monorepo com pnpm workspaces: `server/`, `web/`, `e2e/`, `packages/shared`.
- Banco relacional (PostgreSQL por padrão; o projeto decide em ADR); front ↔ back via REST/JSON versionado (`/api/v1`).
- Autenticação com sessão em cookie httpOnly (ou JWT de curta duração + refresh, via ADR).
- Aplicação no Mermaid do `overview.md`: `Web SPA - React` → `API - Node.js` → banco.

## CI
Insumos da skill `ci-cd` para o `devops-engineer`: toolchain Node da versão do `engines`/`.nvmrc`, com `pnpm` pela versão do `packageManager`; chave do cache de pacotes derivada do `pnpm-lock.yaml`; instalação congelada (`pnpm install --frozen-lockfile`); jobs na ordem lint e type-check, testes unitários e de integração, build, E2E (Chromium por padrão; Firefox e WebKit só no CI); a checagem de pareceres (`forge-check pr`) em job próprio, obrigatório para o merge e fora do `needs` dos jobs de testes, para o parecer faltando não esconder o resultado da suíte; no agregador, o job de pareceres pulado ou cancelado em PR reprova (só `success` passa; `skipped` vale fora de PR), sem `!contains(failure)`; imagem base `node` fixada por digest, em multi-stage, com usuário não root. Suíte em partes (`vitest --shard K/N`; só ferramenta gratuita, `R-CUSTO`): o `--shard` divide **por arquivo de teste**, em partes de contagem igual e **sem pesos**, então um arquivo grande desequilibra a parte; para dividir por unidade de teste, quebre o arquivo grande em arquivos menores e confira a duração de cada parte contra T (skill `ci-cd`, "Tempo e dependências"); o N da matriz igual ao do argumento da parte e ao da soma; o agregador leva o nome do check exigido e reprova perna pulada ou cancelada (as pernas têm nome livre).

### Dependabot (ecossistema de pacotes)
Copie o bloco para o fim de `updates:` do `.github/dependabot.yml` do projeto (modelo em `templates/projeto/.github/dependabot.yml`). Diário às 06:00 (ajuste ao fuso do time); `cooldown` de 1 dia para minor e patch e de 7 para major; rotina só com minor e patch, e o grupo `maiores` à parte, que vira cartão de migração. `ignore` só versionado, por pacote, com o cartão no comentário.

```yaml
  - package-ecosystem: "npm"
    directory: "/"
    target-branch: develop
    schedule:
      interval: "daily"
      time: "06:00"
      timezone: "America/Sao_Paulo"
    open-pull-requests-limit: 5
    cooldown:
      semver-major-days: 7
      semver-minor-days: 1
      semver-patch-days: 1
    groups:
      producao:
        dependency-type: "production"
        update-types: ["minor", "patch"]
      desenvolvimento:
        dependency-type: "development"
        update-types: ["minor", "patch"]
      maiores:
        patterns: ["*"]
        update-types: ["major"]
    ignore: []
```
