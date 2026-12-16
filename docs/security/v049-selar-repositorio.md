---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-selar-repositorio
commit: 4b2b3c5265ca1936bc85148c0be0879852b2325d
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-16
---
# Review de segurança: v049-selar-repositorio (PR 1558, E1.2556, revalidação da volta 6)

Gatilhos: controle do Forge (selo do brief), caminho lido de arquivo editável.

- ci: 4b2b3c5265ca1936bc85148c0be0879852b2325d verde

`gh pr checks 1558` no head 4b2b3c52 (runs 49843001180, 49843001203, 49843001380): 27 pass, 5 skipping (jobs de push na develop e a cobertura informativa), pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.

Delta lido (`forge-check parecer delta`, 6af08427..4b2b3c52): no domínio, só `bin/forge-check` (`molde_da_copia_do_parecer`: a cópia e o `git -C` sem `Repositório:` passam a casar `(?![A-Za-z0-9._/~-]*\.\.)` + `FORMA_DE_SHELL["raiz"]`). Os testes novos (S13, S14, `git -C` com `;`, cópia com `..`) ficam fora do domínio; rodei `tests.test_selo_repositorio` aqui: 47 testes OK. Sondas por script fora do repositório sobre o fixture `Base` desse módulo.

Achados anteriores:
- A7: parcialmente corrigido. S13 (`;#`), S14 (`$(...)`) e a cópia com `/../` agora dão rc=1 ("diverge do Revisar-sha"). Sem `Repositório:`, `git -C` com `/r;#`, `/r$(x)` e `/r/../s` reprova. Segue aberto pela S15, abaixo.
- A6, A5 e A2 do review: seguem fechados. S1 a S12 estão no módulo, que passou inteiro, incluindo o sufixo apagado, o texto a mais no fim da linha e o `git -C` diferente do `Repositório:`.
- Legítimos: o brief gerado sem edição dá rc=0 ("campos derivados em dia"); a S2 (a branch que anda) passa no módulo.

## Achados
- A7 (bloqueante) bin/forge-check:12379 · explorável: S15. A forma nova aceita cópia que começa com `-`: com a cópia `-f`, o selo dá rc=0 e o `git worktree add` lê `-f` como opção e o sha como pasta, e cria a branch do parecer no HEAD do código (a develop), não no Revisar-sha.

## Sondas
- S15 · gerar --codigo-em; a cópia trocada por `-f` nas duas ocorrências; brief selar --sem-selar; depois o `git -C ... worktree add` da linha no shell · espera: rc=1 no selo · obtido: rc=0 "campos derivados em dia"; o git dá rc=0 e a branch do parecer fica na develop, não no Revisar-sha

## Detalhe dos achados
**A7, gravidade baixa.** O agente e o ganho são os mesmos do A5 e do A6: quem escreve o brief antes do selo (o Jarvis, por erro do modelo ou por instrução injetada) muda o que o comando da cópia faz e o selo diz "em dia". `FORMA_DE_SHELL["raiz"]` barra metacaractere e `..`, mas não barra o `-` no começo, e no `git worktree add` o argumento com `-` na frente vira opção. Com `-f`, o sha cai na posição da pasta e o commit-ish fica vazio: o git cria a branch do parecer no HEAD, e o revisor revisa a develop sob o Revisar-sha, como na S13. Na sonda, a linha ficou `git -C <código> worktree add --no-track -b melhoria/x-parecer-revisor-exemplo-<sha12> -f <sha>`, e a branch do parecer foi parar em 0234cda (develop), não em 857f143 (Revisar-sha). A geração sempre escreve um caminho absoluto (`copia_sugerida`, em `~/.forge-contrib/wt/`), então nenhum legítimo começa com `-`. O `git -C` sem `Repositório:` também aceita `-x`, mas aí o `-C` consome o argumento como pasta e o comando falha, sem ganho.

Correção mínima (P): em `molde_da_copia_do_parecer`, exigir a `/` inicial na forma da cópia e do `git -C` (`/` seguida de `[A-Za-z0-9._/~-]*`, com a mesma lookahead que barra `..`). Teste: S15 (cópia `-f` com rc=1) e `git -C -x` sem `Repositório:` com rc=1, na função. Dono: o autor do PR (dev do `forge-check`).

## Riscos aceitos e ferramentas
Nenhum risco aceito. A suíte rodou no CI (linha `ci:` acima, verde). Aqui rodei só `tests.test_selo_repositorio` (47 OK), a S13, a S14, a cópia com `..`, o `git -C` sem `Repositório:` em seis grafias, a S15 e o legítimo. Ferramentas: leitura do código e git local. Nenhuma varredura externa se aplica.
