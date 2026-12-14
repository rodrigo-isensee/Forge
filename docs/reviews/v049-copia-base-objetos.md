---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-base-objetos
commit: 7b3df60152aee0d93b91992b1abb006b256b2a7e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049, forge-copia base --atualizar e --desligar (PR #1487, corte C1 do COPIA-LEVE-DISCO, volta 1; revalidação E1.2165)

Revalidação da volta 1. O autor é outra instância do `tech-lead`, e este review é um portão independente. A 1.ª rodada aprovou o head `1f754584`; esta lê só o delta até `7b3df601`.

- ci: 7b3df60152aee0d93b91992b1abb006b256b2a7e verde

(`gh pr checks 1487`, run 49355135979 no head: as 10 partes da suíte, instalação, bateria (verificações longas, python 3.14, passos, pareceres, suíte verde), teto de pulados, árvore já provada, catraca e catraca (conferência) verdes; pendente só `bateria (espera parecer)`.)

## Delta lido
- `forge-check parecer delta docs/reviews/v049-copia-base-objetos.md` (intervalo `1f754584..7b3df601`): `bin/forge-copia`, `changelog.d/v049-copia-base-objetos.md`, `tests/test_forge_copia_base.py`, `tests/mutantes/v049-copia-leve-1.json`, `-4.json` e `-5.json`, mais os pareceres de QA, segurança e devops. Os commits são b40202e0 (fix) e 7b3df601 (mutante).
- Tamanho do delta: cerca de 25 linhas de código em `bin/forge-copia`. Com a 1.ª rodada, o item fica dentro do teto H1, com um comportamento só.

## O que foi conferido
1. **Segurança A1 (objeto trocado no principal).** A função `conferir` roda antes do rename do `.novo`. Ela recusa o repositório com `alternates` e roda o `fsck --full --no-dangling` com o teto do git de fora do sandbox. Se passar, grava `forge.conferida`. A falha apaga o `.novo` (`bin/forge-copia:858`). A base sem a marca passa pelo fsck antes do fetch, e a que falha não recebe fetch (`:854`). O teste `Veneno` arma a sonda S1 de verdade: o blob é trocado no principal, e o remoto falso vai por `file://` para o `--reference` valer.
2. **Segurança A2 (cruzamento nas duas direções).** `commonpath in (livre, casa)` recusa quando a pasta de estado está dentro do allowWrite e também quando o allowWrite está dentro dela. A leitura soma o `settings.local.json` do repositório e o `settings.json` do usuário. O teste `Cruzamento` cobre os três settings, o do Forge e os links dos dois lados. Isso fecha também os recomendados A1 do devops e A2 da 1.ª rodada deste review.
3. **QA A1 a A5.** O falso afirma o `timeout` igual a `TETO_BASE_S`. Há teste para o link no estado e no allowWrite, para o settings do Forge, para a trava como link (com o alvo intacto nos dois modos) e para a ausência de `--prune` no fetch.
4. **Mutantes.** `forge-mutante --cobertura --base 1f754584` não deixa lacuna: as 6 linhas de condição mudadas estão declaradas. Rodei `tests/mutantes/v049-copia-leve-4.json` e `-5.json` com `--processos 1` (16 mutantes) e a guarda do cruzamento em `-1.json` (`bin/forge-copia:808`), e todos morreram no head.
5. **Testes do item.** `python3 -m unittest tests.test_forge_copia_base` passou: 22 testes, OK.

## Achados
- A1 (recomendado) bin/forge-copia:779 · a docstring de livres_no_sandbox ainda diz "settings.json do Forge e do repositório"; o código lê também o settings.local.json do repositório e o settings.json do usuário. Alinhar o texto ao contrato do módulo.
- A2 (recomendado) bin/forge-copia:834 · no caminho do fetch, a base existente com alternates avisa "base não criada", mas ela existe e só não recebe fetch. Texto próprio para cada caminho.

## Parecer
**Aprovado** no head `7b3df60152aee0d93b91992b1abb006b256b2a7e`.
- O delta fecha os bloqueantes da segurança (A1) e do QA (A1) com teste de comportamento.
- Os recomendados que o autor trouxe para o item (segurança A2 e QA A2 a A5) também têm teste e mutante morto.
- O CI do head está verde.

A1 e A2 deste parecer são recomendados e viram cartão depois do merge.
