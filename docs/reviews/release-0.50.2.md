---
tipo: review
contrato: 1
pedido: release-0.50.2
branch: melhoria/marca-0.50.2
commit: 827543219bc8cbc2169d4a8d97a6ea8d02e7aa30
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-17
---
# Review: release-0.50.2, leva da 0.50.2 contra a main (E2.1, revalidada na E2.7)

## Escopo lido
- Commit revisado: 82754321, head do PR 1575 (marca da 0.50.2, base `develop`), o `Revisar-sha` do brief E2.7. Instância que não é a autora da marca, numa cópia própria (`forge-copia clone --revisao`).
- Revalidação (H3, `R-REVIEW`): li só o delta do `forge-check parecer delta docs/reviews/release-0.50.2.md`, intervalo `294ba50e..82754321`, domínio código e testes. No domínio: só `tests/pesos-d4.json` (a chave `test_forge_mutante` sai de 235.6 s para 81.9 s; entram `test_forge_mutante.Execucao` 89.0 s e `test_forge_mutante.Cobertura` 64.8 s). Os demais commits do intervalo são pareceres de QA, devops e segurança, fora do domínio.
- A leitura da leva da 1.ª rodada (8 PRs contra a `main`, `bin/forge-check`, `bin/forge-contador`, `ci.yml`, manifestos e `CHANGELOG.md`) segue valendo: o delta não toca nenhum deles.

## Checklist (só o delta)
7. A1 fecha: as classes `Execucao` (tests/test_forge_mutante.py:401) e `Cobertura` (tests/test_forge_mutante.py:1032) existem no módulo, e a chave `módulo.Classe` é a forma que tests/test_pesos_teto.py:6 indica para dividir a unidade. A soma das três chaves (235.7 s) bate com o peso antigo, e a maior unidade (89.0 s) fica abaixo do limite de 225 s. `test_pesos_teto` rodado nesta cópia no 82754321: 2 testes, OK. No CI, a `suíte (python 3.12, parte 2/10)`, que falhava no 294ba50e, passa.
9. Commit da volta: `fix(ci): divide test_forge_mutante em unidades Execucao e Cobertura nos pesos (release-0.50.2 E3.2)`, no padrão, um comportamento só.

## Regras afrouxadas da leva
O delta não toca código de controle, então a tabela da 1.ª rodada vale sem mudança. Rótulo `afrouxa-regra` lido por `gh pr view` na 1.ª rodada: 1563, 1566, 1568, 1570 e 1574; sem rótulo: 1564, 1567, 1569 (e o 1575).

| PR | Controle tocado | Rótulo | afrouxamento real | Motivo (lido no diff) |
|---|---|---|---|---|
| #1563 | `.github/workflows/ci.yml` (agregador) | sim | não | aperta: o nome exato `bateria` (o do ruleset) só sai de rodada de `pull_request`; fora dela, `bateria (fora de PR)`, que nada exige |
| #1564 | `bin/forge-contador` (`--inicio`) | não | não | medida nova, só leitura; nenhuma regra nem recusa mudou |
| #1566 | `bin/forge-check` (`decisoes_cobradas`) | sim | não | o caminho da fala nunca foi registro de decisões (`REGISTRO_VALIDO` não casa subpasta): era falso positivo; toda linha `DECISÃO DO DONO` segue cobrada, e a fala com erro de digitação sai `(ausente)` |
| #1567 | nenhum (só pareceres da 0.50.1) | não | não | só `docs/` |
| #1568 | `bin/forge-check` (`entrega`) | sim | não | aceite novo só para o registro de bug do QA sem conferida, cada commit ancorado num Revisar-sha selado de QA fora da base, com a barreira do autor da volta (E50.6) mantida; nada antes aceito ficou mais frouxo |
| #1569 | só testes da catraca | não | não | testes e fixtures; a catraca não muda |
| #1570 | `bin/forge-check` (AQ-5 em `veredito_do_parecer`) | sim | sim | o AQ-5 passa a aceitar `commit:` de commit só de parecer, antes recusado, no PR sem commit de código desde o merge-base; efeito limitado: R..X só traz pareceres do PR, o código de X é o de R e o `commit_vale` segue; decidido pelo dono (17/12 11:48, opção b) |
| #1574 | `bin/forge-check` (selo e `brief gerar --codigo-em`) | sim | não | critério do dono conferido no diff e nos testes: sha só no código sela (ramo `no_codigo`, ancestral do Base-sha ou da branch no código), inexistente nos dois segue recusado, nenhum sha aceito sem `e_ancestral`, que falha para o inexistente; acrescenta recusas (origin igual ao do controle, `Repositório:` diferente do declarado no pedido) |
| #1575 (volta, 82754321) | `tests/pesos-d4.json` (pesos da suite-paralela) | não | não | só divide a unidade em chaves `módulo.Classe`; o limite de 225 s e o teste que o cobra não mudam |

afrouxamento real: sim, só no #1570 (AQ-5 no PR só de pareceres), decidido pelo dono e sem código que escape do parecer; nos outros, afrouxamento real: não. O rótulo do PR da `main` cabe pelo #1570.

## Parecer
Aprovado. O A1 da 1.ª rodada (test_forge_mutante acima de 25% do teto do job) fecha com a divisão em `Execucao` e `Cobertura` nos pesos; o delta não traz achado novo. CI do head lido por `gh pr checks 1575` (run 50125397279): suíte em 10 partes, instalação, mutação, teto de pulados, catraca (conferência) e verificações em pass; `bateria (espera parecer)` pendente, à espera deste parecer.
- ci: 827543219bc8cbc2169d4a8d97a6ea8d02e7aa30 verde
