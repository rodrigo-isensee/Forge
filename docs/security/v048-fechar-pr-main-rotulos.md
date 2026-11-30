---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-fechar-pr-main-rotulos
commit: 2e3903f9b57a7cf59ba0ec4688c603c924c55cbf
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (E14.468, PR 1022, 1ª rodada)

- ci: 2e3903f9b57a7cf59ba0ec4688c603c924c55cbf verde

## Gatilhos
Gatilhos: controle do Forge sobre o fluxo para a main (corpo do PR homolog -> main que informa ao dono as regras afrouxadas, R-MAIN, R-CONFORMIDADE), entrada de fonte externa (saída do gh).

## Escopo lido
Diff `1e2ac345..2e3903f9`: `bin/forge-fechar` (função nova `itens_com_rotulo`, corpo do V3), `tests/test_fechar_corte.py` (gh falso com `itens_rotulo`/`itens_falha`/`oid_99`, teste novo), `tests/mutantes/v048-fechar-pr-main-rotulos.json` (M1 a M5), fragmento do changelog.

## Análise
Invariante: a lista não omite PR rotulado da versão, não inclui PR de fora, e a falha de leitura não sai como "nenhum".

- **Sem omissão pelo rótulo.** A busca filtra pelo rótulo exato no servidor (`bin/forge-fechar:1644`), não pelo título; o gh falso devolve o #99 a mais quando falta `--label afrouxa-regra`, e o M4 morre.
- **Pertença à versão pelo grafo, não pelo gh.** O gh só dá número e merge commit; a decisão é `merge-base --is-ancestor` contra `origin/homolog` e `origin/main` (`:1649-1650`), buscadas no V1 (`:1659-1660`, que para se a busca falha). A promoção develop -> homolog é `--merge` (`:1536`), então o merge commit do item fica ancestral da homolog. Erro do git no teste da homolog (oid vazio, desconhecido, objeto ausente) leva à exclusão, e isso só ocorre quando o commit não está na homolog buscada, ou seja, fora da versão. Erro no teste da main leva à inclusão (a direção segura). O teste cobre: da versão (#874, #908), já na main (#12), só na develop (#913), oid desconhecido (#914) e linha sem commit (#915).
- **Falha de leitura distinta de vazio.** `ler` com 3 tentativas; falha → aviso no stderr e "não li (confira à mão)" no corpo (`:1645-1647`); o `local` vem antes da atribuição, então o código de retorno do `ler` é o que decide. M1 e M5 morrem.
- **Sem injeção.** O corpo vai como argumento único ao gh, sem `eval`; o número vem do `--jq` sobre campo numérico e o oid entra como argumento citado no git.

Rodei o teste novo (OK) e o `forge-mutante` da spec: M1 a M5 morreram. Lint de shell sem aviso no arquivo.

## Achados

## Sondas

## Detalhe dos achados
Sem achado. Notas sem caminho de ataque realista (proporcionalidade): `--limit 500` corta os mais antigos, que já estão na main em qualquer histórico plausível; um escritor do repositório pode tirar o rótulo de um PR mesclado e sumir com ele da lista, a mesma confiança que o `rotulo_da_promocao` já assume (a fronteira é o acesso de escrita, não este script); se o dono mesclar homolog -> main por squash, itens antigos passam a aparecer sempre (excesso, direção segura).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, unittest do teste novo, `forge-mutante` da spec, lint de shell. Varredura de segredos e de workflows não se aplica (sem workflow nem credencial no diff); a varredura de segredos não está no PATH desta estação.
