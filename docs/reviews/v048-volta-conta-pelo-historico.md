---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-volta-conta-pelo-historico
commit: dbc64774a98dbad11bac89523b9b874b89d0a895
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-02
---
# Review: v048 (melhoria/v048-volta-conta-pelo-historico, #1127, E14.1258)

Primeira rodada. Diff lido contra a develop (`bbba7728`, base do brief e merge-base): `bin/forge-check` (`voltas_da_branch`), `bin/forge-testes`, o fragmento em `changelog.d/`, o teste novo `tests/test_volta_conta_pelo_historico.py`, a spec nova `tests/mutantes/v048-volta-conta-pelo-historico.json` e duas specs antigas realinhadas.

## Verificação
- ci: dbc64774a98dbad11bac89523b9b874b89d0a895 verde
- `gh api .../commits/dbc64774.../check-runs`: todos os check-runs do sha revisado `completed`, `success` ou `skipped` (os de push na develop e a cobertura informativa); nenhum pendente. O head do PR é hoje `2de625e7`, que só soma o parecer de QA em `docs/qa/`.
- `bin/forge-mutante --conferir --base bbba7728`: "o trecho de cada spec do diff está no lugar".
- `bin/forge-mutante --cobertura --base bbba7728`: as linhas 5149 e 5151 cobertas (M1, M3; M4 de v048-volta-selada; M19 de v0480-g1-1-uma-volta-3).
- Mutantes rodados no `dbc64774`, 1 processo, uma chamada por spec: v048-volta-conta-pelo-historico M1, M2, M3 e M4 morreram; v048-volta-selada M2 e M4 morreram; v0480-g1-1-uma-volta-3 M19 morreu.
- Tamanho (H1): 13 linhas de código em `bin/forge-check` e 1 em `bin/forge-testes`, dentro do teto.

## Pontos conferidos
- **Interpretação do autor.** A lista sai de `selos_do_pedido`, cuja regex `BRIEF_SELADO` (não mudou) é ancorada em `- <data> <hora>: brief selado docs/briefs/<nome>.md <sha256>` até o fim da linha. As linhas de narrativa que citam um selo ficam fora. O nome passa por `[A-Za-z0-9][A-Za-z0-9._-]*`, então `Path(pasta, nome)` não sai da pasta. O selado sem arquivo regular (apagado, pasta ou FIFO) conta como volta e não vira sucessor, como o cartão VOLTA-BRIEF-SELADO-APAGADO pede. Fica a ressalva do A2: o "do item" vale para qualquer selado apagado do pedido.
- **Mutantes realinhados.** O M2 de v048-volta-selada troca a lista dos selos pela dos `.md` presentes. É a mesma guarda (só o selado conta), e `test_volta_parte_do_selado_e_ignora_o_rascunho` o mata. O M4 volta a exigir o sha256 do arquivo presente, que é a guarda A1, e os dois testes dele o matam. O M19 de v0480-g1-1-uma-volta-3 virou o mesmo trecho do M3 novo (o próprio brief fica fora). A duplicata é aceitável, porque cada spec guarda o seu pedido.
- **Falha fechada.** Com os arquivos apagados, cada nome selado, menos o próprio brief, soma 1. A contagem não chega a zero por apagamento. Por sobrescrita chega, e esse é o A1.
- Fragmento do changelog presente; `test_volta_conta_pelo_historico` listado em `FORGE_CHECK` de `bin/forge-testes`.

## Achados
- A1 (bloqueante) bin/forge-check:5154 · Sobrescrever a volta selada com qualquer texto (sha fora dos selos) ainda a tira da contagem e da sucessão: o gerar volta a sair "volta 1" sem "já tem volta" (S1). Mesmo gatilho do apagamento; o arquivo sem sha selado deveria contar como o apagado.
- A2 (recomendado) bin/forge-check:5151 · Um selado de outro item, sem Volta-de, apagado, sobe a volta deste item: o gerar escreve "volta 2" e a conferência do próprio resultado recusa "numeração contornada" com um Corrigir que manda gerar de novo (S2). Impasse sem saída escrita; dizer na mensagem que o selado sumiu.

## Sondas
- S1 · teste-sonda na base do VoltaSelada: selar original e volta 1, gravar "rascunho qualquer" na volta 1, `brief gerar --volta` do original · espera: rc 1 "já tem volta" · obtido: rc 0, sem "já tem volta", "## Entregar (volta 1)"
- S2 · teste-sonda: selar original e brief sem Volta-de com Branch melhoria/outro-item, apagar este, gerar --volta do original e conferir · espera: volta 1 e conferência sem "numeração contornada" · obtido: volta 2, conferência rc 1 "numeração contornada"

## Parecer
Reprovado, por um bloqueante.

- **A1** · `bin/forge-check:5154`. O arquivo presente é lido e conta só se tiver `Volta-de:` e a `Branch:` do item, com qualquer sha. Por isso, sobrescrever a volta selada tem o mesmo efeito que apagá-la, que é o que este item fecha, e pede a mesma permissão de escrita em `docs/briefs/`. O cartão pede a contagem pelo Histórico, não pelo conteúdo presente. Sugestão: tratar o arquivo presente cujo sha256 não bate com nenhum selo do nome como desconhecido (`voltas += 1`, sem sucessor), igual ao apagado. Isso continua a A1 da segurança do #1013 ("o selado editado segue contando"). Falta um teste do ramo e um mutante declarado da guarda. Severidade: bloqueia (segurança com gatilho, requisito do cartão).
- **A2** · `bin/forge-check:5151`. A falha fechada conta como do item qualquer selado sumido do pedido. Hoje nenhum dos 1336 selados do v048 falta em `docs/briefs/`, então o risco é baixo. Quando acontecer, porém, todo item do pedido fica sem volta válida, e a mensagem manda rodar o mesmo comando que gerou a recusa. Sugestão: o Corrigir da recusa cita os selados sem arquivo (ou o `gerar` avisa no stderr), para o Jarvis restaurar o brief. Severidade: recomendado, vira cartão depois do merge.
