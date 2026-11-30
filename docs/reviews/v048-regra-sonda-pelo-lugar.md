---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-regra-sonda-pelo-lugar
commit: ef1fefb748b2917d71194891b20741dcd513a3f9
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: v048 (PR 1047, regra da citação pelo lugar, 1ª rodada, E14.709)

Revisor: tech-lead, não o autor. Diff lido por inteiro (`b8a052cd..ef1fefb7`, 4 arquivos: `docs/regras/R-BRIEF.md`, `skills/briefs-e-conferencia/autor-ate-o-merge.md`, `tests/config.json`, `changelog.d/v048-regra-sonda-pelo-lugar.md`).

- ci: ef1fefb748b2917d71194891b20741dcd513a3f9 verde

Runs do `Revisar-sha`: CI 46401029171, Catraca 46401029176, Espera 46401029417 e Obsoletas 46401029247, todos `completed success`.

## Checagens
- Escopo (E14.699, DECISÃO DO DONO de 30/11 06:56, B): a regra entra em `R-BRIEF` (linha 14), no ponto da skill `briefs-e-conferencia` que trata da volta e da cópia literal dos pareceres (`autor-ate-o-merge.md:11`, PAR-P1) e fica presa por três invariantes novos em `tests/config.json`. Nem mais, nem menos: o texto limita o desvio ao caso em que a cópia esbarra numa trava do selo e mantém o literal fora dele.
- Encurtamento de `R-BRIEF.md:13-14` (tirou "(sha256)" e as flags do `brief gerar`): sem perda; o selo sha256 segue no frontmatter (`verificada_por`, linha 4) e as flags seguem em `skills/briefs-e-conferencia/SKILL.md:11`. Os invariantes antigos da regra continuam no texto (CI verde).
- Tamanho (H1): zero linha de código; só regra, skill, configuração de teste e changelog. Sem guarda mudada: sem mutante a declarar.
- Regras da fábrica: `R-NEUTRO` (nada de projeto), `R-CUSTO` (nada pago) e fragmento em `changelog.d/` presentes; o diff não afrouxa invariante (só acrescenta).
- Commit único, Conventional Commits em português, com a etapa.
- Parecer de segurança (1b59e04d, aprovado, A1 recomendado) citado sem refazer.

## Achados
- A1 (recomendado) skills/briefs-e-conferencia/autor-ate-o-merge.md:11 · a regra ainda não tem caminho na ferramenta: o selo da volta exige o literal (bin/forge-check:5168 "falta achado", :5173 "falta sonda"), e o brief que só cita a sonda pelo lugar reprova; cartão para a conferência aceitar a marca pelo lugar lendo o parecer da --ref.

## Parecer
Aprovado. O PR registra a decisão do dono como pedido em E14.699, com a regra em `R-BRIEF`, o detalhe na skill e o texto preso por invariante; CI do `Revisar-sha` verde.

A1 (recomendado): `autor-ate-o-merge.md:11` · hoje a regra descreve um desvio que a conferência da volta recusa (`conferir_volta` cobra a sonda com a entrada igual à do parecer), então o primeiro caso real vai bater no selo e voltar ao dono. Sugestão: cartão depois do merge para a conferência aceitar a citação pelo lugar (arquivo, `commit:`, `S<n>`/`A<n>`) resolvendo a entrada no parecer da `--ref` e mantendo a cobrança de `sondas_no_corpus` (casa com o A1 da segurança). Severidade: recomendado; a decisão B pediu só o texto e o invariante.
