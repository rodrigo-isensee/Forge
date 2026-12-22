---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-selar-promove
commit: c3f9efd5c755c8e43cd2f05d3f15ecbd594483db
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-22
---
# Review: v049-copia-selar-promove (PR 1658, E1.3366, revalidação da volta 2)

## Achados
- A2 (recomendado) bin/forge-copia:884 · Aberto desde a 1.ª rodada: com `deps/<chave>` ocupado, `--selar --seco` diz `promoveria` e `--selar` diz `recusada`. Vai ao segundo PR do cartão, como diz o corpo do PR.
- A3 (recomendado) bin/forge-copia:852 · Aberto desde a 1.ª rodada: se a marca `.uso` falha depois do rename da âncora, a saída diz `recusada` com o modelo já ancorado. Vai ao segundo PR do cartão, como diz o corpo do PR.

## Parecer
Aprovado. O delta não traz achado novo.

Li só o delta de `forge-check parecer delta docs/reviews/v049-copia-selar-promove.md`, no intervalo `f3c25206f..c3f9efd5c`. No domínio: `bin/forge-copia`, `changelog.d/v049-copia-selar-promove.md`, `tests/fixtures/copia-deps/sharp-oxide.json`, `tests/mutantes/v049-copia-selar-promove-5.json`, `-7.json` e `-9.json`, e `tests/test_forge_copia_deps.py`. O head difere do `62c752dbd` só no parecer de devops. O resto do parecer anterior (commit `f3c25206f`) segue valendo.

### Citação resolvida a partir de quem cita
- **Correta.** A função `usada` procura, da pasta de quem cita para cima, a primeira entrada que existe no lockfile. A comparação passa a ser pela chave inteira, não pelo nome.
- **Não abre furo.** A cópia aninhada que é usada e falta segue recusada, mesmo com a do topo presente.
- **Sem regra de gerenciador em `bin/` (ADR 0001).** O código só conhece "chave que é caminho com `/`" e "a mais próxima vence". O prefixo (`nome_apos`), os campos que citam e a tabela de plataforma vêm do `instalar.json` da stack, que não mudou neste delta. Sem o campo `ausentes`, a função nem é usada.

Sonda minha, chamando `sem_explicacao` com o campo real da stack:

| Caso (a entrada opcional `x` falta) | Resultado |
|---|---|
| a raiz cita `x` e falta a do topo | recusa |
| `p` cita `x` e tem a aninhada; falta a do topo | aceita |
| `p` cita `x`; falta a aninhada e a do topo está presente | recusa |
| `p` cita `x`; só outro pacote tem a aninhada; falta a do topo | recusa |
| pacote local com a aninhada; falta a do topo | aceita |
| pacote local que usa a do topo, que falta | recusa |
| dois citam `x`, um pela aninhada e outro pela do topo, que falta | recusa |

### Conferência tem de ser arquivo
A comparação inclui o tipo `f` da lista, então o link cujo alvo é o sha256 do lockfile não passa mais. O mérito é do `security-engineer`.

### Checklist do delta
- **Tamanho (H1).** `git diff --numstat` contra a base `5a6daa609`, em `bin/`: 130 + 20 = 150 linhas, no teto e sem passar dele. O próximo ajuste em `bin/` não cabe neste PR.
- **Testes.** À mão, só as classes `Selar` e `Promover`: 55 testes, OK. A instalação real virou fixture sem rede, e os casos t11 a t13 e a sonda do link cobrem as guardas novas.
- **Mutantes.** As specs do item somam 69, como diz o corpo do PR. Não os rodei à mão: os jobs `mutação (specs do diff)` do CI estão verdes.
- **Commits.** Os ataques vieram antes do conserto, em commits separados, e o fragmento do changelog cobre a mudança.
- **Recomendados cortados.** O A2 e o A3 estão no corpo do PR, em Riscos e pendências, com destino ao segundo PR.
- **Desenho desatualizado, fora deste diff.** `desenho-copia-dois-sentidos-2212.md`, que fica na pasta de controle, ainda descreve a citação pelo nome (seção 2 e o limite que ela aceitava). Quem mantém o desenho deve alinhá-lo à regra da mais próxima.

- ci: c3f9efd5c755c8e43cd2f05d3f15ecbd594483db verde
Do `gh pr checks 1658`: tudo concluído e verde; só `bateria (espera parecer)` está pendente, à espera dos pareceres.
