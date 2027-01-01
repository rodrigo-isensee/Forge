---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-rascunho-no-brief
commit: 75fb5e81631d51e8a48695a24045e371464cb448
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052 E900.1348, PR 2037 (rascunho no primeiro commit)

Lido: o diff inteiro de `6405e843401b0e7b7f8ed76587f17d6d5440ac37` a `897f3cc8f02822e7aeafe76e32b7fb06c57e9b06` (5 arquivos: texto fixo do brief, guia, changelog, teste e spec de mutação). O head deste parecer só acrescenta o merge da develop `09edac6ee609e39d2ae9f36a74481c164a04fc41`: o diff contra a develop tem o mesmo patch-id antes e depois.

- ci: 75fb5e81631d51e8a48695a24045e371464cb448 verde

Gatilhos: controles do Forge (`bin/forge-check`, caminho de `PROTEGIDOS` em `tests/catraca.py`)

afrouxamento real: não. O alcance do invariante `Não abra PR para ver o CI` diminuiu (o PR da entrega pode nascer antes dela), por ordem do dono de 30/12, mas ele guarda o número de rodadas de CI, não uma prova do merge. Risco: mais rodadas de CI por entrega se o autor enviar commit a commit.

## Achados

## Sondas

## Detalhe dos achados
Nenhum achado. O que foi conferido:

- **Provas pedidas ao autor (`bin/forge-check:12302`).** Comparação palavra a palavra da linha do CI: só entra a ordem de abrir o rascunho. Seguem o `gh pr checks` no head entregue, concluído e verde, a conferência da entrega pelo CI e a frase de que conferência e merge exigem o CI verde.
- **Prova pendente sem PR (`bin/forge-check:12306`, usada em `:12739`).** A nota ficou mais curta e continua presa à branch sem PR na hora de gerar o brief. A condição não mudou, e a nota agora diz que a pendência acaba quando o PR abre.
- **Revisão (`hooks/parecer.py:1007`, `:1154`).** O rascunho já passava sem parecer antes deste PR; sair do rascunho e mesclar seguem exigindo o parecer. O hook não está no diff, e o guia (`docs/fechamento-integrador.md:33`) repete que o merge exige pareceres, checks e rótulo no head final.
- **Segredo (`.githooks/pre-push:234`).** A varredura roda em cada envio da branch, com ou sem PR. Abrir o rascunho exige a branch já enviada, então não cria caminho que pule a varredura; o CI a repete no PR, agora mais cedo.
- **Invariante (`tests/config.json:122`).** O arquivo não mudou e o trecho continua no guia, limitado ao PR descartável além do da entrega.
- **Fora do Forge.** O brief de projeto não recebe a ordem; o teste novo confere isso.
- **Conteúdo público.** O diff não traz segredo, caminho pessoal nem dado pessoal (`scripts/verificar-contribuicao.sh`: sem achados).

Teste do diff, rodado nesta cópia no head lido, antes do merge da develop: `tests/test_brief_rascunho_primeiro_commit.py`, 4 testes, todos passaram. A mutação da spec do diff passou no CI deste head.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, `scripts/verificar-contribuicao.sh`, `gh pr checks` e o teste acima. Nenhuma varredura de dependência: o diff não toca dependência nem workflow.
