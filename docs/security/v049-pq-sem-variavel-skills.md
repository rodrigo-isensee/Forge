---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-pq-sem-variavel-skills
commit: f2f9474b5a327441d154ba6b7f3b51561930a774
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-13
---
# Review de segurança: v049-pq-sem-variavel-skills (E1.1852, PR 1445)

Diff `506a8c88..f2f9474b`, 3 commits (`8a1c44cf`, `f4f5831d`, `f2f9474b`): o teste `tests/test_pq_sem_variavel_skills.py`, três entradas em `bin/forge-testes` (`:179`, `:212`, `:285`), a spec de mutantes e o fragmento do changelog. Depois do f2f9474b, só o `aee7bb4e` (parecer de review, `docs/reviews/`). Sem workflow, dependência nem segredo; o hook `conformidade` não muda.

## Gatilhos
Gatilhos: guarda de controle do Forge (teste que decide se o texto da skill passa pelo hook `conformidade`) e mapa de testes dirigidos (`bin/forge-testes`).

Contagem por severidade: 0 crítica, 0 alta, 0 média, 0 baixa, 1 informativa (A1).

## Ataques
- **(1) Variável escondida por outra grafia.** Sondas num arquivo novo na cópia da pasta, pelas funções do próprio teste (`comandos` e `recusas`). Chaves (`${TMPDIR}`), aspas (`"$TMPDIR"`), crase dupla e fim de linha CRLF: extraídas e recusadas pelo hook (fechado). Espaço inseparável no lugar do espaço: não extraída (`:43` só conta o espaço comum), mas o shell também não separa palavras por ele, então a linha copiada não forma o comando recusado (sem caminho). Bloco cercado por `sh`, `shell`, `console`, `Bash`, `bash ` (espaço depois), sem linguagem, `~~~bash` ou recuado em 4 espaços: **não extraído** (`BLOCO`, `:29`, só casa `` ```bash\n ``). A pasta hoje só tem `` ```bash `` (`SKILL.md:21`, `:45`; `envio-longo.md:30`, `:50`): a brecha está latente (A1).
- **(2) Guarda que passa com texto vazio ou skill ausente.** SKILL.md vazia ou pasta ausente: 0 linhas, e o `assertGreaterEqual(..., 6)` (`:92`) reprova; sem SKILL.md, o `test_c` dá erro, não verde. Hook quebrado que libera tudo (o hook libera no erro interno): o `test_b` (`:97`) exige a recusa da forma com `$TMPDIR` e fica vermelho. Hook que cai com saída diferente de 0 conta como recusa (`:77`), falha fechada. A saída 0 com `permissionDecision: ask` só existe no perfil iniciante e para reset, clean, rebase e afins, fora dos comandos desta skill. Fechado.
- **(3) Mapa do forge-testes desviado ou encolhido.** Comparei o plano `--listar` da base e do head para os 158 arquivos versionados de `bin/`, `hooks/`, `skills/`, `scripts/`, `.githooks/`, `tests/catraca.py` e `tests/config.json`: nenhum teste sai de nenhum plano; 33 caminhos ganham só `test_pq_sem_variavel_skills`. A regex de `:285` não muda (só a tupla cresce), e o módulo entra em `FORGE_CHECK` e `RODAM_OS_HOOKS` sem tirar nada. Fechado.

## Achados
- A1 (recomendado) tests/test_pq_sem_variavel_skills.py:29 · não explorável: o hook segue recusando no uso. A guarda só lê bloco cercado por bash; bloco sh, shell, console, sem linguagem, com til ou recuado passa sem ir ao hook. Ler toda cerca (bash, sh, shell, console, sem linguagem, til) e o recuo, com sonda no test_b.

## Sondas

## Detalhe dos achados
A1: evidência `tests/test_pq_sem_variavel_skills.py:29`. Caminho: quem edita a skill escreve o comando com `$TMPDIR` ao lado do envio num bloco `sh` e a guarda fica verde; no uso, o hook recusa e o agente perde uma volta. Não há ganho para quem ataca (o controle é o hook, que não muda), só a regressão de texto que a guarda quer evitar. Severidade informativa. Correção mínima: a regex de bloco aceita toda cerca (`` ``` `` com ou sem linguagem, `~~~`) e o bloco recuado, e o `test_b` ganha uma sonda por cerca. Esforço P. Dono: o autor do E1.1821, por cartão.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Teste novo rodado na cópia: 3 testes OK. Suíte pelo CI do head (run 49150048971: suíte 1 a 10, bateria, verificações longas, instalação, python 3.14, teto de pulados e catraca verdes).
- ci: f2f9474b5a327441d154ba6b7f3b51561930a774 verde

Ferramentas: leitura estática do diff, sondas locais com as funções do teste e comparação do `forge-testes --listar` base e head. Sem varredura de segredo nem de dependência: o diff não traz segredo, dependência nem workflow.
