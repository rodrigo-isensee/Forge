---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-espera-rotulo-para
commit: 284961505d2316a67eed420ee7c49b02d69ee057
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049, PR 1273 (FECHAR-ESPERA-ROTULO, código 6 no forge-fechar), E1.676

## Achados
- A1 (recomendado) agents/tech-lead.md:35 · a linha do fechamento lista as saídas 3 e 5 do forge-fechar e não a 6 nova ('esperando rótulo <head>', retomável): o tech-lead que lê só o agente não sabe que 6 é espera do dono, não parada. Cartão: citar o 6 junto do 3 e do 5.

## Parecer
Aprovado. 1.ª rodada, instância diferente do autor; diff `b190a739..28496150`: 3 commits (ataque bb2f297c, conserto 104bf180, nome do teste restaurado 28496150), 6 arquivos, `bin/forge-fechar` +22/-2 contando cabeçalho e comentários (dentro do teto H1, um comportamento só).

- ci: 284961505d2316a67eed420ee7c49b02d69ee057 verde

O `gh pr checks 1273` no head: suíte 1/10 a 10/10, bateria (passos, python 3.14, verificações longas, suíte verde falta parecer), instalação, catraca (conferência), catraca, teto de pulados e árvore já provada em pass; só `bateria (espera parecer)` pendente, que espera este parecer.

O cartão (primeiro comportamento do FECHAR-ESPERA-ROTULO-SEM-PARADA-E-RC3-FALSO) pede que a espera do rótulo saia com código retomável e linha própria, sem processo vivo nem `kill`; é isso que entra, sem mais (o rc 3 do `--sem-limpar` fica fora, como o PR diz):
- Passo 4 (linha 2486): com `--esperar-rotulo`, o rótulo ausente (`rotulo_ok=0`) e `catraca_parada_no_rotulo` (a mesma função do I-013, já em uso) sai pela `esperando_rotulo 4`. Fica depois da parada por check vermelho, então um vermelho de verdade continua parando com 1; o `catraca` vermelho que pede o rótulo vem em `fail` no `$saida` cru e não conta como "anda". Com o rótulo já lido, segue a espera de antes (M2); sem a opção, a parada do I-013 com 1 (M3).
- P6 e passo 6 (linha 1252): só quando o primeiro faltante é o exigido `catraca`, ausente (o `skipped` sai da conta), e `catraca_parada_nos_runs` acha o check-run `catraca (conferência verde, falta rótulo)` sem `catraca` nem `catraca (conferência)` fora de `completed`. O nome é o do job do `catraca.yml:72`; o status `catraca (espera rótulo)` do `espera.yml` não é check-run, então a função não precisa dele. No passo 6 do fechamento comum o caso não aparece (o passo 4 só sai do laço com a `catraca` em pass).
- `esperando_rotulo` imprime `esperando rótulo <sha40>` no stdout, o passo no stderr e sai com 6 pelo `trap fim`, que solta a trava do PR e grava `fim: código 6`. O `--lote` trata o 6 como "parou", o `--laco` como grupo parado, e o `--corte` o repassa (linha 2031), como a doc diz.
- Retomada: o mesmo comando reusa o PR aberto (o teste confere um só `gh pr create` e o merge preso ao head); no `--promover`, "PR #7 já aberto; retomo.".
- O risco declarado no PR (rótulo recém-aplicado antes de existir a execução do evento `labeled` dá 6 de novo no P6) é inofensivo: nada mescla.

Documentação: cabeçalho do script com o código 6, seção nova "Esperando o rótulo: código 6" em `docs/fechamento-integrador.md`, critério de reversão e medida no PR, fragmento em `changelog.d/`. Commits em Conventional Commits, em português.

Testes e verificadores (só o que o diff toca):
- `python3 -m unittest tests.test_fechar_espera_rotulo_para tests.test_fechar_rotulo_perdido`: 19 testes, OK (46 s). Os testes rodam o script de verdade (gh e git falsos), com tempo medido (saída em menos de 5 s), sem ler a fonte; o `RotuloPerdidoNo4.test_com_esperar_rotulo_a_espera_continua` mantém o nome e passa a exigir o 6.
- `bin/forge-mutante --processos 1 tests/mutantes/v049-fechar-espera-rotulo-para.json`: rc=0, M1 a M7 morreram (linhas 2486, 1252, 669, 664).
- `bin/forge-mutante --conferir --base b190a739`: "conferidas: o trecho de cada spec do diff está no lugar" (a âncora do M5 realinhada pelo autor, AR-12, confere).
- `bin/forge-mutante --cobertura --base b190a739`: rc=0, "não coberto: bin/forge-fechar" (a ferramenta não analisa shell). Conferi à mão: as duas linhas `if` novas, as duas condições do awk e o `exit 6` têm mutante cada (M1 a M7).
- `shellcheck bin/forge-fechar`: sem saída.
