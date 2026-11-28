---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-bateria-pareceres-amarela
commit: 35ea891235dc7844814674ab2a5247683027a632
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-28
---
# Review de segurança: v048 (espera amarela da bateria, pareceres; E14.2, volta 1)

Volta 1 (E14.34). Revalidei só o delta `9e04af04..35ea8912` (`forge-check parecer delta`). No domínio: `tests/catraca.py` e `tests/test_catraca.py`. Fora do domínio: `tests/mutantes/v048-bateria-pareceres-amarela.json`, que li mesmo assim por ser o mutante de um controle. A 1ª rodada está no git (fc0362cd, de2eb099).

## Gatilhos
Gatilhos: controle de merge (catraca, modo `pareceres`), arquivo protegido `tests/catraca.py`.

## Resumo
- A1 da 1ª rodada: **corrigido**. Em `tests/catraca.py:2138`, um caminho só entra em `velhos` quando o motivo do veredito começa por `desatualizado:` e contém `mudou depois do parecer`. Em `bin/forge-check`, essa frase só sai de um retorno de `commit_vale` (:963), o do domínio que mudou depois do commit. Os outros quatro motivos de veredito `commit` continuam defeito (rc 1): o AQ-5 (:2241, testado antes de `commit_vale`), `commit não existe` (:937), `não foi possível comparar` (:940) e `desatualizado: não comparei` (:958, que não contém a frase).
- `tests/catraca.py:2135`: saiu o `fc.COMMIT.match` da guarda e nada abriu. Com `commit:` malformado, `veredito_do_parecer` devolve None antes do AQ-5 e o caminho não entra em `velhos` (sonda S4, rc 1).
- `so_velhos` (`tests/catraca.py:2146`) tem o mesmo corpo das duas expressões que substituiu (:2165, :2173). É só refatoração, sem mudança de comportamento.
- S1 a S3 refeitas no head pelos testes novos `test_reprovado_de_commit_inexistente_sai_1` (`tests/test_catraca.py:4776`, S1 e S2 pelo `subTest` sensível e não sensível) e `test_reprovado_de_commit_so_de_parecer_sai_1` (:4785, S3). Agora dão rc 1 sem `catraca: espera`. Nenhum reprovado do código atual vira espera.
- Sonda extra S4: reprovado com `commit: zzz` e com `commit: HEAD`, hooks/novo.py commitado, `--modo pareceres`. Esperado rc 1, obtido rc 1, sem espera (harness `EsperaNaoEVermelho`, num arquivo temporário fora da árvore).
- Mutantes da spec do pedido: `forge-mutante tests/mutantes/v048-bateria-pareceres-amarela.json` no rev 35ea8912. M1, M2, M3, M5, M6, M7 e M8 morreram.
- O rc 3 continua sem abrir o merge (1ª rodada: `espera()` e o job `bateria (pareceres)`). Ninguém tocou neles no delta.

Fora do delta e já registrado na 1ª rodada como comportamento do critério de sempre: um reprovado cujo `commit:` é um commit real e antigo, com o domínio mudado desde então, vira espera. Pela regra da E14.2 é o caso legítimo. Não abre o merge e não ganha cartão novo.

O que reprova é o A2: três mutantes de outras specs que guardam este mesmo controle ficaram com o `de` fora da fonte. A parte 4/5 da suíte está vermelha no CI do 35ea8912 por causa deles.

## Achados
- A2 (bloqueante) tests/catraca.py:2165 · o delta mexe em :2165/:2173 sem alinhar M26/M27 (v0481-espera-amarela-5.json) nem M1 (v0481-espera-amarela.json): guardas da E47.6 sem `de` na fonte, ConferirTodas vermelho, CI parte 4/5 vermelha (S5)

## Sondas
- S5 · `python3 -m unittest tests.test_forge_mutante.ConferirTodas.test_toda_spec_do_forge_confere_com_a_fonte_fora_as_pendentes` no 35ea8912 · espera: OK · obtido: FAILED, `v0481-espera-amarela-5.json: M26`, `: M27`, `v0481-espera-amarela.json: M1`

## Detalhe dos achados
**A1 (1ª rodada).** Corrigido no delta (ver Resumo).

**A2.** Evidência: o teste da S5 falha localmente no clone de revisão. No CI do PR #971 no 35ea8912, o job `suíte (python 3.12, parte 4/5)` falha com a mesma asserção (`tests/test_forge_mutante.py:1564`, na anotação do check). Os `de` sem par na fonte:
- `v0481-espera-amarela-5.json` M26: `    if not tocados:\n        return nao_aprovam, False`. Hoje está em `tests/catraca.py:2164-2165`, com `so_velhos(...)`.
- `v0481-espera-amarela-5.json` M27: `    if pedidos and not achados:\n        return nao_aprovam, False`. Hoje está em `:2172-2173`.
- `v0481-espera-amarela.json` M1: `    so_espera = all(linha_de_espera(l, caminhos) for l in achados)`. Hoje está em `:2177`, com `velhos`.

A 1ª rodada (9e04af04) tirou as três linhas. O delta reescreveu as de M26 e M27 (`so_velhos`, :2165 e :2173) sem alinhar as specs, o que vai contra a regra do próprio teste ("alinhe-a no mesmo commit que muda a linha"). O caminho de risco não é um ataque. M1 guarda "reprovado é defeito" (E47.6), M26 e M27 guardam "o parecer que reprova não vira espera". Com o `de` fora da fonte, esses mutantes deixam de ser aplicados, e o controle de merge perde a prova de que um reprovado atual não vira amarelo. Severidade baixa: o CI vermelho já barra a junção. Bloqueia porque é defeito provado no trecho do delta (`R-REVIEW`), e porque o brief só aprova com o CI do Revisar-sha verde fora de `bateria (pareceres)` e `catraca`.

Correção mínima: alinhar as três specs à fonte atual, sem tirar a guarda.
- M26: `de` = `    if not tocados:\n        return nao_aprovam, so_velhos(nao_aprovam, velhos)`; `para` = o mesmo trecho com `True` no retorno.
- M27: igual, com `    if pedidos and not achados:`.
- M1: `de` = `    so_espera = all(linha_de_espera(l, caminhos, velhos) for l in achados)`; o `para` equivalente ao de hoje.

Depois, conferir com `forge-mutante` que os três morrem pelos testes declarados. Se algum sobreviver, trocar o teste, nunca apagar a guarda. Esforço: P. Dono: devops-engineer (autor da E14.2).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usei leitura de código, `tests.test_catraca.EsperaNaoEVermelho` no clone de revisão (26 testes, rc=0), `forge-mutante` na spec do pedido, a sonda S4 no harness do próprio teste e a S5. Nenhuma ferramenta externa foi necessária. CI do PR #971 no 35ea8912 quando conferi: `bateria (passos)`, `bateria (verificações longas)`, `bateria (python 3.14)`, a instalação e as partes 1, 2 e 5 verdes; a parte 3 ainda em andamento; a parte 4 vermelha (A2); `bateria (pareceres)`, `catraca` e `catraca (conferência)` vermelhos (esperam parecer ou rótulo).
