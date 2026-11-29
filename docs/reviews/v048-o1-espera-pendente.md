---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-o1-espera-pendente
commit: 26a4e01620c8c55eb5433ce0e5c37d399487bc01
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-28
---
# Review: v048 (O1-ESPERA-PENDENTE, #990, E14.161; review E14.189)

Escopo: 1.ª rodada, `c6edfe25..26a4e016` (um commit, 5 arquivos): `tests/catraca.py` (+6 linhas de código), `tests/test_catraca.py` (2 testes), `tests/mutantes/v048-o1-espera-pendente.json` (3 mutantes), M2 e M3 de `tests/mutantes/v0481-espera-amarela.json` realinhados, fragmento em `changelog.d/`.

- ci: 26a4e01620c8c55eb5433ce0e5c37d399487bc01 verde
- CI do head (PR #990, headSha 26a4e016): `gh pr checks 990` rc=0, com as partes 1/5 a 5/5 da suíte, passos, python 3.14, verificações longas, instalação, catraca (conferência), catraca (espera rótulo) e bateria (pareceres) verdes.
- teste do item: `python3 -m unittest tests.test_catraca.EsperaNaoEVermelho tests.test_catraca.EsperaDoRotuloSoComAApiRespondendo` no head: 34 testes, OK.
- mutantes: `bin/forge-mutante --processos 1 tests/mutantes/v048-o1-espera-pendente.json`: O1-M1 (2320), O1-M2 (2319) e O1-M3 (2321) morreram; `--ids M2,M3 tests/mutantes/v0481-espera-amarela.json`: M2 e M3 morreram (2320).
- tamanho: 6 linhas de código, um comportamento (H1).

## Achados
- A1 (recomendado) .github/workflows/catraca.yml:18 · o comentário ainda diz que o rc 3 é só "o título declara `[afrouxa-regra` e falta o rótulo"; depois deste PR vale também para mudança só em arquivo protegido. Já há cartão de devops (histórico 22:03); o arquivo é protegido e fica com ele.

## Parecer
**Aprovado.** O que muda é só a espera, e só no caso pedido. `so_protegido = all(map(arquivo_da_violacao, viol))` (tests/catraca.py:2319) é verdadeiro só quando toda violação é exatamente o texto de `msg_protegido` (`arquivo_da_violacao` refaz a mensagem e compara por igualdade, não por prefixo), então regra que some ou afrouxa, teste que some, pragma, dono trocado e qualquer outra violação seguem no rc 1, sem a marca no título (prova: `test_protegido_e_dono_trocado_sem_titulo_sai_1`, O1-M2). O `all()` de lista vazia não chega a valer como espera: o bloco todo está dentro de `if viol:` (tests/catraca.py:2293). Nada além disso afrouxou: custo e falha do git (`custo`) continuam fora da espera; sem eventos da API, sem o PR atual ou com execuções sem resposta, a espera vira vermelho como antes (M3 realinhado morre); o rc 3 não libera o merge, porque o check exigido fica pendente e só o rótulo do dono depois do último push o fecha (`R-CONFORMIDADE`). A exigência da marca no título para afrouxar regra (CLAUDE.md, invariantes) segue, porque essas violações não têm o formato "mudança em <arquivo>". O texto da espera é claro: "catraca: espera (só há mudança em arquivo protegido e falta o rótulo do dono); o check exigido fica pendente, sem vermelho", afirmado no teste. O realinhamento de M2 e M3 é necessário (o `de:` antigo não existe mais na fonte) e mantém a mesma guarda; está no escopo do item. Commit em Conventional Commits em português; o título do PR traz `[afrouxa-regra: R-CONFORMIDADE]`.
