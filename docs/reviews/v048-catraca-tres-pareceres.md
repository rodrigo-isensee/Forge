---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-catraca-tres-pareceres
commit: e8ebfbc1d23a84ab16b0cafd0fabca303e48aebd
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-30
---
## Revalidação (E14.745, volta 1, head e8ebfbc1)
Delta lido: `forge-check parecer delta docs/reviews/v048-catraca-tres-pareceres.md`, intervalo 0852ebdf..e8ebfbc1. No domínio: `changelog.d/`, `docs/adr/0008`, `tests/catraca.py`, as duas specs de mutantes e `tests/test_catraca.py`.
- A1 do review (dependabot): resolvido. A exceção sai do modo `pareceres` (`tests/catraca.py:2322`) e fica só no `regras` (sem rótulo). `Dependabot.test_so_troca_de_sha_passa` espera rc 3 no `pareceres`. O M11 morre.
- A2 do review (`riscos-aceitos` duplicado): resolvido. `ja_ditos` tira toda linha `: parecer:` (`tests/catraca.py:2229`). O teste volta a `len == 1`. O M10 morre.
- A1 da segurança (S1): `exige_tres = base_ref not in BASES_DE_PROMOCAO` (`tests/catraca.py:2201`) cobre a develop, outra base e a base vazia. O literal é preso a `PROMOCOES` pelo teste S1. O QA do `cmd_pr` só sai na main, que o degrau já barra fora da promoção. O M9 morre.
- A2 do QA: a asserção explícita substitui o desempacotamento. Os testes que trocam `melhoria/outra` por `homolog` ou `main` continuam guardando o sentido antigo na base de promoção, e nenhum afrouxa.
- Emenda da ADR 0008: ela é necessária. A nota "Dependabot" dizia "passa sem rótulo e sem parecer", o que contradiria o código. Ela também está certa: mantém o "sem rótulo", cita a decisão do dono (09:12, "sem exceção") e diz o alcance real (fora da promoção, em qualquer base). Bate com o docstring da catraca e com o changelog. O `.github/dependabot.yml` aponta para a develop, então o PR do dependabot passa a esperar os três pareceres, como a decisão pede.
- Verificações no head: as classes Pareceres, ParecerReprovadoBarraSempre, Dependabot e EsperaNaoEVermelho (89 testes) dão OK. `bin/forge-mutante` na spec `-2` mata M9, M10 e M11. CI do head verde, fora `bateria (espera parecer)` e `catraca (espera rótulo)`.

Aprovado no head e8ebfbc1. O A3 segue para ideias, e o rótulo `afrouxa-regra` continua exigido para o merge.

# Review: v048 (E14.745, PR 1057, E14.727)

## Achados
- A1 (recomendado) tests/catraca.py:2319 · a exceção do dependabot (ADR 0008) segue antes do modo pareceres e passa PR para a develop sem parecer; a decisão diz "todo PR, sem exceção" e o changelog repete "todo PR". Pergunte ao dono se ela fica (D 08:13: ambíguo, pergunte); se fica, o changelog a cita.
- A2 (recomendado) tests/catraca.py:2226 · `ja_ditos` só tira ": parecer: o último"; o `riscos-aceitos` sem aceite sai duas vezes na develop (cmd_pr e pareceres_que_nao_aprovam), e o teste em tests/test_catraca.py:2939 passou de `len == 1` para `assertTrue`, escondendo a duplicata. Tirar toda linha ": parecer:" e voltar a contar 1.
- A3 (recomendado) tests/catraca.py:2184 · o `bin/forge-check pr` (forge-fechar, hook parecer) segue exigindo pela classe: num PR classe T ele diz aprovado sem QA e segurança e a catraca espera. Cartão para alinhar `exigidos_do_pr` na develop, uma fonte só.

## Parecer
Aprovado. Faz o que o E14.727 pede: na base develop todo arquivo do diff conta, o `cmd_pr` exige review, QA e segurança (o QA deixa de ser filtrado na develop), o ausente segue espera amarela e o reprovado segue vermelho; fora da develop o comportamento é o da base (os casos `melhoria/outra` o fixam).

Testes protegidos que mudam de sentido: nenhum afrouxa a regra. `test_pr_que_nao_toca_codigo_sensivel_passa`, `test_nao_regressao_sem_parecer_e_sem_arquivo_sensivel_passa`, `test_toca_hooks_com_review_aprovado_passa_na_develop_e_exige_qa_na_homolog` e `test_nao_regressao_parecer_mais_novo_aprovado_substitui_o_reprovado` ficam mais estritos na develop e guardam o sentido antigo fora dela; os de segurança e QA reprovados seguem com uma violação vermelha, agora pelo `cmd_pr` (R-REVIEW com o R-SEGURANCA/R-QA no detalhe). O único enfraquecimento de asserção é o da contagem do `riscos-aceitos` (A2), que não muda o veredito. Nenhum teste saiu.

`EsperaNaoEVermelho.pareceres` passou a base padrão para `melhoria/outra`: rodei a classe com a base develop (sonda local) e as 5 diferenças são só de texto da mensagem; nenhum rc caiu de 1 para 3 ou 0, e os quatro casos `_na_develop` novos fixam os rc da develop.

Mutantes M1 a M8 mortos no head (M5 morre por IndexError do `gatilhos_de_seguranca[0]`, o que prova a guarda); `--cobertura --base cb885d9a` sem condição descoberta, a isenta justificada. O `exigir_os_tres` troca o global de uma instância nova do módulo (cada `forge_check()` carrega a sua) e só o `cmd_pr` o lê no caminho da catraca. `tests/catraca.py` é PROTEGIDO: o rótulo `afrouxa-regra` do dono continua exigido para o merge; o conteúdo, por esta leitura, aperta a regra. Suíte do item: as classes Pareceres, ParecerReprovadoBarraSempre e EsperaNaoEVermelho (84 testes) rodadas no `commit:`.
- ci: e8ebfbc1d23a84ab16b0cafd0fabca303e48aebd verde
- suíte: e8ebfbc1d23a84ab16b0cafd0fabca303e48aebd rc=0 módulos=test_catraca
