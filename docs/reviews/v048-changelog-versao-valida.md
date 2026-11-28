---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-changelog-versao-valida
commit: 410c18752ff16d9057c2940392ef251ccef94543
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-28
---
# Review: v048 (CHANGELOG-RELEASE-VERSAO-VALIDA, E14.22)

1ª rodada completa no head 410c1875 (E14.27), PR #975 em rascunho.

## Verificação
- ci: 410c18752ff16d9057c2940392ef251ccef94543 verde
- CI do 410c1875 lido em `check-runs`: suíte 1/5 a 5/5, bateria (passos, python 3.14, verificações longas), instalação, teto de pulados e árvore já provada com sucesso; `catraca` fora da leitura (espera os pareceres).
- `python3 -m unittest tests.test_changelog`: 97 testes, OK.
- `bin/forge-mutante --processos 1 tests/mutantes/v048-changelog-versao-valida.json`: M1 (`:202`), M2 (`:233`), M3 (`:178`) e M4 (`:181`) morreram.
- `bin/forge-mutante --cobertura --base 127904fe`: as 4 linhas de guarda do diff cobertas, uma por mutante.
- Tamanho (H1): 18 linhas de código em `bin/forge-changelog`, um comportamento (versão aceita pela release).

## Leitura
- Escopo: faz o que o E14.22 pede (zero à esquerda, não maior que a atual), mais a recusa da versão atual fora de X.Y.Z, registrada como decisão técnica no pedido (falha fechada, com teste e M4). Nada além disso.
- Ordem das recusas, conferida por sonda numa pasta descartável (manifesto e CHANGELOG em 0.3.0, um fragmento): `release 0.3.0` cai antes na entrada já existente do CHANGELOG.md (a mensagem com `--anexar`, que é a útil); `0.2.10` cai no patch até 9; `0.2.9` cai em "não é maior que a atual 0.3.0"; `0.4.0` passa e grava. A recusa nova de versão vem depois de `ler_manifestos` (que já recusou link, JSON inválido e chave repetida) e antes da primeira escrita.
- Comparação numérica: tupla de inteiros, não texto; `0.10.0` sobre `0.9.9` aceita, coberta por `test_versao_maior_com_zero_sem_zero_a_esquerda_e_aceita`, e o `<=` (não `<`) protegido por M2 com o caso igual.
- Regex de zero à esquerda `(?:^|\.)0\d` roda depois do `fullmatch` X.Y.Z, então só vê partes numéricas: casa `01`, `0.07`, `0.47.09` e deixa `0`, `10`, `0.10.0`.
- Testes: cada recusa confere rc 1, o trecho da mensagem e que CHANGELOG.md, manifesto e fragmento ficam intactos; o helper `_recusada_sem_mexer` evita repetição.
- Commit único, Conventional Commits em português, fragmento em `changelog.d/` presente.
- Dígitos não ASCII (`\d` do módulo `re` casa dígito Unicode nas linhas 181, 200 e 202): é o A1 bloqueante da segurança (`docs/security/v048-changelog-versao-valida.md`, sondas S1 e S2), que cito sem refazer; a correção dele volta ao autor e passa por este review pelo delta.

## Parecer
Aprovado no 410c1875 quanto a código, testes, mutantes e ordem das recusas. O PR segue reprovado pela segurança (A1), e a correção dele muda o patch: este parecer será revalidado pelo `forge-check parecer delta` no head novo.
