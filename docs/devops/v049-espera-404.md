---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-espera-404
commit: b5fa5f2246a10b4b3b4d07a5b91fd46bbecba72a
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-04
---
# Review de devops: v049-espera-404 (PR 1178, E1.194)

Escopo: `.github/workflows/espera.yml` (função `ler`, 404 transitório com no máximo 3 tentativas). Instância diferente do autor.

- ci: b5fa5f2246a10b4b3b4d07a5b91fd46bbecba72a verde

## O que foi conferido
- **Tentativas com teto:** `for t in 1 2 3`, `sleep 5` só entre elas (`espera.yml:63-71`). Só o erro com `HTTP 404` repete; outro erro sai na hora e o 404 persistente cai no `return 1`. As duas leituras terminam em `exit 1` antes do POST do status: falha fechada, nunca grava `success` nem `pending` sem ler.
- **Custo de Actions:** pior caso 2 leituras x 2 pausas de 5 s, 20 s de máquina, sob `timeout-minutes: 5`; o job continua um por conclusão de run, sem novo gatilho nem matriz. Nada pago (`R-CUSTO`).
- **Permissões e gatilho intactos:** `contents: read` no topo, `actions: read` e `statuses: write` no job, o `if` de origem e de ator e a `concurrency` não mudam; sem checkout, sem `uses:` de terceiros, sem expressão `${{ }}` dentro do `run:` (dado do evento só por `env:`).
- **CI do head:** run `CI` do `b5fa5f22` concluído verde (suítes 1 a 10, instalação, bateria passos e pareceres, verificações longas). A `Catraca` do mesmo sha está vermelha só pelo rótulo `afrouxa-regra` do dono, que vem depois das revisões; ela o pede por mudança em arquivo protegido de `.github/`. O head do PR (`7b54a7df`) só acrescenta `docs/security/`.
- **Lacuna de ferramenta:** `actionlint` e `zizmor` ausentes na estação (só `shellcheck` presente); achado da estação, não do diff. O CI segue com as guardas de `tests/test_espera_amarela.py`. Mutante: não rodei (o security já rodou M1 a M6 no mesmo código, sem mudança desde então).

## Achados
- A1 (recomendado) .github/workflows/espera.yml:62 · o arquivo temporário de `ler` nunca é apagado (runner efêmero, sem segredo); um trap de RETURN com rm -f fecharia o resíduo.
- A2 (recomendado) scripts/preparar-estacao.sh:1 · instalar `actionlint` e `zizmor` na estação para o parecer de workflow validar por ferramenta e não só por leitura.
