---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-hook-leitura-com-variavel
commit: 63845d00529efd05fbff0e1cf9ee748553fea810
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-02
---
# Review de segurança: v048, HOOK-LEITURA-COM-VARIAVEL, volta 1 (E14.1415 sobre E14.1389)

Revalidação só do delta. A rodada anterior (head 91cb3619, commit 7254b99e2) fica no git. Delta lido por `forge-check parecer delta` (91cb3619..63845d00). No domínio: `hooks/conformidade.py` e `tests/test_hooks.py`. Fora do domínio, lidos só para conferir N2, N24 e N25: `tests/mutantes/v048-hook-leitura-com-variavel{,-2}.json`.

## Gatilhos
Gatilhos: controle protegido (hook `conformidade`, R-CONFORMIDADE), afrouxa recusa (título com [afrouxa-regra], rótulo do dono).

## Sondas

## Detalhe dos achados
Achados anteriores:
- A1 (recomendado): corrigido. `hooks/conformidade.py:1102` agora só aceita a atribuição depois do início da linha ou de `;`; o `&&` continua aceito depois dela. Os casos de abuso ficam em `tests/test_hooks.py:3016` (`&&` e `||` antes da atribuição) e no bash, em `_nao_grava`, com `f=--output=a.md` herdado do ambiente. A fonte `cd /r/wt && f=a.md` virou `cd /r/wt; f=a.md`.
- A2 (recomendado): corrigido. `hooks/conformidade.py:1090` recusa qualquer nome terminado em `_proxy`, também como variável de `for`. Os casos ficam em `tests/test_hooks.py:3017`.

Nenhuma escrita ficou menos protegida. As duas mudanças só estreitam o que é aceito: o prefixo passou de `^|;|&&` para `^|;` e os nomes aceitos agora excluem os terminados em `_proxy`. A única troca no corpus de liberadas é a fonte `cd … &&`, que passou para `;`. O teste no bash agora roda fonte × leitura, fonte × escrita e os abusos, e exige exatamente as 50 leituras (`tests/test_hooks.py:3047`). Resolve o achado A1 do QA.

Sondas locais da função, todas recusadas: atribuição dentro de `if … then`, de `while … do`, de `case`, e de grupo depois de `&&`; `&&` ou `||` seguido de quebra de linha antes da atribuição; `&&` sem espaço; `HTTPS_PROXY`, `http_proxy`, `all_proxy`, `x_proxy`. Aceitas e inofensivas: `f=a; …`, `f=a && …`, `no_proxyx=a; …` (não é nome de proxy) e `f=a;; …` (erro de sintaxe no bash, nada roda). Recusas conservadoras, sem risco: `x || :; f=a; …` e `x && :; f=a; …`.

Mutantes conferidos numa cópia descartável do head: N24 (prefixo com `&&`) derruba `_recusa_toda_escrita` (caso `&& antes da atribuição`) e `_nao_grava`. N25 (sem a recusa de `_proxy`) derruba `_recusa_toda_escrita` nos casos `https_proxy`, `no_proxy` e `for com proxy`. N2 ajustado (nome com maiúsculas) derruba `_recusa_toda_escrita` no caso `PATH`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Os 3 testes de abuso (`test_leitura_com_variavel_da_linha_libera`, `_recusa_toda_escrita`, `_nao_grava`) passam no head. Sem PR aberto, a suíte inteira fica para o CI do PR, e este parecer não afirma CI verde. Revisão estática, por leitura e por sondas da função, sem ferramenta externa.
