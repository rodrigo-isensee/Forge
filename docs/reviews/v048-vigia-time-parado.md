---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-vigia-time-parado
commit: c4eba279a0a2a36ff0431e6f9d25e24ccd07421e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (E14.573, PR #1024, volta 2 no head c4eba279)

Escopo: delta da volta 2 do HOOK-TIME-PARADO-DESATUALIZADO (E14.555), depois da reprovação de segurança da volta 1 (A3, varredura quadrática) e do meu A5 (negação só colada à marca). `prs_dispensados` em `hooks/vigia.py` lê cada trecho numa passada só, com uma regex que casa, na ordem do texto, a marca negada (engolida), o `#n` (grupo 1) ou a marca (grupo 2); a negação aceita "não", "nao" ou "nunca" até duas palavras antes da marca, com espaço ou hífen.

- ci: c4eba279a0a2a36ff0431e6f9d25e24ccd07421e verde

## Revalidação no head c4eba279 (delta lido)
Delta lido: `forge-check parecer delta docs/reviews/v048-vigia-time-parado.md`, intervalo 70eb121b..c4eba279; no domínio `changelog.d/v048-vigia-time-parado.md`, `hooks/vigia.py`, `tests/mutantes/v048-vigia-time-parado.json`, `tests/mutantes/v048-vigia-time-parado-2.json` e `tests/test_hook_vigia.py`.

Achados anteriores:
- A5 (recomendado): resolvido. `hooks/vigia.py:713` aceita até duas palavras entre a negação e a marca, sem acento e com hífen; `test_negacao_ate_duas_palavras_antes_e_sem_acento_nao_dispensa` cobre as seis formas e `test_negacao_longe_da_marca_nao_a_cala` mostra o limite: a vírgula corta a negação e o `;` separa trechos.
- Tempo linear (segurança A3): resolvido. O `findall` desde o começo e `_NUMERO_DO_PR` saíram; o laço guarda o último `#n` (`hooks/vigia.py:734-739`). A regex não tem repetição aninhada sem limite (`(?:[ -]\w+){0,2}`, e `\w` não casa `#` nem separador), então o recuo por início é limitado. `VarreduraLinear` cobre 100 e 400 KB e negações repetidas abaixo de 1 s.

A regex única segue legível: a docstring diz a ordem dos ramos e o papel de cada grupo, e cada ramo tem mutante (M6 na negação, M14 e M15 no laço, M5 no último `#n`).

## Achados
- A6 (recomendado) hooks/vigia.py:718 · `_ENTREGUE_PELO` ficou com a negação antiga, só colada: "#1 não foi entregue pelo #1020" e "nao entregue pelo #1020" dispensam o #1020 (sonda à mão). Cartão para dar a "entregue/resolvido pelo" a mesma negação de `_varredura`.

## Parecer
Aprovado. O delta faz o que a volta pedia, nem mais: 23 linhas em `hooks/vigia.py`, um comportamento (a mesma dispensa, numa passada e com negação mais larga), sem rede; cada guarda mudada tem mutante declarado com teste do ramo de falha. A6 não devolve: o quadro real não usa a forma negada de "entregue pelo", e vira cartão depois do merge.

Conferido:
- CI do head c4eba279 (`gh pr checks 1024`, rc=0; `headRefOid` igual ao Revisar-sha): todos concluídos e verdes, incluindo as cinco partes da suíte, instalação, "bateria (passos)", "catraca (conferência)" e "teto de pulados".
- Testes do diff, à mão: `python3 -m unittest tests.test_hook_vigia tests.test_hook_vigia_f4`, 62 testes, OK.
- `bin/forge-mutante` nas duas specs no head: M1 a M15 morreram (M4 por erro do teste sob o mutante, que passa sem ele).
- Sondas de tempo extras, à mão: "não " seguido de uma palavra de 400 KB (0,10 s), "não-" repetido 100 mil vezes antes de "mesclado" (0,13 s), "#1" colado 130 mil vezes (0,18 s); nenhuma dispensa.
- Sondas de forma: "nao-foi-mesclado" e "NAO MESCLADO" não dispensam; "#1011 não foi mesclado e #1012 mesclado" dispensa só o #1012.
- Commit em Conventional Commits, em português, com a etapa; fragmento em `changelog.d/` atualizado; sem `CHANGELOG.md` editado.
