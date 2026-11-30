---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-hook-propria-copia
commit: 038916f8d736c79a79bfcbdbc58937cd4f2957ff
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: v048 (PR 1044, HOOK-PROPRIA-COPIA, 1ª rodada)

Gatilhos: hook de controle (R-CONFORMIDADE), descrição do limite da guarda de escrita do time.

Delta lido: `ac091284..038916f8`, um commit, só `docs/hooks.md:71` (entrada nova) e `changelog.d/v048-hook-propria-copia.md`. Código conferido contra o texto: `hooks/conformidade.py:4950-4955` (chamada) e `hooks/conformidade.py:4977-4994` (`fora_da_propria_copia`), `hooks/conformidade.py:4379-4380` (`identificar_sessao`). Não há parecer de segurança anterior desta branch: esta é a 1ª rodada.

O que o texto diz e o código faz: Write, Edit, MultiEdit e NotebookEdit (`FERRAMENTAS_DE_ARQUIVO`, `hooks/conformidade.py:57`) de quem traz `agent_id`; caminho real por `realpath` e `expandir_home`; cópia de `wt/` com `.git` aceita só o sufixo `-<papel>` com `-N` opcional; o `<branch>-c2` recusa o dono. Confere com as fixtures `propria-copia-*`. O defeito está no limite do Bash, que é o ponto do pedido.

## Achados
- A1 (bloqueante) docs/hooks.md:71 · O limite cita do Bash só a cópia alheia e, na raiz, só o `git` (protegido pela plataforma); omite que a redireção do subagente nos arquivos de trabalho da raiz passa no hook e no sandbox (S1, S2). Corrigir: dizer que o Bash do subagente grava na raiz e na cópia alheia.
- A2 (recomendado) docs/hooks.md:71 · "na sessão do Forge" promete mais que o código: a guarda só roda com a pasta corrente fora de projeto (`identificar_sessao`, conformidade.py:4379); com ela num projeto valem as regras dele. Corrigir: "com a pasta corrente fora de projeto", como no item das travas.

## Sondas
- S1 · subagente `forge:tech-lead` com `agent_id`, sessão do Forge temporária, Bash `echo x > <raiz>/hooks/x.py` no `hooks/conformidade.py` do 038916f8 · espera: o texto declarar esse caminho como aberto · obtido: rc=0 (libera); o Write no mesmo alvo dá rc=2 "raiz da sessão"
- S2 · `os.access(W_OK)` no sandbox desta sessão em `/workspaces/Forge` e `/workspaces/Forge/hooks` · espera: o texto declarar esse caminho como aberto · obtido: W nos dois; RO só em `.git`, `.git/HEAD`, `.git/index`, `.git/refs/heads`

## Detalhe dos achados
**A1.** Evidência: `docs/hooks.md:71`, frase "Limite declarado: o Bash (redireção, `git commit` e `git push` na cópia alheia) não é do hook [...]; o `git` na raiz depende da proteção nativa do `.git` da plataforma". Caminho de ataque: o subagente que erra a pasta (o cwd volta à raiz a cada chamada) ou é induzido por texto injetado grava pelo Bash em `<raiz>/hooks/` ou `<raiz>/docs/`; a raiz suja é commitada ou testada pelo dono. É o S2 da conferência E14.314 (`hook-propria-copia-sandbox.md`, branch `melhoria/v048-hook-propria-copia-sandbox`), e segue aberto. Quem lê o guia conclui que, na raiz, só o `git` importa e já está coberto, e não pede o `denyWrite` da raiz nem outra mitigação. Severidade: média (documentação de controle que esconde um caminho aberto). Correção mínima, uma frase: "Limite declarado: o Bash do subagente (redireção, `cp`, `git commit`, `git push`) não é do hook, na raiz da sessão e na cópia alheia: a grafia do shell não se fecha por texto, e o sandbox é por sessão, não por agente, e grava na raiz. O `.git` da raiz fica protegido pela plataforma, não pelo Forge (pôr a raiz ou o `.git` no `denyWrite` é decisão do dono)." Esforço P. Dono: autor do PR (`tech-lead`).

**A2.** Evidência: `hooks/conformidade.py:4379-4380` devolve `None` (o hook age como no projeto) quando a pasta corrente está num projeto, e a guarda de `hooks/conformidade.py:4950` só roda com `externo is False`. Caminho realista pequeno, porque o subagente na sessão do Forge tem a pasta corrente na raiz ou em `wt/`, mas o texto não deve prometer cobertura total. Severidade: baixa. Correção mínima: o qualificador acima. Esforço P. Dono: autor do PR.

Concordo com os A1 e A2 do QA (`docs/qa/v048-hook-propria-copia.md`): a referência a `docs/security/hook-propria-copia-sandbox.md` não resolve na develop (o arquivo está só na branch `melhoria/v048-hook-propria-copia-sandbox`, commit `270c3183`), e a pasta de saída e a de controle sob a raiz recusam (o hook barra mais do que o texto diz, o que não é risco de segurança). Não repito esses achados aqui.

CI: não aprova nesta rodada. `gh pr checks 1044` no head `044345d9` (o 038916f8 com o parecer de QA) deu `bateria (passos)`, `instalação (python 3.14)` e `catraca` pendentes e `bateria (pareceres)` vermelha (ela espera os pareceres).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do código, sonda no processo contra o hook do head (sem rede) e `os.access` no sandbox. `gitleaks` não se aplica: o delta é só texto, sem segredo em jogo.
