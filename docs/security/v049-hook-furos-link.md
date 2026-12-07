---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-hook-furos-link
commit: 66349a65bfb04d805900835f848709c5ff9a844c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049-hook-furos-link (PR 1278, E1.882)

Revalidação (volta 1 do E1.849) no head 66349a65. Rodada anterior: aprovada no head 1b75dc9b (E1.876, no git). Veredito: **aprovado** no head.

## Gatilhos
Gatilhos: hook de conformidade (analisador de comando), proteção do `.git` (HEAD, refs, `packed-refs`)

## Achados

## Sondas

## Detalhe dos achados
Delta lido (`forge-check parecer delta`, 1b75dc9b..66349a65): `hooks/` não muda; no domínio só três fixtures novas em `tests/hooks/conformidade/`; fora do domínio `tests/mutantes/v048-git-objetos-vazios-2.json` (lido por ser mutante de controle).

- **Fixtures novas** (`gitcomum-v3-link-simbolico-sufixo-bloqueia.json`, `gitcomum-v3-link-simbolico-destino-rev-parse-bloqueia.json`, `gitcomum-v3-fora-do-git-fisico-bloqueia.json`): as três esperam rc=2 (recusa) e passam no head. Fixam a guarda das opções do `ln` no link simbólico (`-S`), o corte `caminhos[:-1]` com o destino começando por `-`, e a recusa física fora do git com curinga (`HEA?`), esta a lacuna que a rodada anterior deixou sem fixture. Os mutantes de `tests/mutantes/v046-conformidade-caminho-git-4.json` e `-5.json` que anulam a guarda das opções e trocam a regex dela (`hooks/conformidade.py:2409`) e o que tira o corte `caminhos[:-1]` (`:2411`), rodados aqui, morrem os três. As fixtures só acrescentam recusa ao corpus; não abrem nenhum caminho de escrita no ponteiro do git.
- **Os dois mutantes declarados equivalentes** em `tests/mutantes/v048-git-objetos-vazios-2.json`: conferido em `hooks/conformidade.py:2351` que `generico` é uma tupla de um item; `x in (g,)` e `x == g` dão o mesmo valor para toda entrada (inclusive `g` nulo), então a troca não muda o comportamento. As linhas `:2356` e `:2446` continuam cobertas por mutantes não equivalentes de `v046-conformidade-caminho-git-4.json` e `-5.json`, e os testes citados existem (`tests/test_doutor_objetos_vazios.py:94`, `:121`). A declaração não esconde furo nem reabre a escrita no ponteiro do git que a rodada anterior deu por fechada.
- **Achados anteriores**: nenhum bloqueante na rodada anterior. Os cartões 1 (`worktrees/<n>/commondir` e `gitdir` por link físico, média) e 2 (curinga contra outro repositório, baixa) ficam fora do delta e seguem como cartões abertos; o delta não os corrige nem os piora.

Testes rodados aqui, um por vez: `tests.test_hook_git_comum.HookGitComum.test_fixtures_gitcomum` (OK) e os três mutantes acima (morreram). A suíte inteira roda no CI do head: run 47906439030 em 66349a65, tudo verde (instalação de ponta a ponta incluída); só fica pendente o check que espera este parecer.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do delta, o teste de fixtures e os mutantes locais; nenhuma varredura externa.
