# "Pronto" e convenções verificáveis — stack python

O `forge-init` usa o comando abaixo como padrão do "pronto" do projeto (`--pronto` sobrescreve); o `forge adotar` prefere o que o projeto já tem.

Comando sugerido: `ruff check . && ruff format --check . && mypy src && python -m pytest`

Pronto rápido: `set -ef; readonly IFS="${IFS#??}"; git -c core.quotePath=false diff --name-only "$(git merge-base HEAD origin/develop 2>/dev/null || git hash-object -t tree /dev/null)" HEAD >/dev/null; [ -n "$(git -c core.quotePath=false diff --name-only --diff-filter=d "$(git merge-base HEAD origin/develop 2>/dev/null || git hash-object -t tree /dev/null)" HEAD -- "*.py")" ] && ruff check $(git -c core.quotePath=false diff --name-only --diff-filter=d "$(git merge-base HEAD origin/develop 2>/dev/null || git hash-object -t tree /dev/null)" HEAD --line-prefix=./ -- "*.py"); [ -z "$(git -c core.quotePath=false diff --name-only --diff-filter=d "$(git merge-base HEAD origin/develop 2>/dev/null || git hash-object -t tree /dev/null)" HEAD -- "*.py")" ] && [ -n "$(git merge-base HEAD origin/develop >/dev/null 2>&1 || git log -1 --format=%h; git -c core.quotePath=false diff --name-only --diff-filter=D "$(git merge-base HEAD origin/develop 2>/dev/null || git hash-object -t tree /dev/null)" HEAD -- "*.py")" ] && ruff check .; [ -n "$(git -c core.quotePath=false diff --name-only --diff-filter=d "$(git merge-base HEAD origin/develop 2>/dev/null || git hash-object -t tree /dev/null)" HEAD -- "*.py")" ] && ruff format --check $(git -c core.quotePath=false diff --name-only --diff-filter=d "$(git merge-base HEAD origin/develop 2>/dev/null || git hash-object -t tree /dev/null)" HEAD --line-prefix=./ -- "*.py"); [ -z "$(git -c core.quotePath=false diff --name-only --diff-filter=d "$(git merge-base HEAD origin/develop 2>/dev/null || git hash-object -t tree /dev/null)" HEAD -- "*.py")" ] && [ -n "$(git merge-base HEAD origin/develop >/dev/null 2>&1 || git log -1 --format=%h; git -c core.quotePath=false diff --name-only --diff-filter=D "$(git merge-base HEAD origin/develop 2>/dev/null || git hash-object -t tree /dev/null)" HEAD -- "*.py")" ] && ruff format --check .; [ -n "$(git -c core.quotePath=false diff --name-only --diff-filter=d "$(git merge-base HEAD origin/develop 2>/dev/null || git hash-object -t tree /dev/null)" HEAD -- "src/*.py")" ] && mypy $(git -c core.quotePath=false diff --name-only --diff-filter=d "$(git merge-base HEAD origin/develop 2>/dev/null || git hash-object -t tree /dev/null)" HEAD --line-prefix=./ -- "src/*.py"); [ -z "$(git -c core.quotePath=false diff --name-only --diff-filter=d "$(git merge-base HEAD origin/develop 2>/dev/null || git hash-object -t tree /dev/null)" HEAD -- "src/*.py")" ] && [ -n "$(git merge-base HEAD origin/develop >/dev/null 2>&1 || git log -1 --format=%h; git -c core.quotePath=false diff --name-only --diff-filter=D "$(git merge-base HEAD origin/develop 2>/dev/null || git hash-object -t tree /dev/null)" HEAD -- "*.py")" ] && mypy src; true`

