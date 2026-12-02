---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-semaforo-pre-push
commit: a8476ae545a2d8723eae0dbcd94fbf8cb8f351c4
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-02
---
# Review de segurança: v048 (E14.1380, revalidação do patch do semáforo aplicado pelo dono)

- ci: sem PR (a suíte inteira fica para o CI do PR; aqui, só o teste novo)

Delta lido (`forge-check parecer delta`, fd3ebc14..a8476ae5): no domínio, `.githooks/pre-push` e `tests/test_pre_push_semaforo.py`; fora, o fragmento do changelog e `tests/mutantes/v048-semaforo-pre-push.json`. Entre fd3ebc14 e o pai de a8476ae5 só mudaram os três pareceres (`docs/qa`, `docs/reviews`, `docs/security`), logo o patch aprovado é o mesmo blob.

Conferência do commit do dono contra o patch aprovado: `docs/propostas/v048-semaforo-pre-push.patch` de `a8476ae5^` aplicado com `git apply --cached` num índice temporário sobre a árvore de `a8476ae5^` dá a árvore `71fe8d126a6c864bed4551fa2e5ac27427a444dc`, igual à árvore de `a8476ae5`; `git diff --stat` entre as duas é vazio. O commit é o patch aprovado, byte a byte, e nada mais mudou (decisões do dono 02/12 05:28 e 10:24).

## Gatilhos
Gatilhos: controle do Forge (`.githooks/pre-push`, hook `pesado`, R-TETO, R-VERIFY).

## Achados
- A3 (recomendado) .githooks/pre-push:655 · FORGE_SEMAFORO_ESPERA_S não inteiro aborta a conta depois de lançar o semáforo (órfão, sem teto) e a conta avalia o valor. Aberto como antes: o patch aplicado é o aprovado. Correção: `case "$teto" in ''|*[!0-9]*) teto=300 ;; esac` antes de lançar.

## Detalhe dos achados
Achados anteriores: A1 e A2 continuam resolvidos (código idêntico ao aprovado). A3 segue aberto e só mudou de endereço, do patch para `.githooks/pre-push:655` (`teto=$((SECONDS + teto))`, depois do `&` e do `sem_pid=$!` em 647 a 654); evidência, caminho (sem fronteira nova: a variável vem do ambiente de quem já roda o `git push`), severidade baixa, esforço P e dono (quem aplica no arquivo travado) como no parecer de fd3ebc14. Nenhum achado novo no delta.

Rodado aqui no head a8476ae5: `python3 -m unittest tests.test_pre_push_semaforo` (9 testes, OK).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: `forge-check parecer delta`, `git apply --cached` em índice temporário e comparação de árvores, o teste novo; o delta não traz credencial, dependência nem workflow.
