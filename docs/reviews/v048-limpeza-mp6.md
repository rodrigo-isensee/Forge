---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-limpeza-mp6
commit: b8618c4418f48228fce3dc602b3b7fbaab81fc90
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: v048 (E14.692, PR 1045, 1ª rodada, ac091284..b8618c44)

## Achados
- A1 (bloqueante) bin/forge-fechar:736 · preso_na_copia tira do `fora` o que a ref remota velha do clone alcança; na branch apagada no origin sem merge (l. 809 pula o sha_confere) o commit que só o clone guarda passa por enviado e o clone sai (S1). Confira contra as pontas lidas agora, não `--remotes`.
- A2 (recomendado) bin/forge-fechar:803 · a guarda `[ ! -d "$d/.git" ]` (worktree com `.git` arquivo fica) não tem teste em LimparAntigos; hoje só o preso_na_copia a segura por acaso (worktree list > 1). Um teste com worktree antiga em wt/ fecha o ramo.
- A3 (recomendado) bin/forge-fechar:796 · `remoto_exato --nomes` roda sem o prefixo `com_teto 10`: um origin pendurado trava o passo 7 inteiro numa faxina que é só registro.

## Sondas
- S1 · clone antigo em wt/ na melhoria/y com commit enviado e a branch apagada no origin sem merge, `--limpar` · espera: clone fica (o commit não está mais no origin) · obtido: clone apagado, "apaguei 0 soltas e 1 clones", sha ausente do ls-remote

## Verificação
- ci: b8618c4418f48228fce3dc602b3b7fbaab81fc90 verde
- `gh pr checks 1045` no head b8618c44: suíte 1/5 a 5/5, instalação, bateria (passos, verificações longas, python 3.14), catraca e teto de pulados verdes.
- Local (ordem do dono 29/11 20:51): `tests/catraca.py --modo regras --base ac091284 --head b8618c44` ok; `unittest tests.test_textos_ci_custo tests.test_forge_fechar`: 70 testes OK.
- Sonda S1: subclasse temporária de `LimparAntigos` na cópia de revisão, apagada depois (fora do commit).
- Mutantes: as specs v048-limpeza-mp6{,-2,-3}.json declaram um mutante por linha de guarda do diff (M1 a M21) e o realinhamento das specs antigas (v0474-mp6-disco-2/-3, v0480-fechar-limpar-clone) acompanha a extração do preso_na_copia. A mutação é do autor (V2) e não refiz.
- Tamanho (H1): cerca de 60 linhas de código em bin/forge-fechar, dentro do teto; um comportamento.

## Parecer
Reprovado por A1. Pelo pedido, sai o clone "sem commit fora da origem", e o brief pede que nada com trabalho não enviado seja apagado. O `rev-list --all --not --remotes` do clone usa as refs `origin/*` que ele mesmo guarda, e elas não são podadas quando a branch some do origin. O filtro seguinte (pontas e heads mesclados no repositório que roda) só vê o que sobrou do primeiro. Assim, na branch enviada e depois apagada no origin sem merge (PR fechado, branch apagada por engano, sem tag `arquivo/*`), o commit está só no clone e mesmo assim ele é apagado. A linha 809 aceita a branch apagada sem o `sha_confere`, então nada mais segura esse caso.

Sugestão (a escolha é do autor): calcular o `fora` no clone contra as pontas lidas agora e os heads mesclados, e não contra `--remotes`. Por exemplo, `rev-list --all --exclude=... --not $pontas $merged_heads` com `--ignore-missing`. Quando a leitura das pontas falha, o clone fica. Precisa de um teste do caso S1 e de um mutante na linha. O limpar_clones usa o mesmo preso_na_copia, mas lá o HEAD tem de estar mesclado. Mesmo assim a correção também o protege, para as outras branches do clone.

O resto do diff confere com o pedido. A entrada solta sai só sem nada mudado há 2 dias, e a busca que falha conta como mexida. O `.git` quebrado e a worktree ficam, assim como o clone de outro origin, o clone sem HEAD, o clone da branch do item, o clone sujo e o clone com commit local. O link solto sai sem que o alvo seja seguido. Os testes novos cobrem cada ramo, menos o da A2.
