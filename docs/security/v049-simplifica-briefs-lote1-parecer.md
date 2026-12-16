---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-simplifica-briefs-lote1-parecer
commit: 1f6fae5402704d213f962518cdb7ec1978ccd037
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-16
---
# Review de segurança: v049 (E1.2507, PR 1559)

Escopo: o diff de `32744177` a `1f6fae54` (texto de `skills/checagem-do-brief/por-tema.md:9`, `skills/briefs-e-conferencia/envio-de-parecer.md:17` e o fragmento do changelog). Pergunta da etapa: a prova nova (`forge-check docs` mais a linha `ci:`) deixa um parecer aprovado passar sem CI, ou tira controle de autoria, validade ou forja? Resposta com evidência própria: sim no caso do CI pendente; e tira, antes da conferência, as linhas de validade e de forja.

## Gatilhos
Gatilhos: controle do Forge (prova do parecer nos briefs dos portões, PARECER-LE-O-CI, FC-PR-PARECER-FORJADO)

## Achados
- A1 (bloqueante) skills/checagem-do-brief/por-tema.md:9 · O caso "CI do commit: pendente" vale para aprovado; a prova vira forge-check docs, que não cobra a linha `- ci:` (S1), e a "linha ci: lida na hora" não exige verde. O pr --previo recusa esse aprovado (bin/forge-check:2635). Tirar o aprovado desse caso.
- A2 (bloqueante) skills/checagem-do-brief/por-tema.md:9 · Nos outros 3 casos o docs não confere parecer fora do HEAD (S2), commit: desatualizado, blob do conferido nem pareceres divergentes (forja, bin/forge-check:2649); o texto antigo cobrava isso antes do QA. Afrouxar é do dono (R-DECISAO); fica o pr --previo com o esperado por caso.
- A3 (recomendado) skills/briefs-e-conferencia/envio-de-parecer.md:17 · Proposta em patch sem PR não tem CI nem publicar (pede PR aberto): "mais a linha ci: lida na hora" não se cumpre ali. Dizer a prova desse caso (sem linha ci:, com a do autor).

## Sondas
- S1 · forge-check docs <cópia> com parecer tipo review, parecer aprovado, commit 1f6fae54, sem a linha `- ci:` · espera: violação da linha ci, como no pr (bin/forge-check:2635) · obtido: docs: ok, rc=0
- S2 · parecer de segurança aprovado, não commitado; forge-check docs --base develop e forge-check pr v049 --previo --base develop · espera: docs aponta o parecer fora do HEAD · obtido: docs rc=0; pr rc=1 "ausente no commit (HEAD)"

## Detalhe dos achados
**A1.** Evidência: `por-tema.md:9` lista "CI do `commit:` pendente" entre os 4 casos sem restringir o veredito; `envio-de-parecer.md:17` repete. `cmd_docs` (`bin/forge-check:477`) só roda `validar_documento`, `conferir_criterio`, `problema_do_pedido` e `fora_do_delta`; a linha `- ci:` só é cobrada em `suite_do_parecer` (`bin/forge-check:2622-2635`), chamada pelo `pr`, também no `--previo` (`bin/forge-check:2574`). Caminho de ataque: um portão (erro ou instrução injetada no contexto) emite `aprovado` sem ter lido o CI verde no Revisar-sha; o PQ do brief passa com `docs rc=0` e a leitura do CI pendente; o Jarvis recebe um aprovado "provado". O merge segue barrado pelos checks exigidos, então não há merge sem CI; o que cai é a camada do relatório que impede aprovar sem CI (PARECER-LE-O-CI, `R-REVIEW`). Severidade: média (controle do Forge afrouxado no texto). Correção mínima: o caso "CI pendente" só para veredito reprovado; aprovado com CI pendente não se emite (espera o CI). Esforço P. Dono: autor da skill (`tech-lead`).

**A2.** Evidência: com veredito reprovado, o `pr --previo` lista junto do `rc=1` as linhas de parecer ausente do HEAD (S2), `commit:` desatualizado, blob diferente do parecer conferido e pareceres divergentes (`cmd_pr`, `bin/forge-check:2334-2420`); o `docs` não confere nenhuma. A divergente é a guarda contra o aprovado forjado em outro arquivo da pasta (`bin/forge-check:2649`). Caminho de ataque: um segundo arquivo aprovado na pasta do portão, ou o parecer não commitado, passa a prova da revalidação e só aparece na conferência ou no fechamento. Severidade: baixa no impacto (a conferência e o `forge-fechar` seguem rodando o `pr`), mas tira o "antes do QA" que o texto antigo garantia, sem decisão do dono. Correção mínima (a A4 do review, que eu subscrevo): manter `forge-check pr <pedido> --previo` nos 4 casos e escrever o esperado por caso (`rc!=0` e a única violação é a do caso: `parecer: reprovado`, ou a linha `ci:` ausente). Esforço P. Dono: `tech-lead`.

Nota sobre o review (`180ec1d0`): a autoria do arquivo commitado no `pr` lê `.forge/run/autoria.jsonl` da raiz principal (`bin/forge-check:2352` e `2400`); numa cópia de `forge-copia clone` o registro não existe e a checagem fica dormente (conferido nesta cópia: `autorias` devolve None). A autoria do parecer segue cobrada no `forge-check parecer publicar` (M9.1, `bin/forge-check:4890`), que a troca não toca. A perda real é a de validade e forja da A2, não a de autoria.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática de `bin/forge-check`, sondas locais com `forge-check docs` e `forge-check pr --previo` nesta cópia, `gh pr checks 1559`. CI do head `f0ab4bd9` (só pareceres depois do Revisar-sha) concluído e verde fora `bateria (pareceres)` e `bateria`; suíte inteira só no CI. Sem varredura de segredos a fazer: o diff é texto de skill.
