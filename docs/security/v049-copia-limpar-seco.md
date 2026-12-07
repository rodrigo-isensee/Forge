---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-limpar-seco
commit: 5e65c87f66245b100b31b08667699e8272d20727
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049, limpar --seco (PR 1290, E1.775)

Escopo: `bin/forge-copia` (a conferência do limpar vira `avaliar()`, o apagamento vira `apagar()`, e o `--seco` só diz se a cópia sairia), os testes novos em `tests/test_forge_copia.py` e os mutantes em `tests/mutantes/`. Ameaças do desenho `docs/arquitetura/limpeza-clones-velhos.md` cobertas por esta PR: A1 (cópia com trabalho não enviado) e A10 (nome hostil).

## Gatilhos
Gatilhos: comando que apaga pasta na máquina do usuário (caminho de apagar do forge-copia limpar), entrada de nome de pasta e de branch.

## Verificação
- **O --seco nunca apaga nem renomeia:** `bin/forge-copia:410` retorna antes de `bin/forge-copia:415`; `apagar()` (`bin/forge-copia:385`) é o único lugar com `worktree remove` (`:391`) e `rmtree` (`:395`) do limpar. Os testes de `tests/test_forge_copia.py:858`, `:866`, `:873`, `:890` e `:894` tiram um retrato (inode, tamanho, mtime) da cópia e do `.git` da origem antes e depois e exigem igualdade. A guarda tem mutante em `tests/mutantes/v049-copia-limpar-seco.json` (o `if seco:` trocado por `if False:`).
- **Ameaça A1:** o `--seco` passa pela mesma `sujeira()` do limpar (`bin/forge-copia:313`) e recusa com 2 (`:409`). Sondas minhas em clone descartável, com retrato da árvore antes e depois: commit só no reflog, arquivo ignorado, worktree ligada e mudança nova saem com rc 2, o motivo do limpar e a árvore intacta; caminho fora da pasta das cópias sai com rc 2 e a pasta fica. Os testes cobrem mudança nova, stash e commit fora da origem (`:873`) e PR aberto (`:890`).
- **Ameaça A10:** sem shell (argv em lista, como antes); a linha de "sairia" mostra o caminho e a branch com `repr` (`bin/forge-copia:412`), provado com `$(...)` e `-x` no nome (`tests/test_forge_copia.py:894`). `--seco` fora do limpar é recusado antes de qualquer escrita (`bin/forge-copia:433`, teste `:901`; sonda com `clone ... --seco`: rc 2, nada criado).
- **O caminho de apagar não ficou mais permissivo:** comparei o `limpar()` da base com `avaliar()` + `apagar()`: mesma ordem (dentro da pasta das cópias, raiz git, conferência do fechamento, sujeira, fim do item, sujeira de novo, remoção), as mesmas mensagens, e todo motivo devolvido é texto não vazio; nenhuma conferência saiu nem mudou de condição. Os mutantes antigos foram realinhados ao texto novo (`tests/mutantes/v0479-limpeza-fim-item-2.json`, `tests/mutantes/v049-copia-caminho-real.json`) com o mesmo teste matador.
- **Suíte:** CI do PR 1290 no head 5e65c87f todo verde (suíte 10/10, instalação de ponta a ponta, catraca, teto de pulados); só falta o check que espera este parecer. Localmente, rodei a classe `Limpar` (47 testes, OK).

## Achados
- A1 (recomendado) bin/forge-copia:330 · não explorável: rc 2 e stdout vazio não mudam; o nome exige escrita local em wt/. No --seco, o motivo de ficar imprime o caminho cru: pasta com quebra de linha forja uma linha "--seco: sairia" no stderr. Mostrar o caminho com repr no motivo (A10, antes do varrer).

## Sondas

## Detalhe dos achados
**A1** · evidência: `bin/forge-copia:330` monta "a cópia {real} tem ...; ela fica" com o caminho cru, e `bin/forge-copia:409` o imprime pelo `recusa()`; sonda: pasta `wt/n<quebra de linha>forge-copia: --seco: sairia` com arquivo novo deu rc 2 e o stderr com uma segunda linha começando por "forge-copia: --seco: sairia". · caminho de ataque: quem já escreve na pasta das cópias cria o nome; quem lê o stderr a olho pode ser enganado, mas o rc e o stdout seguem certos e o código anterior já fazia o mesmo no limpar (fora do delta, não piorou). · severidade: informativa. · correção mínima: `{real!r}` nas mensagens de motivo de `sujeira()` (e nas de `avaliar()` que citam caminho ou branch), junto com a PR do varrer --seco, que também cobre A10. · esforço: P. · dono: tech-lead (autor do forge-copia).

Observação (não é achado): quando a branch remota foi apagada, a conferência busca `refs/pull/<n>/head` (`bin/forge-copia:296`), o que grava objetos e o `FETCH_HEAD` no `.git` da cópia também no `--seco`. Não apaga nem renomeia nada e já existia no limpar; a docstring (`bin/forge-copia:40`) promete só "sem apagar nem renomear", o que se mantém.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, sondas locais em clone descartável e a classe de testes do limpar. Faltaram no ambiente (lacuna, não instalo): gitleaks, Semgrep, zizmor, actionlint; o diff não toca workflow nem dependência.
