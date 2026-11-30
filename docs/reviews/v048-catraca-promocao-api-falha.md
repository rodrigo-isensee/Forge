---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-catraca-promocao-api-falha
commit: 2adb607a1c204d99e9eace0b90316731cddd9f1a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: v048 E14.765 (E14.752, falha da API na promoção dá vermelho), 1ª rodada do #1060 no 2adb607a

Revisão independente do diff `c7616aea..2adb607a` (`tests/catraca.py`, `tests/test_catraca.py`, `tests/mutantes/v048-catraca-promocao-api-falha.json` e o fragmento do changelog), numa cópia própria com `+refs/pull/*/head:refs/remotes/origin/pr/*`. Fora do diff, li o consumo de `falhas` no modo regras (`tests/catraca.py:2351-2376`), `FonteGithub` (`:1608-1636`) e `candidatos_mesclados` (`:1695`).

O código faz o que o E14.752 pede: o PR candidato, os eventos e as execuções sem resposta da API passam por `falha_da_api` (`:1838`, chamada em `:1852`, `:1859` e `:1865`). A consulta vai para `falhas`, e o ramo da espera (`:2374-2376`) fica vermelho e nomeia o que não respondeu. O `liberado` por outro candidato vem antes desse ramo, então um candidato que cobre tudo continua liberando. A sonda S1 confirma isso no head. O item tem 23 linhas de código e um só comportamento (H1). Cada guarda mudada tem um mutante declarado (CPAF1 a CPAF5) e um teste de comportamento por subprocesso com `-I` e ambiente limpo.

## Achados
- A1 (recomendado) tests/catraca.py:1852 · Número no assunto que não é PR (issue ou inexistente) dá 404, um OSError em ERROS_DA_API, e vira "o PR candidato #n não respondeu: vermelho". Fecha sem desvio, mas o diagnóstico é falso; sem gatilho visto na develop. Separe 404 (sem) de falha de transporte.
- A2 (recomendado) tests/test_catraca.py:3722 · O ponto do brief, outro candidato que cobre tudo seguir liberando com um candidato sem resposta, não tem teste: o mutante `if not sm and falhas: return None` antes de :1910 passa nas 27 de RotuloDePrMesclado e só a sonda S1 o mata. Acrescente o caso S1 e o mutante.

## Sondas

## Parecer
Aprovado. Não há bloqueante: o comportamento pedido está certo no head (`RotuloDePrMesclado`, 27 testes OK; sondas S1 e S2 numa subclasse da fixture, fora da branch), e os dois achados são recomendados, que viram cartão depois do merge.

- A1: hoje é só o diagnóstico que engana o dono, sem gatilho visto na `develop` (o `git log --first-parent` de 2000 assuntos não traz `#n` fora dos formatos de PR). A correção é tratar o `HTTPError` 404 em `FonteGithub._ou_none` como "não existe".
- A2: o requisito está certo, mas nenhum teste o prende. Sonda S1: dois commits "(#9)" sobre `tests/catraca.py` que voltam ao blob do #10, sem o #9 em `pulls`, com `[afrouxa-regra` no título. No head, rc 0 e "PR mesclado #10"; com o mutante, rc 1 e a classe segue OK. Sonda S2, a mesma sem o rótulo no #10: rc 1 com "o PR candidato #9 não respondeu". O `security-engineer` chegou aos mesmos dois pontos por conta própria.
- Observação de processo, sem achado: o rótulo `afrouxa-regra` foi posto às 17:13Z, antes dos três pareceres. Ele vale pelo conteúdo (os commits depois dele são só pareceres), mas quem mescla confere os três pareceres aprovados (`forge-check classe`) antes do merge.

Verificadores: `bin/forge-mutante --processos 1` com a spec matou CPAF1 a CPAF5. `bin/forge-mutante --cobertura --base c7616aea` deu rc 0. Sem shell no diff. CI no sha revisado: run CI 46469046900 e Catraca 46470860783, os dois com success.
- ci: 2adb607a1c204d99e9eace0b90316731cddd9f1a verde