Só o que mudou (E14.1071): cada ferramenta confere os arquivos mudados em relação ao merge-base com a `origin/develop`, sem os apagados, e não roda quando a lista é vazia (ferramenta sem arquivo conferiria a pasta inteira). Sem merge-base, o `git hash-object -t tree /dev/null` (árvore vazia) faz a lista ser o repositório inteiro: nunca confere menos. Lista vazia com arquivo apagado, ou sem merge-base, confere o projeto inteiro (a ferramenta sem arquivo). O programa de cada trecho vem primeiro, para a checagem de PATH da proposta K152 achar a ferramenta que falta. O que quebra num arquivo não mudado (apagar módulo que outro importa) só o CI pega. O primeiro `git diff` barra pelo `set -e` quando a lista não sai (falha fechado: nunca passa sem conferir), e cada lista dada à ferramenta leva `./` na frente (`--line-prefix=./`), para nome que começa com `-` não virar opção (E14.1161). Cada `git diff` lê a lista com `-c core.quotePath=false` (cartão I-151): nome acentuado chega à ferramenta como está, e não entre aspas com escapes octais, o nome inexistente que barrava o envio por engano. Nome com aspa, barra invertida, tabulação ou quebra de linha o git ainda põe entre aspas, e os testes não cobrem esse caso: prefira renomear o arquivo. Nome com espaço, com jeito de opção ou com colchete chega como um argumento só (cartão I-157): a abertura `set -ef; readonly IFS="${IFS#??}"` desliga o glob e deixa no IFS só a quebra de linha; é `readonly`, e não `IFS=` (a checagem de PATH lê a primeira palavra do trecho como programa) nem `export` (o IFS iria para o ambiente das ferramentas). Projeto já criado: a atualização não troca o pre-push.local, que é do projeto; copie à mão o comando acima para o `rapido` dele. O comando não leva aspa simples nem crase.

Comando próprio do projeto: ponha em outra linha do `.githooks/pre-push.local`, nunca na linha `rapido`. A abertura `set -ef` desliga o curinga do shell na linha inteira: um comando com curinga juntado a ela (um laço sobre `scripts/*.sh`, por exemplo) pode deixar de conferir e sair com sucesso, sem avisar.

Pronto completo: o comando sugerido, que o autor roda antes de entregar e o CI roda em todo PR. O rápido (lint, formatação e tipos) é o que o `forge-init` grava no `.githooks/pre-push.local`, e o pre-push o roda antes de cada envio que muda código (envio só de texto, parecer ou junção com a develop passa sem ele).

Detecção: `pyproject.toml`, `requirements.txt`, `setup.py`, `setup.cfg`

Versões: as de Python da matriz `python-version` do CI do projeto; sem matriz, a do `requires-python`. O autor roda os testes rápidos em cada uma antes de entregar (`python<X.Y>` do PATH que se diz dessa versão), um log por versão com `head=` e `rc=`; sem o intérprete, a versão não é verde.

Instalação na cópia (`forge-copia --instalar`, `instalar.json`): só com o lockfile `requirements.lock` (uma linha por pacote com `--hash`, gerado por `pip-compile --generate-hashes`); instala com `--require-hashes --no-deps` e o pacote local com `--no-deps`. Sem `requirements.lock` não instala e avisa.

Pronto existente: `tox.ini` com `[tox]` → `tox`; `pyproject.toml` com `[tool.pytest` → `python -m pytest`; `pytest.ini` com `[pytest]` → `python -m pytest`

Ele precisa rodar, e falhar se algo falhar: lint e formatação (ruff) · tipos (mypy) · testes (pytest). Reporte o resultado real.

## Código
- Dicas de tipo em toda função pública; `mypy --strict` no código novo; `# type: ignore` só com o código do erro e o motivo.
- Sem `print` esquecido (use o log); lint e formatação automáticos, e o CI falha se não passarem.
- Ambiente isolado por projeto (venv); nada instalado no Python do sistema.

