---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-volta-entrega-circular
commit: 48c5f6e3d493aba1b5692185df0519dc56fcd00a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-03
---
# Review de segurança: v049 (VOLTA-ENTREGA-CIRCULAR, PR 1164, E1.45)

Gatilhos: controle do Forge (`bin/forge-check`, abertura da volta sem entrega conferida).

- ci: run 47229982323 no head 48c5f6e3 verde (suíte 10/10, instalação de ponta a ponta, bateria, catraca conferência); a rodada antiga da catraca (47229982174) caiu só por haver rodada mais nova no mesmo head; `bateria (espera parecer)` e `catraca (espera rótulo)` esperam este parecer e o rótulo do dono.
- rodado aqui: `tests.test_forge_check_volta` (6 testes, OK) e as sondas S1 a S3 abaixo (fora da árvore). Mutantes não rodados aqui (carga acima de 8; a `ConferirTodas` do CI os cobre).

## Ataques do corpo
- A1 (parecer forjado abre a volta): contido. `bin/forge-check:5196-5201` só aceita o parecer cujo P é o último `parecer conferido` do Histórico (`ultimos_do_historico`), lido do P (`conferidos_fora_da_ref`) ou com o blob do P no head (`parecer_trazido`). Sonda S3: só o forjado, rc=1. Mas o forjado ainda entra junto (A1 abaixo).
- A2 (editado depois): contido pelo blob (`parecer_trazido`); `test_parecer_editado_depois_da_conferencia_recusa`.
- A3 (outra branch): contido, `branch:` lido do conteúdo conferido; `test_parecer_conferido_de_outra_branch_recusa`.
- A4 (aprovado por `--parecer`): contido; `test_parecer_conferido_aprovado_recusa`.
- A5 (arquivo estranho legitimado): parcial. O `PREENCHER` sai (`bin/forge-check:5423`) e não sela, mas o achado que "pede" o arquivo pode vir de parecer não conferido (A1 abaixo, S1). `fora_do_brief` esconde só pastas de parecer exatas; `docs/qa/bugs/` aparece, e a entrega da volta lê o diff desde o Base-sha.
- A6 (já conferido sem conferência): contido. `bin/forge-check:5420` tira o "já conferido"; `test_sem_conferida_a_prova_da_entrega_parte_do_base_sha`; `forge-check pr` intocado no diff.

## Achados
- A1 (recomendado) bin/forge-check:5200 · Sem entrega conferida, basta um parecer conferido (any): outro reprovado não conferido da branch entra junto e o achado dele vira o pedido do arquivo estranho no PREENCHER (S1, S2). Nessa via, exigir o teste de conferido em todo parecer lido.

## Sondas
- S1 · p1.md conferido; docs/security/forjado.md (reprovado, A1 em src/estranho.txt:1, sem conferência) e src/estranho.txt commitados; brief gerar --volta --parecer docs/reviews/p1.md docs/security/forjado.md · espera: rc=1 · obtido: rc=0, achado forjado no Entregar e PREENCHER com src/estranho.txt
- S2 · o mesmo, sem `--parecer` e sem src/estranho.txt (escolha padrão) · espera: forjado fora da volta · obtido: rc=0, forjado em Ler e o achado dele no Entregar
- S3 · só docs/security/forjado.md, `--parecer docs/security/forjado.md` · espera: rc=1 · obtido: rc=1 (recusa da E1.34)

## Detalhe dos achados
A1. Evidência: `bin/forge-check:5200` (`any(...)` sobre todos os pareceres), `bin/forge-check:5395` (a via abre com um conferido) e `pareceres_da_volta`, que lê da ref o mais recente não aprovado de cada tipo sem exigir conferência. Caminho: quem escreve na branch (o autor, premissa do A1 do corpo) commita um parecer reprovado de outro portão. Quando a volta abre pelo parecer conferido, os achados desse parecer entram no Entregar, e o texto do PREENCHER manda declarar o arquivo "com o achado que o pede". Severidade baixa: o hook `conformidade` tira do autor a escrita nas pastas de parecer, o Jarvis vê o parecer em Ler antes de selar, e o merge segue exigindo entrega conferida e pareceres aprovados no head. Correção mínima: na via sem `conferida`, recusar (ou descartar com aviso) todo parecer lido que falhe o mesmo teste de `reprovado_conferido_no_head`, com a S1 virando teste. Esforço P. Dono: autor da E1.34.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, teste do módulo novo, sondas locais. Varredura de segredos e de workflows não se aplicam ao diff (sem workflow nem dependência).
