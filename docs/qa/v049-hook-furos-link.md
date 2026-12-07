---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-hook-furos-link
commit: 1b75dc9b18426a23c20758ebbfd310b3b4b93606
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-07
---
# QA: v049-hook-furos-link (E1.875, PR 1278)

- ci: 1b75dc9b18426a23c20758ebbfd310b3b4b93606 verde (`gh pr checks 1278`: suíte 1/10 a 10/10, instalação, python 3.14, árvore já provada, verificações longas, teto de pulados e catraca verdes; só `bateria (espera parecer)` pendente, que espera este parecer)

## Achados
- A1 (bloqueante) tests/mutantes/v046-conformidade-caminho-git-4.json:1 · três mutantes da v046 (opções do ln em hooks/conformidade.py:2409, destino fora da origem em :2411) morriam na base 6783ca1b e sobrevivem no head: as fixtures bloqueia de HEAD com `ln` físico passaram a cair na regra nova e mascaram as guardas do `ln -s`. Falta fixture `ln -s` que as prove.
- A2 (recomendado) tests/mutantes/v048-git-objetos-vazios-2.json:22 · os dois mutantes realinhados (a linha 2446) citam `test_ln_lendo_objeto_pelo_rev_parse_segue_livre`, que não existe em test_doutor_objetos_vazios.py: dão "controle vermelho" no head e na base. Herdado, mas a E1.849 diz tê-los realinhado; apontar para um teste existente.

## Veredito sobre o que o dono pediu
- Trocar as fixtures -libera por `ln -s` não esconde furo no código: o comportamento está certo. Provado à mão no head: `ln -s x "$(git rev-parse --git-dir)"/HEAD -S bak`, `ln -s "$(git rev-parse --git-dir)"/HEAD -\`echo\``, `ln -s x .../HEAD`, `ln -s -t .../refs/heads x` e `ln -s -t <git-dir> HEAD` dão rc=2.
- A fixture de fora do `.git` (cwd fora de qualquer cópia) não é defeito do trecho: com `ln` físico o mesmo comando dá rc=2 (o curinga `HEA?` expande no `.git` da raiz e cai em HEAD). É a falha fechada que o trecho pede; o `ln -s` mantém a premissa da fixture (sem diretório comum).
- O custo da troca é de prova, não de código: ver A1. As fixtures de destino e de opção (`gitcomum-v3-link-destino-rev-parse-bloqueia`, `gitcomum-v3-link-destino-sufixo-bloqueia`) usam `ln` físico a HEAD e agora seriam recusadas mesmo sem as guardas de opção e de destino.
- A isenta se sustenta: `forge-mutante --cobertura --base 6783ca1b` sai rc=0 e a lista como "isenta", com a linha nova coberta pelo mutante da origem do rev-parse do pedido (morreu), G22 e G28 (morreram).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Link físico a HEAD e `*_HEAD` pelo rev-parse recusa (E1.689) | test_link_fisico_a_head_pelo_rev_parse_recusa | `ln`, `-f`, `-P`, `cp -l`, `cp -sl`, crase, aspas, ORIG_HEAD, `objects/../HEAD` | passou |
| Link físico às refs e ao packed-refs recusa | test_link_fisico_as_refs_pelo_rev_parse_recusa | variável, `--git-path`, worktrees/w/HEAD | passou |
| Curinga recusa (HEA?, refs/heads/*, packed-ref?) | test_link_fisico_por_curinga_recusa e _na_worktree_recusa | curinga no `.git` da raiz e no diretório comum | passou |
| Link simbólico, cópia e outro arquivo seguem livres (#512) | test_link_simbolico_copia_e_outro_arquivo_seguem_livres | `ln -s`, `cp -s`, `cp`, `ln description` | passou (não cai na base: guarda de regressão) |
| Fixtures `ln -s` e gitcomum | test_hook_git_comum | origem do rev-parse sem curinga, com curinga, fora do git | passou |
| Fixtures do hook | test_hooks fatias 1 a 4 | corpus de fixtures | passou (skipped 2, 0, 1, 1 por ambiente) |
| Objetos vazios no .git | test_doutor_objetos_vazios (25) | link a objeto livre | passou |
| Opções e destino do `ln -s` a HEAD (guardas v046) | nenhum | `-S`, `-t`, destino | sem teste: A1 |

## Vermelho antes do verde
Comando: `bin/forge-testes --vermelho 6783ca1b --modulos test_hook_conformidade_furos`, saída:

    vermelho: base=6783ca1b50cc head=1b75dc9b1842 módulos=test_hook_conformidade_furos (restrito por --modulos)
    revertidos à base: bin/forge-testes, changelog.d/v049-hook-furos-link.md, hooks/conformidade.py, tests/apoio_volta_unica.py, tests/provas/v0479-corpus-custo.md
    ...test_link_fisico_a_head_pelo_rev_parse_recusa · H=ok · B=falha · prova (asserção)
    ...test_link_fisico_as_refs_pelo_rev_parse_recusa · H=ok · B=falha · prova (asserção)
    ...test_link_fisico_por_curinga_na_worktree_recusa · H=ok · B=falha · prova (asserção)
    ...test_link_fisico_por_curinga_recusa · H=ok · B=falha · prova (asserção)
    ...test_link_simbolico_copia_e_outro_arquivo_seguem_livres · H=ok · B=ok · não prova (passa na base)
    contagem: não prova (passa na base)=1; prova (asserção)=4

O quinto é guarda de regressão do #512 (deve passar nos dois lados) e o mutante que força o físico o derruba.

## Mutação
`bin/forge-mutante tests/mutantes/v049-hook-furos-link.json`: os sete mutantes do pedido morreram (linhas 2412, 2412, 2419, 2418, 2438, 2446, 2413 de hooks/conformidade.py).
Specs realinhadas, no head: v046 caminho-git-4 e -5 rc=1 por quatro sobreviventes. Na base (cópia de 6783ca1b, mesma rodada) os mesmos quatro: três morriam e um já sobrevivia (`no_git`, hooks/conformidade.py:2856, herdado, fora do diff). Os três novos são o A1. v048 objetos-vazios-2: rc=2 por dois "controle vermelho" iguais na base (A2).
`--cobertura --base 6783ca1b`: toda linha de guarda mudada tem mutante declarado; a condição editada é a isenta.

## Fora do que rodei
Suíte inteira e mutação grande: no CI (check-runs do head acima).
