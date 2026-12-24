---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-esperar-estado-espera
commit: f0a7d68d29079bb9954791390ccaef4d23c8f4ad
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v052-esperar-estado-espera (PR 1733, E900.38)

Gatilhos: nenhum (classe C: skill `esperar-estado`)

- ci: f0a7d68d29079bb9954791390ccaef4d23c8f4ad verde

afrouxamento real: não. A skill só lê o PR; os checks exigidos na `develop` seguem os mesmos e nenhum hook, regra com ID ou workflow muda. As frases tiradas da `SKILL.md` foram para `envio-longo.md`.

## Achados
- A1 (recomendado) skills/esperar-estado/SKILL.md:22 · não explorável: o laço descarta o código do `gh`, e um resultado que o `awk` não conhece sai `checks:0`. Hoje o `gh` só dá os cinco resultados previstos. Mandar o desconhecido para 1, aqui e em `envio-longo.md:63`.
- A2 (recomendado) skills/esperar-estado/SKILL.md:30 · não explorável: entre duas etapas do CI, com o rótulo por vir, a lista pode não ter ainda o check seguinte, e o laço sai `checks:3`, lido como "testes verdes". O merge segue barrado. Dizer na linha que o `3` pede conferir os exigidos.

## Sondas

## Respostas do brief
- **O laço roda algo vindo do nome do check ou do PR? Não.** O programa do `awk` é literal e recebe a lista só pela entrada padrão; `$s` só é comparado num `case`, sem ser impresso nem avaliado; `$c` é numérico; `$e` é o estado do PR e sai entre aspas. Nome com sintaxe de comando, aspas e `%` foi lido como texto, nos dois laços.
- **Leva a relatar verde com check pendente ou vermelho?** Com o check na lista, não: pendente de verdade segura o laço (8), falha ou cancelado dá 1, saída vazia ou só de erro dá 1, e só `bateria`, `bateria (pareceres)` e os nomes de espera dão 3. A ressalva é o check que ainda não entrou na lista (A2).
- **Leva a mesclar?** Não. Nenhuma linha da tabela manda mesclar: o `3` manda relatar. A `develop` exige `bateria`, `bateria (python 3.14)` e `catraca` no servidor, fora do alcance da skill.
- **Prazo:** 20 repetições e depois relatar os pendentes; o prazo vencido nunca vira verde.

## Detalhe dos achados
- A1: severidade informativa, esforço P, dono `tech-lead`.
- A2: severidade informativa, esforço P, dono `tech-lead`. O `forge-vigiar-ci`, caminho preferido da sessão principal, já confere os exigidos pelo nome.

## Provas e ferramentas
- CI do head: suíte (10 partes), mutação da spec do PR, instalação e catraca verdes; só `bateria` espera o parecer.
- Rodado aqui: `tests.test_esperar_estado` (25 testes, OK) e uma sonda local do `awk` com 11 entradas em dois locales; o programa é idêntico nos dois arquivos.
- Riscos aceitos: nenhum. Ferramenta que faltou: nenhuma.
