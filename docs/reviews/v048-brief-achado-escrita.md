---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-brief-achado-escrita
commit: 0fad105f697e95bc8f21ea39cd7c8098ffdd9204
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (E14.326, PR 1007, 1ª rodada no head 0fad105f)

## Achados
- A1 (bloqueante) bin/forge-check:4385 · o `re.compile` novo no módulo soma passos a cada carga do forge-check pelos hooks (`_comum.forge_check`): o corpus passa o teto (6091124 contra 6090571, +553 em 557 execuções) e a parte 4/5 do CI cai; na base passa. Ajuste a medida com prova ou compile só na chamada.
- A2 (recomendado) bin/forge-check:5072 · a docstring de `achados_do_pedido` diz que o sha da linha é o da ref no gerar, como o da sonda; a marca sai de `marca_do_achado`, com o `commit` do parecer. A regra fica certa (o sha não entra na comparação); corrija o texto.
- A3 (recomendado) bin/forge-check:4385 · a linha `(incluído <tipo> <sha7> A<n> de <parecer>)` da recomendação escolhida não casa `ACHADO_NO_ENTREGAR` e segue barrada se o texto citar caminho protegido; fora do escopo deste item (só bloqueante), vale cartão se aparecer caso real.

## Sondas
- S1 · python3 -m unittest tests.test_hooks_volta_corpus.CorpusDaVoltaUnica.test_corpus_nos_dois_hooks no head 0fad105f e na base 9d1f3bdd (Python 3.12.3) · espera: OK nos dois · obtido: base OK; head FAIL, 6091124 interpretador acima do teto de 6090571

## Parecer
Reprovado por A1. A lógica está certa e é um comportamento só: na volta conferida (`--ref` e `Volta-de:`), a linha de bloqueante `(<tipo> <sha7> A<n>) <texto> [<arquivo>:<linha>]` copiada de parecer deste pedido e sem problema perde o texto antes da checagem de escrita, pela mesma via de `sondas_conferidas` que já isenta a entrada da sonda. A comparação usa `texto_do_achado`, a mesma forma que o `brief gerar --volta` grava (`bin/forge-check:5006`), e a tupla (tipo, id, texto) sem o sha, como a sonda. Sem `--ref` ou sem `Volta-de:`, `sondas_conferidas` devolve vazio e a escrita segue barrada. Os 6 testes cobrem o caminho feliz (o A3 do PR 988), linha comum com o mesmo caminho, texto alterado, sem `--ref`/`Volta-de:`, outro pedido e parecer com problema; o falso usa o fluxo real de `gerar`/`conferir` da `vv2.BriefDeVolta`.

A1: o CI do head (run 46253464540) está vermelho na `suíte (python 3.12, parte 4/5)`, em `test_hooks_volta_corpus.CorpusDaVoltaUnica.test_corpus_nos_dois_hooks` (CORPUS-CUSTO-CONTADOR): no CI, 6091584 contra o teto de 6091031; reproduzido local (S1), com a base verde. Os hooks `conformidade` e `parecer` carregam `bin/forge-check` como módulo a cada execução, e a constante nova de módulo custa cerca de um passo por carga. Sugestão: compilar o padrão dentro de `sem_texto_de_achado` (ou reaproveitar o `SONDA_NO_ENTREGAR` com grupo alternativo) e, se ainda passar do teto, atualizar `MEDIDA_DO_CORPUS` em `tests/apoio_volta_unica.py` com a prova em `tests/provas/`, como o contrato do corpus pede. A volta não precisa de outro mutante se a guarda não mudar.

Ferramentas (citadas, sem refazer): `python3 -m unittest tests.test_brief_sonda_escrita` 13 testes OK; `bin/forge-mutante --processos 1 tests/mutantes/v048-brief-achado-escrita.json` M1 a M6 morreram; `bin/forge-mutante --cobertura --base 9d1f3bdd` sem condição do diff descoberta (rc=0). Tamanho: 20 linhas de código, dentro do H1. Toca `bin/forge-check`: o merge pede o rótulo do dono. Sem linha de CI: o head não está verde.
