---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-seg-recomendado-fontes
commit: 6ac0e9211dfdc7bfc95d06b4f80bb4969583a071
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (E14.455, PR #1020, 1.ª rodada)

Escopo lido: `git diff 1e2ac345..6ac0e921` (5 arquivos: `docs/regras/R-SEGURANCA.md`, `skills/briefs-e-conferencia/autor-ate-o-merge.md`, `agents/security-engineer.md`, `tests/test_achado_teto_doc.py`, fragmento em `changelog.d/`). Classe C (controle do Forge em `docs/regras/`). Referência: passo 6 de `agents/jarvis.md` e a decisão C do dono de 2026-11-28 11:47 (gravada em `docs/pedidos/v0481.md`).

- ci: 6ac0e9211dfdc7bfc95d06b4f80bb4969583a071 vermelho (run 46282012051: suíte parte 3/5 e parte 5/5 falham; o resto verde fora `bateria (pareceres)`, `bateria` e `catraca`)

## Achados
- A1 (bloqueante) docs/regras/R-SEGURANCA.md:15 · CI parte 3/5: test_metricas_texto reprova R-SEGURANCA, frase_max 53 (teto 46) e frase_media_x10 195 (teto 176). A frase nova alonga a regra e a saída da linha Propósito sobe a média; encurte a frase sem subir o teto (o detalhe já está no autor-ate-o-merge).
- A2 (bloqueante) agents/security-engineer.md:17 · CI parte 5/5: test_orcamento_instrucao reprova security-engineer, agente_caracteres 6788 (teto 6645) e total_caracteres 18639 (teto 18619). Enxugue o acréscimo (cite R-SEGURANCA em vez de repetir a condição) sem subir o teto.
- A3 (bloqueante) skills/briefs-e-conferencia/autor-ate-o-merge.md:10 · "só pega carona num brief que já sai por outro portão" estreita a decisão C ("se a volta já existir por outro motivo"): exclui a volta aberta pelo bloqueante da própria segurança (precedente do #967, Histórico 28/11 14:04) ou por CI e conflito. Troque por "por outro motivo".

## Sondas

## Parecer
Reprovado. A intenção está certa e as três fontes seguem a decisão C no essencial: só o revisor marca `não explorável`, o explorável continua voltando e o bloqueante segue pedindo `explorável: S<n>`. Os três textos usam palavras diferentes e citam `R-SEGURANCA`. O `RecomendadoNaoExploravel` passa localmente (13 testes com os dois de teto; só os dois de teto falham).

- A1 e A2 são defeito provado pelo CI do head: os testes de tamanho de texto, que o H3 manda o autor rodar antes de entregar, não estão na lista de afetados do PR. A saída das ferramentas está acima; não refiz a medida.
- A3 é de requisito. O brief pede os três textos coerentes. A regra e o security-engineer dizem "sem outra volta" e "numa volta já aberta", o que inclui qualquer motivo. O autor-ate-o-merge restringe a "outro portão", e por isso a recomendação não explorável deixaria de pegar carona na volta aberta só pelo bloqueante da segurança, como o Jarvis fez no #967.
- Retirada da linha `Propósito:`: o conteúdo não se perde. O `docs/regras/README.md` diz que o texto fica só ali e que os demais citam o ID, e o `R-QA` já não tem essa linha. Lembrete para o A1: a retirada tira duas frases curtas e por isso sobe a `frase_media`.
- Título com `[afrouxa-regra: R-SEGURANCA, decisão do dono 28/11 11:47 C]`, como pede o `CLAUDE.md`. Não há guarda de código no diff, então nenhum mutante a declarar. Fragmento de changelog presente.
