---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-forge-testes-mapa-workflows
commit: 8a2d81c005aa224c11bdd519f11d7f99470bb88c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 E14.931 (volta 2 do PR 1070, revalidação por delta)

Delta lido: `forge-check parecer delta` de `4d3ac7c9..8a2d81c0`; no domínio, só `bin/forge-testes` (`LEEM_POR_SCRIPT`, `:436`, somado ao plano em `:450`). A 1ª rodada fica no git (`bba9bb69`).

## Gatilhos
Gatilhos: arquivo sensível da catraca (`bin/forge-testes`), seleção dos testes que rodam para um diff em `.github/workflows/` (controle de CI).

## Estado dos achados anteriores
- A1 (recomendado): corrigido. `LEEM_POR_SCRIPT = ("test_validar_yaml_workflow",)` entra no plano de todo workflow mapeado. Sonda: `python3 -I bin/forge-testes --listar -- <w>` lista `test_validar_yaml_workflow` nos seis workflows de `.github/workflows/`.

## Delta
- **Falha fechada mantida:** a soma continua condicionada a `if lidos else None` (`:450`); a tupla nova só acrescenta testes, nunca tira o `None`. Sonda: `--listar -- .github/workflows/zzq-inedito.yml` imprime "suíte completa (... sem mapa)".
- Testes rodados no `8a2d81c0`: `tests.test_testes_tocados` inteiro, 213, OK (1 pulado); a classe `Mapa`, 20, OK.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum.
- ci: 8a2d81c005aa224c11bdd519f11d7f99470bb88c verde

Ferramentas: o delta do `forge-check`, a sonda `--listar`, os testes do módulo. Faltam no PATH o varredor de segredos e o SAST da skill (lacuna; o delta não traz segredo nem dependência).
