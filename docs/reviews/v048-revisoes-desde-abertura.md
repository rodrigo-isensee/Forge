---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-revisoes-desde-abertura
commit: 1e4638c8d268927b7e7972b67c05d2c08a88be77
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (revisões começam quando o pedido abre, PR 1090, 1ª rodada, E14.971)

- ci: 1e4638c8d268927b7e7972b67c05d2c08a88be77 verde

## Achados
- A1 (recomendado) skills/fluxo-do-pedido/SKILL.md:29 · "head final" pode ser lido como o head com os commits de parecer; o portão usa o código revisado (`commit:` = Revisar-sha, R-REVIEW, G3.7). Sugestão em cartão: "head final do código".

## Parecer
Aprovado. Li só o diff contra a develop (Base-sha 8ed2ca2a): `skills/fluxo-do-pedido/SKILL.md`, `tests/config.json` e `changelog.d/v048-revisoes-desde-abertura.md`.

Passo 1: a frase nova diz que as três revisões começam na abertura e que vale o parecer do head final. Ela não troca nenhum portão. Nada em `bin/`, `hooks/` ou `docs/regras/` muda, então o `forge-check pr`/`classe` e a catraca seguem exigindo o parecer no `commit:` do head revisado. O portão não afrouxou: começar cedo só antecipa a leitura, e o veredito continua preso ao head final. Um invariante novo em `tests/config.json` protege a frase, e ele bate com o texto (o commit 1e4638c8 alinhou os dois).

Compactação, frase por frase:
- "movido inteiro e sem mudar palavra" e "Movido inteiro da skill `falar-com-o-dono` (diretriz 25)." contavam a origem do texto e não eram regra. A regra da diretriz 25 ("nenhuma regra sai; ...") ficou na linha 8. Depois desta mudança, "sem mudar palavra" seria falso.
- "Demanda com interface" virou "Interface". O gatilho do `ux-designer` é o mesmo.
- "Versão com 20 itens (diretriz 34)" virou "Versão (diretriz 34)". Os 20 itens, quem marca e o aviso numa linha ficaram. O invariante "## Versão com 20 itens" é de `ritmo-e-corte.md`, que não muda.
- O passo 4 ficou igual: o commit 1e4638c8 devolveu o "nela" que o mutante M9 da v0479 confere.

Procurei os trechos removidos em `tests/`, `bin/`, `scripts/`, `agents/`, `skills/` e `docs/regras/`. Nenhum teste ou invariante dependia deles.

O diff é só documentação e configuração, sem linha de código nem guarda. Não há mutante a declarar, e o tamanho (H1) não se aplica. O fragmento de changelog tem o nome da branch sem prefixo.

Ferramentas: `forge-testes --listar` pede a suíte completa porque `tests/config.json` mudou, e ela é a do CI acima (todos os checks verdes no 1e4638c8, fora `bateria (espera parecer)`). À mão, rodei só os testes afetados: `test_orcamento_instrucao`, `test_jarvis_nucleo` e `test_governanca` deram 108 OK, e `test_forge -k invariante` deu OK.
