---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutacao-no-ci
commit: eab99886961850cabf050745037d7545b35a0be8
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (E1.2171, PR 1447, revalidação da volta 4)

Gatilhos: CI/workflow (lista das specs e agregador do check exigido), controle do Forge (guarda F6 `partir_o_ci`/`quem_roda_o_mutante`, spec v046 dos mutantes do CI).

Delta lido (`forge-check parecer delta`, e8bff49d..eab99886): nenhum arquivo do domínio; relido por ser controle do Forge marcado fora do domínio, `tests/test_suite_partes.py` (`partir_o_ci` com o bloco sem id visível como `<sem id N>`; S10 e S11 no subTest da F6). O resto do intervalo são pareceres (qa e o meu anterior). Revisão feita em paralelo à do tech-lead sobre o mesmo delta, por ordem do dono.

- ci: eab99886961850cabf050745037d7545b35a0be8 (head do PR) verde: 23 checks em pass e 5 em skipping, `instalação (python 3.14)` e `mutação (specs do diff) (tests/mutantes/v046-ci-lote-e1.json)` em pass; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.

Contagem por severidade: crítica 0 · alta 0 · média 0 · baixa 0. Veredito: aprovado (A4 corrigido: a dimensão "forma da linha do id" fica fechada por construção).

Estado dos anteriores:
- A1, A2, A3: corrigidos (rodadas anteriores; sem mudança no delta).
- A4: corrigido. `tests/test_suite_partes.py:581-586` aplicam a correção mínima pedida: o bloco partido cujo id o `re.match` não lê, e que não é vazio nem só comentário, entra como `<sem id N>`, e a F6 passa a vê-lo. No head, S10 dá ['mutacao', '<sem id 17>'] e S11 dá ['mutacao', '<sem id 16>'] (subTest em `:827-834`). O ci.yml real segue em ['mutacao']. `FiacaoDoCI` e `tests.test_ci_mutacao_job` rodaram no head: 31 testes, OK. Só o bloco 0 (o que vem logo depois de `jobs:`) ainda pode ser descartado por começar com `#`. Para esconder conteúdo ali, o primeiro job precisaria de um recuo maior que o dos irmãos de 2 espaços, o que é YAML inválido. Se todos os jobs tiverem outro recuo, nada se parte e o arquivo inteiro vira `<sem id 0>`, ou seja, falha fechado.

## Resposta à pergunta do dono (a saída é a F6 ler a árvore por `yaml.safe_load`?)
Ainda há formas que escapam, mas nenhuma é da dimensão do A4, e as duas estão fora do delta (G1.2, cartões abaixo). `yaml.safe_load` fecha só uma delas, o alias (S12), e não fecha a indireção no shell (S13), porque a busca por `forge-mutante` continua sendo por texto, agora no valor. Além disso, os testes do Forge usam só a biblioteca padrão: nenhum arquivo em `tests/`, `bin/` ou `scripts/` importa `yaml`, e o PyYAML não é dependência declarada. Por isso a saída proporcional não é o `yaml.safe_load`. A F6 deve falhar fechado no alias, com regex da biblioteca padrão. A indireção no shell fica com o review do diff do `ci.yml` (R-REVIEW), que é o controle real dessa forma. Nenhuma guarda textual a fecha.

## Sondas
- S12 · ci.yml com `    steps: &passos` no job `mutacao` e `  mutacao2:` / `    runs-on: ubuntu-26.04` / `    steps: *passos` antes de `  agregador:` · espera: o job novo listado · obtido: ['mutacao'] (o `yaml.safe_load` dá ['mutacao', 'mutacao2'])
- S13 · ci.yml com `  mutacao2:` / `    runs-on: ubuntu-26.04` / `    steps:` / `      - run: b=bin/forge-; ${b}mutante tests/mutantes/*.json` antes de `  agregador:` · espera: o job novo listado · obtido: ['mutacao'] (o `yaml.safe_load` com busca no valor também dá ['mutacao'])

## Cartões (fora do delta, G1.2; não bloqueantes)
- Alias no conteúdo do job (S12; repete o cartão da volta 3, agora com sonda). Proposta: a F6 recusa valor com alias `*<nome>` dentro de `jobs:`, por exemplo assim: `assertNotRegex(resto, r"(?m)^\s+(?:- )?[^#\n]*:\s+\*[A-Za-z0-9_-]+\s*$")`. Também cabe recusar `<<:`. Dono: qa-engineer. Severidade baixa: o job não tem segredo, e o custo é só tempo de CI.
- Indireção no shell (S13, dimensão nova: a forma do comando). Nenhuma leitura textual nem de árvore a fecha. Proposta: registrar a dimensão na matriz da F6 como coberta pelo review do `ci.yml` e não acrescentar regex. Dono: tech-lead.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: `forge-check parecer delta`; sondas locais S10 a S14 (`quem_roda_o_mutante` com o ci.yml alterado, conferidas contra `yaml.safe_load`; S14, a chave `mutacao` duplicada, dá ['mutacao'] nas duas leituras, porque a última vence, e não escapa); `FiacaoDoCI` e `tests.test_ci_mutacao_job` no head; `gh pr checks`. Ausentes no PATH (lacuna, R-CUSTO): zizmor, actionlint, gitleaks.
