---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-brief-achado-escrita
commit: 0fad105f697e95bc8f21ea39cd7c8098ffdd9204
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (linha de achado fora da checagem de escrita do brief; E14.328, 1ª rodada)

1ª rodada no head 0fad105f (PR #1007), diff `9d1f3bdd..0fad105f`: `bin/forge-check`, `tests/test_brief_sonda_escrita.py`, a spec de mutantes e o fragmento do changelog.

## Gatilhos
Gatilhos: controle do Forge (barreira de escrita do `forge-check brief`, VV-3), `bin/forge-check`.

## Resumo
- A exceção não abre escrita real. `sem_texto_de_achado` (`bin/forge-check:9295`) só tira o texto quando a tupla (tipo, `A<n>`, texto inteiro) está em `conferidos`. A comparação é igualdade exata com `texto_do_achado` (`:4730`), ou seja, o texto e o `[arquivo:linha]` do parecer. Texto extra na linha, um espaço trocado ou outro id mantém a linha inteira na barreira. A marca fica e não tem `/`.
- `conferidos` vem de `sondas_conferidas` (`:5061`). Sem `Volta-de:`, sem `--ref` ou com erro de leitura, o conjunto fica vazio (falha fechada). `achados_do_pedido` (`:5071`) só aceita parecer com `pedido:` igual ao do brief e sem `problemas`. Os pareceres são relidos da ref (`git cat-file`) e nunca do disco. Com `--parecer`, só aceita `PASTAS_DE_PARECER`.
- A união com as sondas não confunde as duas exceções. A tupla da sonda leva `S<n>` e casa só com `SONDA_NO_ENTREGAR`. A do achado leva `A<n>` e casa só com `ACHADO_NO_ENTREGAR` (`:4385`). Uma linha `(sonda ...)` não casa com o regex do achado.
- Id `R<n>` e linha de recomendado com o sufixo `· <preencher>` não casam com a exceção e seguem barrados (falha fechada).
- Caminho de ataque residual: um texto de achado que cite um caminho protegido sai do pré-voo. Para isso é preciso um parecer do mesmo pedido, sem problema, na ref, numa pasta cuja escrita o hook `conformidade` restringe ao papel revisor. O hook continua barrando a escrita no momento dela. A exceção só tira o aviso antecipado e segue o mesmo desenho da exceção da sonda (BRIEF-SONDA-ESCRITA), já aprovado. Proporcional, sem achado de segurança.
- Testes: `AchadoComCaminhoDeHook` (`tests/test_brief_sonda_escrita.py:92`) cobre os seis casos do brief: o achado conferido passa; linha comum com o mesmo caminho, texto alterado (o achado forjado), sem `--ref`, sem `Volta-de:`, outro pedido e parecer com problema seguem barrados. Rodei o módulo no clone de revisão: 13 testes, OK. `forge-mutante tests/mutantes/v048-brief-achado-escrita.json` no 0fad105f697e: M1 a M6 morreram.
- A reprovação é só por A1 (CI vermelho causado pelo diff), não pelo mérito da exceção.

## Achados
- A1 (bloqueante) bin/forge-check:9306 · CI vermelho no head: test_corpus_nos_dois_hooks (suíte 3.12 parte 4/5) dá 6091124 passos do interpretador contra o teto 6090571 (+553). Passa na base 9d1f3bdd e falha sempre igual no head, então o diff causa (custo novo no caminho dos hooks).

## Sondas
- S1 · python3 -m unittest tests.test_hooks_volta_corpus.CorpusDaVoltaUnica.test_corpus_nos_dois_hooks (head 0fad105f e base 9d1f3bdd) · espera: OK nos dois · obtido: base OK; head FAILED, 6091124 acima do teto 6090571

## Detalhe dos achados
- A1. Evidência: no run 46253464540 do PR #1007 (head 0fad105f), o job `suíte (python 3.12, parte 4/5)` deu `FAILED (failures=1, guarda=1)`. O CI contou 6091584 passos e a minha execução local, 6091124. O teto é `MEDIDA_DO_CORPUS` (`tests/apoio_volta_unica.py:236`), com ruído 0. Os hooks usam código do `forge-check`, e o diff soma passos nesse caminho: a lista nova de `bin/forge-check:9306` passa toda linha do Entregar por `sem_texto_de_achado`, e a união de `:5068` também conta.
  - Não há caminho de ataque. É defeito provado, e o brief só aprova com o CI do Revisar-sha verde.
  - Severidade: baixa (portão de custo, não vulnerabilidade). Esforço: P. Dono: o autor (tech-lead).
  - Correção mínima: tirar o custo novo do caminho dos hooks. Por exemplo, só passar o Entregar por `sem_texto_de_achado` quando `sondas` não está vazio.
  - Se o custo for inevitável, a outra saída é medir de novo, com decisão do time e prova em `tests/provas/v0479-corpus-custo.md`, como nas entradas anteriores da `MEDIDA_DO_CORPUS`. Isso mexe no teto de uma guarda e segue o rito dele.

## Parecer
- ci: 0fad105f697e95bc8f21ea39cd7c8098ffdd9204 vermelho (suíte 3.12 parte 4/5; ver A1)

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usei leitura do diff, o módulo `tests.test_brief_sonda_escrita`, `forge-mutante` na spec do pedido e o teste do corpus na base e no head. O diff não traz credencial, dependência nem workflow, então não precisei de ferramenta externa.
