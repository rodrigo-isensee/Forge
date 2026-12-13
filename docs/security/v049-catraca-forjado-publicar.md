---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-forjado-publicar
commit: 178edb02058d6b15011ae90f8475ff7f909680a2
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-13
---
# Review de segurança: v049 (E1.1745, PR 1365, revalidação por delta)

- ci: 178edb02058d6b15011ae90f8475ff7f909680a2 verde

Gatilhos: controle do Forge (envio e publicação de parecer de portão, ADR 0019 CA3)

## Delta lido
`forge-check parecer delta` de `4877e92c..178edb02`, sem o que veio da develop 8dfdee79. No domínio: `bin/forge-testes` e `skills/briefs-e-conferencia/envio-de-parecer.md`. Fora: `tests/test_publicar_sonda_s1.py`. Contra a develop, `bin/forge-testes` só soma `test_publicar_sonda_s1` ao plano de `bin/forge-check` (`bin/forge-testes:180`): o plano fica maior, nenhum teste sai dele. Depois de 178edb02 não há commit no PR (`headRefOid` = 178edb02).

## Achados anteriores
A rodada de 4877e92c saiu sem achado. A nota sobre o commit ancestral foi atendida pela develop (PR 1412). `fora_de_parecer` (`bin/forge-check`, chamado por `aceito_no_publicar`) só aceita o intervalo `x..head` quando `x` é ancestral do head, nenhum commit é merge e todo arquivo está na raiz de uma pasta de parecer. Ficam de fora a subpasta e `docs/security/aceites/`.

## Os dois itens dados como resolvidos
- **A1 do review (portões em paralelo):** resolvido pela develop (PR 1412). `tests/test_publicar_sonda_s1.py` rodado na cópia: 2 testes OK. O head com parecer de outro portão é aceito e grava; o head com código depois de `x` é recusado e nada fica gravado.
- **A1 do QA (autoria em clone):** resolvido no código pelo PR 1417. `autorias_do_publicar` (`bin/forge-check:1576-1592`) lê, para clone da área, só a pasta de controle, nunca o `.forge/run` do clone. Recusa link e registro rastreado pelo git. Outra cópia do Forge não tem registro. Fica uma frase desatualizada em `skills/briefs-e-conferencia/envio-de-parecer.md:8` ("em cópia de `forge-copia clone`, o `publicar` recusa por autoria"). Ela erra para o lado fechado: o agente relata recusa em vez de publicar. Não há caminho de ataque, então não é achado de segurança. Fica como nota para o `tech-lead` (exatidão do texto).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura estática do delta, de `fora_de_parecer`, `aceito_no_publicar` e `autorias_do_publicar` no head. Rodei o teste da sonda S1. CI lido pelos check-runs de 178edb02: todos concluídos e verdes, fora `bateria (espera parecer)`, que espera este parecer.
