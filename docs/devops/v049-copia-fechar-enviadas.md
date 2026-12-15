---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-copia-fechar-enviadas
commit: 32522593bed65d53042cbaed61f83696ae92835c
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-15
---
# Review de devops: v049 (PR 1513, atalhos scripts/jarvis e scripts/jarvis-forge)

- ci: 32522593bed65d53042cbaed61f83696ae92835c verde via 608438ffa1dd2bc7b2de173bd6aa0bb6d67243d1

## Achados

## Detalhes
Aprovado, sem achado. O diff sobre a `develop` em `scripts/jarvis`, `scripts/jarvis-forge` e `README.md` encadeia o `varrer --apagar --enviadas` depois do `varrer --apagar` ao fechar a sessão, sob um teto único.

- Teto: o resto do teto é `10#$teto_limpeza - (SECONDS - inicio)`. O teto já é validado como inteiro de 1 a 300 (`scripts/jarvis:32`, `scripts/jarvis-forge:55`), então o `10#` evita a leitura octal sem abrir entrada nova. Teto esgotado devolve 124 sem rodar o segundo passo, e o `timeout 0` (que não corta) não é alcançado.
- Falha: o rc do primeiro passo é preservado se o segundo passar, o 124 vira o aviso de corte e a falha nunca vira o código da sessão. `set -e` não interfere porque os dois passos usam `|| rc=$?`.
- Sem escalada: nenhum dos modos apaga cópia suja, com PR aberto ou em uso (a regra fica na `forge-copia`); o script não apaga nada por conta própria. O `python3 -I` e a ferramenta da vigente (jarvis-forge) ou do plugin (jarvis) foram mantidos.
- Compatibilidade: `jarvis-forge` confere se a vigente tem `"--enviadas"` e, sem ele, avisa e cai no fim do item, sem quebrar vigente antiga; `--limpar` segue só com o `varrer --apagar`.
- Pipeline: nada em `.github/`, `Dockerfile*`, `compose*` ou IaC; sem workflow novo, sem custo (`R-CUSTO`): processo local, sem rede paga.

Ferramentas: `shellcheck` nos dois scripts, limpo. `actionlint` e `zizmor` ausentes na estação, sem efeito aqui porque nenhum workflow mudou.

CI: o run do head 608438ff (descendente do Revisar-sha, com diff só em `docs/reviews/`, `docs/qa/` e `docs/security/`) está verde em tudo, inclusive suíte 1 a 10, mutação das três specs do diff, instalação e `catraca (conferência)`. `bateria (pareceres)`, `bateria` e `catraca` também aparecem como `pass`.

## Custo e rollback
Nenhum minuto de CI novo além do run do PR e nenhum recurso novo (`R-CUSTO`). Volta: reverter o commit; `FORGE_LIMPEZA=0` desliga a limpeza em runtime.
