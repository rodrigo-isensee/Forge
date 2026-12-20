---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-parecer-binario-plugin
commit: 5e6b8797e99fe200f257c3acf322fdaa2b32ab39
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-20
---
# Review de segurança: v049 (parecer-binario-plugin, PR 1620, E1.3100)

Escopo: diff `465c8929..5e6b8797` (hooks/parecer.py, hooks/_comum.py, testes, specs de mutante, medida do corpus). Só muda o texto da recusa por prazo vencido do `gh pr create`, `gh pr ready` e `gh pr merge` sem resultado gravado.

**Afrouxamento real: não.** A decisão não muda: a recusa segue com saída 2 e o mesmo motivo (`R-REVIEW`); o `contorno_do_prazo` só é montado no ramo `if motivo:` de `verificar` (hooks/parecer.py:920-923), e o ramo do heredoc pendente o ignora (hooks/_comum.py:3044-3049). Nenhum caminho novo de exceção na decisão: `branch` chega sempre como texto não vazio (os quatro chamadores barram o vazio antes), `pedida` vazio cai no marcador, `CLAUDE_PLUGIN_ROOT` vazio cai na raiz dos hooks.

**Citação para o shell e controles (pedido do brief):** caminho do plugin, branch e base passam por `shlex.quote` (hooks/parecer.py:922-923), que cita todo valor com caractere fora de `[A-Za-z0-9_@%+=:,./-]`; depois, a cauda tira espaço repetido e as categorias Cc, Cf, Zl e Zp (`INVISIVEIS`, hooks/_comum.py:3047-3048). A limpeza depois da citação nunca remove aspa simples (categoria Po), então não abre a citação: só pode trocar o valor citado (o comando apontaria outra branch), nunca virar comando. Sonda local (Python isolado e o shell, em pasta do scratchpad) com 10 branches hostis (aspa simples com `;`, substituição de comando, crase, quebra de linha, bidirecional U+202E, ESC de terminal, U+2028, separador 0x1C, valor começando por `--`, espaço não separável), mais raiz do plugin com espaço e U+202E: em todos, cada valor chegou como um argumento só e nenhum arquivo foi criado. A cauda sai sem o corte de 200, mas o tamanho é limitado pelo nome de ref do git e pela variável do ambiente do próprio Claude Code (sem fonte externa).

Fica uma recomendação: os marcadores fixos `<pedido>` e `<base>` do comando que se cola são redirecionamento no shell (A1).

Testes: `tests/test_hook_parecer_binario.py` rodado localmente, 6 testes OK (cobre raiz longa com espaço e U+202E, raiz ausente, base ausente, heredoc e o do teto). CI do head 5e6b8797 verde (run 50640524939, suíte 10/10, mutação das specs do diff, instalação, Python 3.14), fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam este parecer e o rótulo do dono.

## Gatilhos
Gatilhos: hook de portão (hooks/parecer.py, hooks/_comum.py), texto da recusa citado para o shell.

## Achados
- A1 (recomendado) hooks/parecer.py:157 · O comando para colar traz `<pedido>` (e `<base>` em :923), que o shell lê como redirecionamento: colado literal, com arquivo `pedido` na pasta roda sem o `--ref` e grava a saída num arquivo `--ref`. Correção: o pedido real (pedidos_da_branch, :924) ou marcador sem `<>`, ex. PEDIDO.

## Sondas

## Detalhe dos achados
A1 · evidência: hooks/parecer.py:157 (`CONTORNO_DO_PRAZO = "rode antes {} pr <pedido> --ref {} --base {}"`) e :923 (`"<base>"`). Reproduzido no shell local: `printf '%s|' pr <pedido> --ref feature/x --base develop` sem o arquivo `pedido` falha (rc=1, nada roda); com ele, sai `pr|feature/x|--base|develop|` e cria o arquivo `--ref`; com `--base <base>` no fim, erro de sintaxe (rc=2). Caminho: não há atacante (o texto é fixo, não vem de entrada); o risco é o agente colar o comando sem trocar o marcador, que o changelog da mudança descreve como o comando inteiro. Severidade: baixa. Correção mínima: quando `fc.pedidos_da_branch` (hooks/parecer.py:924) devolve um pedido só, usá-lo citado por `shlex.quote`; senão, e para a base ausente, marcador sem metacaractere do shell (ex.: `PEDIDO`, `BASE`), com os testes que fixam o texto (tests/test_hook_parecer_binario.py, tests/test_pr_hook_prazo.py:218, tests/test_pr_hook_rapido.py:96) ajustados. Esforço: P. Dono: o agente de construção do E1.3078 (autor do PR 1620).

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura do diff, sonda local com o shell e a biblioteca padrão, a suíte do CI do head. Sem segredo no diff (só texto, código do hook e testes).
