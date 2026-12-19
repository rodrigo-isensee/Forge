---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-selo-paralelo-sem-quebra
commit: 0ecd1b596ef287fcb62844a8d7a91a064d5a5afc
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-18
---
# Review: v049 (selo em paralelo sem quebra, E1.2801)

Escopo: PR 1581, primeira rodada, diff inteiro `develop` (1e30b979)...0ecd1b59 (3 commits: ataques E1.2676, código e medida E1.2678), lido contra os ataques A0 a A12 e os fluxos L1 a L7 de `docs/security/ameacas/v049-selo-paralelo-sem-quebra.md`.

- ci: 0ecd1b596ef287fcb62844a8d7a91a064d5a5afc verde
- run 50187416901 (headSha conferido, pull_request, success): suíte 10/10, instalação, passos, verificações longas, python 3.14, teto de pulados, mutação das cinco specs do diff e a lista das specs verdes; `catraca` e `catraca (conferência)` (run 50289348559) vermelhos só por R-CONFORMIDADE com os pareceres pendentes, e `bateria (espera parecer)` pendente: os três esperam parecer ou rótulo
- à mão: `python3 -m unittest tests.test_selo_paralelo` rc 0, 31 testes; mutação não rerrodada (a do CI cobre as cinco specs)

afrouxamento real: sim (R-BRIEF, corte M16: a etapa de outro papel acrescentada depois do `gerar` deixa de reprovar e entra no Fora; DECISÃO DO DONO de 16/12 10:17, opção D; rótulo `afrouxa-regra` no PR e destaque no título)

tamanho: código 132 linhas (`bin/forge-check` +106/-25, `bin/forge-testes` +1), abaixo do teto de 150 (H1); o diff passa de 600 linhas por teste (448), specs de mutante (365) e a lista de ataques (58). Não peço corte: o código é um comportamento só (selar sem quebra) e as três partes dele (completar, trava, releitura) dependem uma da outra para o A12.

## Achados
- A1 (recomendado) bin/forge-check:9139 · o A5 parou no `ETAPA_DO_PEDIDO` e no `ID_INTEIRO`: o item de Escopo ainda usa `\d` e `int()`, e o item com dígito árabe-índico (U+0663) sobrescreve o item real `E3.` no dicionário (sonda); o mesmo `\d` segue em :9169, :9639, :9777 e :9779. Levar a paridade ASCII a essas formas. Já existia na base.
- A2 (recomendado) bin/forge-check:12597 · `regravar_brief` agora grava o pedido e não apaga o `.selar-*.tmp` se a escrita falha (disco cheio): o temporário fica em `docs/pedidos/`. Apagar no erro como o `_gravar_seguro` do `forge_dono`, e um nome que não diga brief.
- A3 (recomendado) docs/regras/R-BRIEF.md:16 · o texto da regra não diz que o selo completa o Fora gerado com a etapa nova de outro papel; a exceção decidida pelo dono precisa entrar na fonte da regra (fora do `arquivos:` do brief; cabe ao Jarvis, como o PR aponta).

## Sondas

## Parecer
Aprovado. O diff faz o que o cartão pede e só isso, e cada ataque tem guarda e teste com o nome da lista:
- A0 a A6 (`completar_fora`, `bin/forge-check:12612`): título exato numa fonte só (`TITULO_DO_FORA`, usado pelo `gerar` e pelo selo); ids procurados no texto inteiro do brief; só etapas vivas (`["etapas"]`); o filtro do destino é o mesmo predicado do corte (`nome_do_papel` dos dois lados, `bin/forge-check:9423`); só acrescenta linhas no fim do bloco, sem mudar nem tirar linha; teto de ids e `TETO_DO_BRIEF` conferidos de novo; chamada só no `cmd_brief_selar`, fora do `corrigir_derivados`.
- A8: `ultimo_selo` no `selo_do_brief`; o hook barra o conteúdo antigo do mesmo nome.
- A9 e A12(b): o `conferir` roda sob a trava da gravação, relê o brief (sha) e o pedido sem o `## Histórico` e decide o "já gravado" ali dentro; dois selos do mesmo brief gravam uma linha.
- A11 e A12(a): `pedido_travado` trava a pasta (alvo estável diante do `os.replace`) e grava por temporário e troca. Conferi os escritores do pedido no repositório (`grep` de `flock`, `write_text`, `os.replace` em `bin/` e `hooks/`): os quatro da ferramenta usam a trava nova e não sobra escritor com `flock` no inode do arquivo. Não há trava aninhada no caminho do `anotar` (o `propagar_decisao` grava em `docs/briefs/`).
- Medida do corpus dos hooks: 7176267 + 1659 = 7177926, +0,388% sobre 7150166, dentro da alçada de +0,5%; a parte 7/10 do CI verde confirma.

Os três achados são recomendados e viram cartão depois do merge; o A1 vale também para o parecer da segurança (ataque A5). Commits limpos, Conventional Commits em português, fragmento em `changelog.d/`. A regra de que o selo pode reprovar com `sele de novo` numa corrida curta está declarada nos riscos do PR e é o comportamento que o A12 pede.