## Entrega
Como a stack preenche o modelo do projeto (skill `ci-cd`, `docs/engineering/feature-flags.md` e `docs/devops/uso.md`):
- Preview: sem preview estático por padrão (`PREVIEW_PASTA` vazia); com site ou documentação gerada, a pasta que o build grava, decidida em ADR do projeto.
- Flag: lida na partida de `os.environ` ou de um arquivo versionado (`tomllib` ou `json` num `try`), que aceita só os valores esperados (`true` e `false` exatos, ou o tipo do padrão no arquivo) e devolve o valor padrão, com aviso no log, para qualquer outro valor, chave ausente ou erro de leitura; o SDK da OpenFeature é opcional e só com provedor local (em memória ou de arquivo).
- Uso: `uso.info("uso", extra={"evento": "uso", "funcao": funcao, "resultado": resultado, "duracao": duracao, "versao": versao, "dia": dia})` num log próprio do `logging` da biblioteca padrão (`logging.getLogger("uso")` com `propagate = False` e handler só dele), cujo formatador emite só os campos permitidos: sem hora do envelope (só `dia`), sem pid nem máquina e sem o filtro de contexto da requisição (sem o id dela); a OpenTelemetry é opcional, com exportador local, nunca hospedado por padrão.

## Pirâmide de testes
| Nível | Ferramenta | Quem escreve | Onde |
|---|---|---|---|
| Unitário | pytest | `python-backend` | `tests/` |
| Integração de API | pytest + cliente de teste do framework | `python-backend` | `tests/` |
| E2E | a ferramenta da ADR do projeto | `qa-engineer` | `e2e/` |

## Vermelho antes do verde e mutação
- Vermelho: `git stash push -- <arquivos de produção>` e `python -m pytest <teste>` precisa falhar; depois `git stash pop`.
- Mutação (gratuita): `forge-mutante` com o executor `unittest` quando os testes são unittest; com pytest, `mutmut` só nos arquivos do diff. A meta fica em `docs/engineering/praticas.md` e só sobe.
- Prova da entrega (META85, `forge-check entrega --mutantes <log> --pronto <log>`, etapa codigo com código): cada comando acima (mutação e pronto) roda com log que abre com o head e fecha com o rc, `git log -1 --format=head=%H > <log>` e, na chamada seguinte, `(<comando>) >> <log> 2>&1 && echo rc=0 >> <log> || echo rc=1 >> <log>`; sem os dois logs verdes no head entregue, a entrega volta antes do parecer. O log do pronto mostra testes rodados (`Ran <n> tests` ou `<n> passed`), nunca a suíte que não rodou; com spec em `tests/mutantes/` na branch, o da mutação traz a linha `forge-mutante: pedido= rev=` do head com o `spec=<sha256>` de cada spec da branch, rodada inteira (sem `--ids`).

## CI
Insumos da skill `ci-cd` para o `devops-engineer`: Python da versão do `requires-python`; cache derivado do lockfile; instalação travada (com hash); jobs na ordem lint e tipos, testes, build do pacote ou da imagem; a checagem de pareceres (`forge-check pr`) em job próprio, obrigatório para o merge e fora do `needs` dos jobs de testes, para o parecer faltando não esconder o resultado da suíte; no agregador, o job de pareceres pulado ou cancelado em PR reprova (só `success` passa; `skipped` vale fora de PR), sem `!contains(failure)`; imagem base `python` fixada por digest, em multi-stage, com usuário não root. Suíte em partes por unidade de teste, não por arquivo (`pytest-split` com pesos; só ferramenta gratuita, `R-CUSTO`), com os pesos regravados a cada release e o N da matriz igual ao do argumento da parte e ao da soma; o agregador leva o nome do check exigido e reprova perna pulada ou cancelada (as pernas têm nome livre).

### Dependabot (ecossistema de pacotes)
Copie para o fim de `updates:` do `.github/dependabot.yml` do projeto; horário, `cooldown` e grupos seguem o modelo em `templates/projeto/.github/dependabot.yml`:

```yaml
  - package-ecosystem: "pip"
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
      rotina:
        update-types: ["minor", "patch"]
      maiores:
        patterns: ["*"]
        update-types: ["major"]
    ignore: []
```
