# Bug: rótulo ou edição durante a espera cancela a perna CI e o amarelo não é gravado ou não fecha

- Severidade: média (sinal informativo errado; não é check exigido, o merge segue barrado pelo `bateria` ausente)
- Responsável sugerido: devops-engineer (autor do `espera.yml`)
- Ambiente: `.github/workflows/espera.yml` no head 0567d10f (PR 1041)

## Passos
1. Abrir ou enviar commit no PR: o run Espera começa e a perna CI espera o `bateria` (cerca de 20 min).
2. Antes do fim, o dono aplica o rótulo (evento `labeled`), ou o corpo do PR é editado (`edited`).
3. O novo run cai no mesmo grupo `espera-<PR>` com `cancel-in-progress: true` (linhas 19 e 20) e cancela o run em espera.
4. A perna CI do run novo sai em `espera.yml:57` ("não reroda o CI: nada a esperar"), sem gravar nada.

## Esperado
O status `bateria (espera parecer)` fica amarelo até o `bateria` existir e vira success quando ele passar.

## Obtido
Ninguém mais espera o CI: se o pending ainda não foi gravado, o amarelo nunca aparece; se foi, nunca fecha. O teste novo cobre a perna CI e o filtro por evento isoladamente (`roda()` roda um evento só); nenhum guarda a interação com o grupo de concorrência.

## Evidência
Leitura do arquivo (`concurrency` nas linhas 18 a 20, saída em :57) e achado A5 do parecer de review no mesmo head. Correção sugerida: grupo por tipo de evento (rótulo e edição separados de push) ou `cancel-in-progress` só para `synchronize`, com teste de fixação.
