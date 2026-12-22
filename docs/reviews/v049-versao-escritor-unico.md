---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-versao-escritor-unico
commit: 60a7ac9470eb81405fe48680cee848585cabf69c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-21
---
# Review: v049 (PR 1646, PR-1c1: escritor único da marca `Guarda: não` no `bin/forge-changelog`)

Etapa E1.3249, revalidação depois da volta 2. Primeira rodada no head `c36abd1` (aprovado), volta 1 no head `f16b22c` (aprovado); esta no head `60a7ac9`.

## Achados
- A1 (recomendado) bin/forge-changelog:236 · `conferir_sem_guarda` mede só `tag..HEAD`: com `hooks/h.py` alterado e não commitado, `release 0.2.0 ... --sem-guarda` deu rc=0 e gravou a marca. A publicação re-checa no `GITHUB_SHA` (desenho §2 item 4, PR-1c2); recusar árvore suja em caminho de guarda fecha o furo local.
- A2 (recomendado) bin/forge-changelog:42 · o comentário cita `normalizar_marca`, mas a função se chama `tem_marca`; alinhe o nome.

## Revalidação
Delta lido: `forge-check parecer delta docs/reviews/v049-versao-escritor-unico.md` (revalida: sim; `bin/forge-changelog` mudou depois do parecer), commits `2773a20` e `60a7ac9`: `bin/forge-changelog` +11/-2, `tests/test_changelog_guarda.py` +25/-1, `tests/mutantes/v049-versao-escritor-unico-6.json` novo. O resto não foi relido.

- `tem_marca`: depois do NFKC e do descarte de `Cf`, a tabela `DOIS_PONTOS_PARECIDOS` leva 8 dois-pontos parecidos a `:` antes da regex; fecha o achado A3 do QA (U+2236 e U+A789 escapavam do NFKC). Vale em todos os pontos que já usam `tem_marca`.
- `conferir_marcas_novas`: a marca nova aceita agora exige a versão do PR em X.Y.Z e chama `conferir_sem_guarda` da versão do PR, a mesma função do `release --sem-guarda`; subir a versão à mão, tocar `bin/` e escrever a linha reprova (achado A3 da segurança). Falha fechada: sem tag anterior, recusa; os jobs do CI que rodam o `conferir` usam `fetch-depth: 0`, então as tags existem no caso legítimo.
- Testes: 3 novos (bump manual com marca e `bin/` tocado reprova; o mesmo sem marca passa; versão fora de X.Y.Z reprova) e 2 grafias a mais no teste de fragmento. Rodei `tests.test_changelog_guarda` com o ambiente limpo: 28 OK.
- Mutantes: um por linha de guarda mudada, em `tests/mutantes/v049-versao-escritor-unico-6.json` (a tradução dos dois-pontos, a chamada do `conferir_sem_guarda` e a forma X.Y.Z), cada um com o teste do ramo de falha. O `forge-mutante` local recusou pela carga da máquina (semáforo acima do teto); o job `mutação (specs do diff)` dessa spec está verde no CI do head, que eu cito sem refazer.
- Tamanho: o delta soma 11 linhas de código; o item continua dentro do teto H1, com um comportamento.
- Commits: dois `fix` em Conventional Commits, em português, um por achado.
- A1 e A2 continuam como recomendados e não devolvem (`R-REVIEW`): o delta não mexe neles e nenhum defeito foi provado. O A1 só vale para a árvore local: no `conferir` do CI a árvore está limpa.
- Segurança: parecer próprio do `security-engineer`; não refeito aqui.

## Parecer
Aprovado.

- ci: 60a7ac9470eb81405fe48680cee848585cabf69c verde
`gh pr checks 1646` no head: suíte 10/10, instalação, mutação de cada spec (inclusive a -6), catraca, bateria e teto de pulados verdes; só `bateria (espera parecer)` está pendente, esperando os pareceres.
