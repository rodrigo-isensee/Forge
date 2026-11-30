---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-limpeza-mp6
commit: 1d4677fd28bf8e40d0a6774cafd938942b4f993c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: v048 (E14.695, PR 1045, volta 1, b8618c44..1d4677fd)

## Achados
- A4 (recomendado) tests/test_forge_fechar.py:406 · test_worktree_antiga_fica não separa a guarda `[ ! -d "$d/.git" ]` (bin/forge-fechar:807): com ela trocada por `[ -z 1 ]`, LimparAntigos segue verde, pois o preso_na_copia segura a worktree (worktree list > 1). Ramo seguro, sem teste próprio; resto da A2.

## Verificação
- ci: 1d4677fd28bf8e40d0a6774cafd938942b4f993c verde
- Delta lido: `forge-check parecer delta docs/reviews/v048-limpeza-mp6.md` (b8618c44..1d4677fd): bin/forge-fechar, tests/test_forge_fechar.py, tests/mutantes/v048-limpeza-mp6{,-2,-3}.json.
- CI do Revisar-sha (run 46354905504): suíte 1/5 a 5/5, instalação (python 3.14), bateria (passos, verificações longas, python 3.14, pareceres, espera parecer), teto de pulados e árvore já provada verdes; Catraca (46354905513) verde.
- Local (ordem do dono 29/11 20:51): `tests/catraca.py --modo regras --base b8618c44 --head 1d4677fd` rc=0; `unittest tests.test_textos_ci_custo tests.test_forge_fechar tests.test_fechar`: 189 testes OK.
- Mutantes novos aplicados à mão na cópia de revisão, cada um contra os testes da spec: M22, M23 e M24 mortos. A guarda da linha 807 trocada sobreviveu (A4). Arquivo restaurado, fora do commit.
- Tamanho (H1): o delta soma cerca de 10 linhas de código em bin/forge-fechar, dentro do teto.

## Parecer
Aprovado. A1 resolvida: o preso_na_copia junta ao `fora` a ponta de cada ref remota do clone (bin/forge-fechar:739) e a confere contra as pontas lidas agora e os heads mesclados. Assim a branch enviada e apagada no origin sem merge deixa o clone no lugar (test_clone_de_branch_enviada_e_apagada_sem_merge_fica, o caso da S1; M22 o mata). Leitura que falha (for-each-ref, rev-list sem o objeto, pontas vazias) mantém o clone. As pontas passam a incluir refs/pull/*/head, e o head guardado pelo PR conta como na origem (test_clone_de_branch_apagada_com_pr_sai, M23). O efeito colateral é conservador: ref remota velha de outra branch sem PR também segura o clone, o que só erra para o lado de não apagar.

A3 resolvida: `remoto_exato --nomes com_teto 10` (l. 799), e a spec M8 acompanha. A2 em parte: o teste foi escrito, mas não separa a guarda (A4, recomendado, vira cartão). A solta com repositório aninhado agora fica (find -name .git, M24), o que fecha o A1 do QA no domínio do código.
