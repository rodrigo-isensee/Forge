---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-abrir-pr-escopo-raiz
commit: 8b6dbd91d9761b7faa6142c765c6d80f531106e8
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 abrir-pr-escopo-raiz (PR 1221, E1.460)

- ci: 8b6dbd91d9761b7faa6142c765c6d80f531106e8 verde
- detalhe: run CI 47514311199, Catraca 47514311245 e Obsoletas 47514311416 com `success` no head; os commits seguintes (c65c11f3, 7bb1054c) só trazem os pareceres de review e QA.

Escopo: `bin/forge-abrir-pr` (`fora_do_brief` e a chamada em `main`), `tests/test_forge_abrir_pr.py` (classe `RealinhadoComoNoEntrega`), `tests/mutantes/v049-abrir-pr-escopo-raiz.json` (M1, M2) e o fragmento `changelog.d/v049-abrir-pr-escopo-raiz.md`, de `181afe19` a `8b6dbd91`.

## Gatilhos
Gatilhos: controle do Forge (portão de escopo do brief no `forge-abrir-pr`). Afrouxa: sim, só no `forge-abrir-pr` e só até o que o `forge-check entrega` já aceita (spec de outro pedido realinhada e caso `tests/hooks/<pasta>/` lido pelo teste declarado); nenhuma regra com ID, invariante ou teste foi relaxado, e o conjunto dos portões não aceita nada novo.

## Conferência
- Paridade com o `entrega`: `bin/forge-abrir-pr:106` chama `escopo_declarado(texto, ramo, raiz, "HEAD", mb)`, a mesma função que o `entrega` chama em `bin/forge-check:12031` com a raiz, o head e a base. O realinhado (`bin/forge-check:11672-11694`) só acrescenta três classes: spec `-N` (já valia sem raiz), caso de hook lido pelo teste declarado (`:11685-11689`, leitura pela árvore sintática em `:11713`) e spec de outro pedido com os mesmos mutantes na base e no head e os arquivos mutados no declarado (`:11692`, `:11706-11710`). O teste no head (`:11690`) já era aceito pelo `aceito` do `forge-abrir-pr` (`bin/forge-abrir-pr:108`).
- Base usada: o `mb` vem de `git merge-base <base> HEAD` (`bin/forge-abrir-pr:196`); falha do git devolve rc=2 antes do escopo (`:198-200`), então o realinhado nunca roda com base vazia. Usar o merge-base, e não o próprio HEAD, impede que a spec criada só na branch passe por "realinhada" (M1 guarda isso). A spec na base já está na develop, revisada; é o mesmo ponto que o `entrega` usa para a etapa de código.
- HEAD: literal `"HEAD"` na raiz do repositório; o `origin/<branch>` lido por `ls-remote` (`bin/forge-abrir-pr:88`) tem de ser esse HEAD, então o escopo é conferido sobre o que vai ao PR.
- Oráculo: `tests/test_oraculo_*` segue aceito pelo `aceito` (`:108`), como antes deste PR (ideia ABRIR-PR-ACEITA-ORACULO, anterior); o realinhado o exclui (`bin/forge-check:11690`), então este conserto não muda nada para ele.
- Caminho novo de arquivo fora do brief: nenhum. Sonda local chamando `fora_do_brief` do head com a raiz e o merge-base reais da cópia: `bin/forge-zz`, `tests/hooks/conformidade/novo.json` (pasta não lida pelo teste declarado), `tests/mutantes/v048-outro.json` (ausente na base), `docs/security/sub/x.md` e `tests/hooks/../../bin/x.json` saíram como falta `brief:`; `tests/test_oraculo_zz.py` passou, como antes.
- Ataques do autor: A1 (spec só no head) e A2 (pasta não lida) em `tests/test_forge_abrir_pr.py:486`; a sonda da E1.454 em `:473`; A3 a A5 (isenção do dono, derivados, pareceres) seguem nos testes herdados do módulo. Rodei `tests.test_forge_abrir_pr` no head: 37 testes, OK. Mutante não rodado nesta máquina (brief); M1 e M2 ficam para o CI.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura do diff e das funções chamadas em `bin/forge-check`, a sonda local acima e o módulo de teste afetado; sem varredura de segredo, pois o diff não acrescenta configuração nem credencial.
