---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-g2-parecer-status-v0
commit: 1fb7724f99398e00153aaf0f9d2b657dfd5c2b79
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-18
---
# Review: v049 (E1.2809, PR 1582, primeira rodada)

Diff inteiro contra a `develop` (Base-sha 1e30b979): 3 commits, 7 arquivos. O código soma 26 linhas: `bin/forge_pareceres.py`, `tests/catraca.py` e `bin/forge-testes`. Isso fica abaixo do teto H1, com um comportamento só. Os outros arquivos são a lista de ataques (E1.2681), o teste novo, a spec de mutantes e o fragmento do changelog.

## CI
- ci: 1fb7724f99398e00153aaf0f9d2b657dfd5c2b79 verde

`gh run view 50192362807`: headSha 1fb7724f, `completed success`. `gh pr checks 1582`: tudo em pass ou skipping. A única pendência é `bateria (espera parecer)`, que espera o parecer (PARECER-LE-O-CI). As 10 partes da suíte passaram, assim como a instalação e a mutação das specs do diff. Não rodei a suíte inteira aqui.

## O que o item pede, contra a lista de ataques
- Achado A1 da lista `docs/security/ameacas/v049-g2-parecer-status-v0.md`: cada comentário publicado vale para um status só, nos dois leitores. No CI, `tests/catraca.py:2481-2484` dá `diverge` quando o comentário do mais novo é apontado por mais de um status da dona no contexto, entre os commits do PR. Na leitura local, `bin/forge_pareceres.py:322-323` chama `repetido` (`:331-337`) e devolve `None` com o motivo. A regra é a mesma nos dois leitores: o id numérico do comentário (`int`), contado por id do status.
- Fluxos legítimos: o `publicar` sempre cria um comentário novo (`bin/forge_pareceres.py:425`). O outro POST de status que achei no repositório é o `scripts/ci-local:658`, de contexto `ci-local`, que não aponta comentário. Nenhum fluxo legítimo fica com dois status num comentário. Os fluxos 1, 3 e 4 da seção 4 da lista (C12 incluso) ficam travados por teste nos dois leitores.
- A regravação noutro commit do PR também cai, porque `dela` cobre todos os commits do PR. Um `target_url` com outro host ou com zeros à esquerda aponta o mesmo id por `int`, então também conta.
- Ficam fora do corte, declarados no PR: o `ler` e o `agregado`, que não decidem o merge, e o reforço do registro M4.1 com o id do status. O T4, status cru com comentário novo, segue limite conhecido da Emenda CA.
- Afrouxamento real: não. A mudança só acrescenta uma condição de `diverge` ou `None` aos dois leitores e não remove nenhuma guarda nem invariante.

## Leitura
- Testes: `tests/test_pareceres_status_replay.py`, com 17 testes e rc 0 na cópia. Cobrem a S1 nos dois leitores, a regravação noutro commit e os fluxos legítimos. Também cobrem o status sem `target_url`, mais velho e mais novo, outro contexto no mesmo comentário e o commit repetido na lista. O `gh` falso é o de `tests/test_forge_pareceres.py`, sem rede.
- Mutantes: rodei `bin/forge-mutante tests/mutantes/v049-g2-parecer-status-replay.json` na cópia, no head 1fb7724f. Morreram os 7: as guardas de `tests/catraca.py:2482-2483` e de `bin/forge_pareceres.py:322`, `:336` e `:337`. Três morreram por erro do teste declarado sob o mutante. `--cobertura --base 1e30b979`: toda guarda mudada tem mutante declarado. Uma guarda por mutante, 7 no total, abaixo de 8.
- `bin/forge-testes`: o módulo novo entra na regra de `bin/forge_pareceres.py` e no FORGE_CHECK.
- Commits: Conventional Commits em português, um por mudança. O fragmento está em `changelog.d/` e o `CHANGELOG.md` não foi editado.
- Paridade: o leitor local lê o id por `s.get("id")`, e o da catraca por `t["id"]`. Sem `id`, o local agrupa todos os status na mesma chave e não vê a repetição (sonda abaixo). A catraca, nesse caso, cai fechada. A resposta do GitHub sempre traz o `id`, então não há gatilho de ataque. Por isso o achado é recomendado.

## Achados
- A1 (recomendado) bin/forge_pareceres.py:336 · `repetido` lê `s.get("id")`: status sem `id` caem na mesma chave e a repetição some, fail-open, enquanto a catraca (`t["id"]`) cai fechada. Use `s["id"]`: o KeyError vira Recusa no `vigentes`, pelo contrato da docstring.

## Sondas
- S1 · `python3 -I sonda_id.py <cópia>`: `repetido` com dois status do contexto sem `id` apontando o comentário 101 · espera: True (ou Recusa) · obtido: False; com ids 1 e 3, True

## Parecer
Aprovado. O furo A1 da lista de ataques fecha nos dois leitores com a mesma regra, os fluxos legítimos seguem valendo e os mutantes declarados morrem com o CI do head verde. O recomendado acima (paridade sem `id`) não tem gatilho de ataque e vira cartão depois do merge.
