---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-selo-branch-local
commit: b41d95fbb52a325a916c0a61fd73ed6d026758b2
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049-selo-branch-local (PR 1284, E1.720; segurança E1.762)

1.ª rodada, diff `17c9e53d..b41d95fb` inteiro (código: a guarda nova em `bin/forge-check:9144-9146`, ajuda e docstring; testes, mutantes e fragmento). Revisão estática e defensiva contra a E2 da versao-034 (C-2, casos de abuso 8 e 14), pela leitura do parecer `docs/security/brief-head-local.md`.

Gatilhos: controle do Forge afrouxado (pré-condição `commit:` da R-BRIEF no `brief selar`, bloqueio que vira aviso, R-CONFORMIDADE); decisão do dono 2026-12-06 08:00 e rótulo `afrouxa-regra` no PR.

## Provas
- ci: b41d95fbb52a325a916c0a61fd73ed6d026758b2 verde
- ci, detalhe: run 47608162275 (CI) e 47651182293 (catraca, depois do rótulo) em `success` no b41d95fb; no head 8cc061f8 (só o parecer de review a mais), `gh pr checks 1284` com tudo em `pass` salvo `bateria (espera parecer)`, que espera os pareceres (fora da linha do CI)
- testes de abuso: `python3 -m unittest tests.test_selo_e_entrega.SeloDeBranchSoLocal tests.test_etapa_do_brief.QuatroDefeitosDoScript` no b41d95fb, 26 testes OK

## Leitura
- Parecer forjado: o anexo do portão exige o `commit:` igual a um `Revisar-sha:` de brief selado do portão da branch e do pedido (`bin/forge-check:3599-3620`) e veredito não trocado; a mudança não toca isso. O selo novo só grava no registro a ponta local de quem sela; não cria parecer nem libera o `pr`.
- Revisar-sha de outro head: a ponta selada é a mesma ref que a guarda leu (`sha_a_revisar` sobre `refs/heads/<branch>`, sem publicada). Depois do envio, ponta divergente reprova pela ancestralidade e ponta com código a mais sai `desatualizado` no `forge-check pr` (que lê `origin`; abuso 14 segue coberto por `tests/test_etapa_do_brief.py:599`).
- Prova da ausência: só o `git ls-remote` conferido, com o casamento exato do ref (`bin/forge-check:9086-9098`); sem rede segue reprovado (teste `test_sem_rede_o_remoto_nao_conferido_segue_reprovado`, que mata o mutante da guarda em `tests/mutantes/v049-selo-branch-local.json`). Branch atrás no remoto e etapa `pr` seguem reprovadas (testes da mesma classe).
- Portão sem o código: `forge-copia clone --revisao` com a branch só local falha fechado (`bin/forge-copia:162-163`): sonda local, origem com `melhoria/x` só local, saiu "não criei melhoria/x: nenhuma destas refs existe no clone: origin/melhoria/x; apaguei a cópia", rc diferente de 0. Isso refuta a premissa do A2 do review (não parte de `origin/develop`); o custo é de disponibilidade, não de integridade.
- Saída: o aviso imprime a branch por `caminho_impresso`, sem caractere de controle.

## Achados
- A1 (recomendado) bin/forge-check:4602 · não explorável: o parecer novo copia o Revisar-sha sem conferir que ele existe no clone do portão; selado só local e enviado depois por um ancestral mais velho, o revisor leria outro head. Pede erro do revisor (o diff do sha falha); cartão: conferir o sha no clone.

## Detalhe dos achados
A1: evidência `bin/forge-check:4590-4603` (`commit_do_parecer_novo`) e `bin/forge-copia:155-165` (o clone de revisão nasce no head remoto, sem comparar com o `Revisar-sha:`). Caminho: selo com a branch ausente (agora aceito), alguém envia um ancestral mais velho R, o portão clona R e grava `commit:` da ponta L; quando L chega, o `pr` aceita. Exige que o revisor escreva sobre um sha que o clone dele não tem, contra o brief; não há ganho de atacante externo. Severidade baixa. Correção mínima: `forge-check parecer novo` (ou o `forge-copia --revisao` com o sha) recusa quando o `Revisar-sha:` não é o `sha_a_revisar` do HEAD do clone. Esforço P. Dono: tech-lead, por cartão depois do merge.

## Riscos aceitos e ferramentas
Nenhum risco aceito por este parecer; o afrouxamento é decisão do dono (2026-12-06 08:00) com o rótulo no PR. Ferramentas: leitura do diff, os testes acima e a sonda local do `forge-copia`. Lacunas no PATH não conferidas como necessárias: o delta não traz segredo, dependência nem workflow.
