---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-selar-promove
commit: f3c25206fd846186317c4f7dbef2d4c3d1bb7433
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-22
---
# Review: v049-copia-selar-promove (PR 1658, E1.3356, revalidação da volta 1)

## Achados
- A2 (recomendado) bin/forge-copia:879 · Aberto desde a 1.ª rodada: com `deps/<chave>` ocupado, `--selar --seco` diz `promoveria` e `--selar` diz `recusada`. Vai ao segundo PR do cartão, como diz o corpo do PR.
- A3 (recomendado) bin/forge-copia:847 · Aberto desde a 1.ª rodada: se a marca `.uso` falha depois do rename da âncora, a saída diz `recusada` com o modelo já ancorado. Vai ao segundo PR do cartão.

## Sondas
- S1 · stack node-react real, node e npm reais, `NODE_ENV=production`, `--instalar`, `deps --selar`, cópia nova sem a variável · espera: `recusada`, ou cópia nova com `isarray` (dev) · obtido: `recusada: falta 1 de package-lock.json ('node_modules/isarray')`; a cópia nova instala a própria, com `isarray`

## Parecer
Aprovado. O A1 da 1.ª rodada está fechado: a instalação incompleta não vira modelo.

Li só o delta de `forge-check parecer delta docs/reviews/v049-copia-selar-promove.md`, no intervalo `32fb100f1..f3c25206f`. No domínio: `bin/forge-copia`, `changelog.d/v049-copia-selar-promove.md`, `stacks/node-react/instalar.json`, `tests/mutantes/v049-copia-selar-promove-4.json` a `-9.json` e `tests/test_forge_copia_deps.py`. O resto do parecer anterior segue valendo.

### A1 fechado
- **Sonda S1 refeita com node 24.23.0 e npm 11.21.3.** A espera parcial é recusada e a cópia seguinte instala a própria. Apagada a espera parcial, a completa é promovida, e a cópia depois dela vem do modelo com `isarray`.
- **A mesma sonda virou teste** (`Promover.test_instalacao_incompleta_nao_vira_modelo`), com o `instalar.json` real e um npm falso, sem rede.

### Regra dos opcionais ausentes (desenho, seções 2 e 3)
O código segue a regra exata: recusa lockfile sem a raiz ou com entrada que não é objeto; só `optional` igual a `true` pode faltar; e só por outra plataforma (lista não vazia de palavras simples, sem valor aceito) ou por não ser citado pela raiz nem por um presente. O campo `ausentes` é igual ao do desenho e fica na stack (ADR 0001).

Medido com o npm real num projeto com `sharp`, `vite`, `fsevents` e um workspace (97 entradas no lockfile):

| Instalação | Ausentes | Sem explicação | Resultado |
|---|---|---|---|
| completa | 70 | 0 | aceita |
| `NODE_ENV=production` | 81 | 9 | recusa |
| `npm_config_omit=optional` | 74 | 4 (os binários linux-x64) | recusa |

Isso confirma o `omit`, que na 1.ª rodada eu só tinha lido, e que o opcional desta plataforma que falta não passa. musl e arm64 não foram medidos; pela leitura, a falta não explicada recusa, que é a falha segura.

### Checklist do delta
- **Conferência trocada no meio.** O sha256 dos bytes lidos tem de estar na lista que vira âncora, e a regra nova usa esses mesmos bytes. O mérito é do `security-engineer`.
- **Tamanho (H1).** `git diff --numstat` contra a base, em `bin/`: 125 + 20 = 145 linhas, dentro de 150.
- **Testes.** À mão, só as classes `Selar` e `Promover`: 51 testes, OK. Os mutantes ficaram para o CI, com todos os jobs `mutação (specs do diff)` verdes.
- **Commits.** Ataques antes do código, depois o conserto e por fim os mutantes que faltavam. O fragmento do changelog cobre a mudança.
- **Texto do PR.** Ele diz 65 mutantes e as specs somam 66; ajuste na próxima edição do corpo, sem volta.

- ci: f3c25206fd846186317c4f7dbef2d4c3d1bb7433 verde
Do `gh pr checks 1658`: tudo concluído e verde; só `bateria (espera parecer)` está pendente, à espera dos pareceres.
