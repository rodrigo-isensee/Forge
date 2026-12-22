---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-selar-seco
commit: 19b456e3802b93054c656bbbd8df793645abf5ab
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-22
---
# Review: v049, E1.3295 (PR 1653, P2b da cópia leve: `forge-copia deps --selar --seco`)

Primeira rodada, no head 19b456e3802b93054c656bbbd8df793645abf5ab sobre a base b673bde27d1ec35d47681dd41ff3fefe81ba82ba.

## Achados
- A1 (bloqueante) bin/forge-copia:684 · P2.6 furado: o alvo resolvido só pelo texto ignora os links da própria espera. `dm/s -> ..` e `dm/l -> s/../fora` passam, e `l` aponta para fora da espera (S1). Resolva o alvo seguindo os links do manifesto, ou recuse `..` depois de um link, com teste.
- A2 (recomendado) bin/forge-copia:694 · O `subconjunto-json` aceita o `.package-lock.json` com `packages` vazio (risco registrado pelo autor). Leve ao desenho do P2c a conferência nos dois sentidos (as chaves do lockfile, fora a raiz "", presentes no arquivo instalado), antes de a promoção reusar esta função.

## Sondas
- S1 · espera do teste Selar com `dm/s -> ..` e `dm/l -> s/../fora`, manifesto regravado, `forge-copia deps --selar --seco` · espera: recusaria (link para fora da cópia) · obtido: rc 0, promoveria; realpath(dm/l) = deps-espera/fora

## Parecer
Reprovado por A1.

- **A1** (bin/forge-copia:682-686, usado em :728). A contenção léxica do P2.6 junta `<pasta>/<modelo>/<dirname(rel)>/<alvo>` e normaliza sem saber que um componente do alvo pode ser outro link da mesma árvore. O kernel resolve `s/..` como o pai do alvo de `s`, não como o pai de `s`. Com `dm/s -> ..` (alvo dentro: `<pasta>`) e `dm/l -> s/../fora` (texto: `<pasta>/dm/fora`), o `l` real fica em `<pasta>/../fora`. Na espera isso é `deps-espera/fora`; na cópia que receber o modelo no P2c (pasta `.`), é `<pasta das cópias>/wt/fora`, a pasta das outras cópias. A sonda S1 está no scratchpad do review (`sonda_link.py`, subclasse de `Selar`): sai rc 0 com `promoveria`. O requisito do P2.6 (`ataques-copia-leve-l6a-2112.md:73`) é que o alvo "tem de ficar dentro do topo". O código segue o método do desenho (léxico), mas não a garantia dele. O modo seco não escreve, mas o produto deste item é dizer se a espera promoveria, e o P2c vai reusar a função. Gatilho: o agente no sandbox escreve em `deps-espera`. Sugestão, ainda só pelo texto e sem tocar o disco: resolva o alvo trocando cada prefixo que é link na `lista` pelo alvo dele, com teto de saltos e recusa no ciclo, ou recuse todo alvo com `..` depois de um componente que é link na `lista`. A segunda opção é mais simples e não recusa os dois links legítimos do teste (a). Para o caso, um teste em `test_link_de_pasta_ou_para_fora_recusa` e um mutante por guarda nova. O item já está no teto (150 linhas em `bin/`), então a correção pede `teto: excedido, <n> linhas, <motivo>` no PR ou um enxugamento equivalente.
- **A2.** Não bloqueia. O manifesto segue conferido, e o conteúdo dos pacotes já não é ligado à integridade do lockfile em nenhum dos modos. Isso é decisão do desenho (C7, D2), e a segurança dá o parecer dela.

Checklist (skill `engineering-practices`):
- Escopo: faz o P2b do desenho (`desenho-copia-leve-2112.md:53`), sem a promoção (P2c) nem a limpeza (P4). As opções seguem a regra do `base`, e `stacks()` foi extraída sem mudar o comportamento do `instalar` (a stack inválida ainda sai 1 na mesma ordem; o `test_instalar_json_invalido_sai_1` cobre). Também confere a chave recomposta com os mesmos 8 componentes do `componentes`/`chave_de`, o lockfile aberto pelo nome da vigente (C7-cond-1) e o número de árvores pelo `locais_no_texto` (mesmo tamanho que o `locais` do C6a).
- ADR 0001: nenhuma linguagem no `bin/`; o nome `.package-lock.json` vem do `instalar.json` da stack.
- Erros: `OSError`, `ValueError` (com `JSONDecodeError` e `UnicodeDecodeError`) e `RecursionError` viram `ilegível` por espera, sem traceback. O `instalar.json` inválido sai 1, e `deps-espera` como link sai 1 com a linha `recusaria deps-espera`.
- Tamanho (H1, `tamanho-por-item.md`): `git diff --numstat` dá 137+13 = 150 em `bin/`, no teto. `stacks/` e `tests/` ficam fora da contagem do Forge.
- AR-12: as três specs antigas com o `de` na linha mudada (`v049-copia-leve-1.json`, `v049-copia-limpar-seco.json` e `v049-copia-varrer-seco-2.json`) foram alinhadas, e os jobs de mutação delas estão verdes no CI. Nenhuma recorrência nova, e A1 não tem classe em `achados-recorrentes.md`.
- Ferramentas (citadas, sem refazer): os 10 jobs `mutação (specs do diff)` estão verdes no CI do head (as 7 specs `v049-copia-selar-seco*` e as 3 alinhadas), e o `mutação (lista das specs)` também. Não há shell no diff, então não há shellcheck. À mão, rodei só o teste novo: `python3 -m unittest tests.test_forge_copia_deps.Selar` deu 20 testes, OK em 8,8 s.
- Riscos do autor: o `git` pelo `PATH` em `raiz()` e `cruza_o_sandbox` é padrão anterior ao diff (o `base` já faz igual) e fica com o parecer da segurança (`R-SEGURANCA`). O `packages` vazio é o A2.

- ci: 19b456e3802b93054c656bbbd8df793645abf5ab verde
O `gh pr checks 1653` no head: tudo verde fora `bateria (espera parecer)`, que espera o parecer.
