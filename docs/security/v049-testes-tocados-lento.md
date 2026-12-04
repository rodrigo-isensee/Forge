---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-testes-tocados-lento
commit: a0971417b7aaf13e2a260d8e800a3d93db49e542
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049 (PR 1183, E1.214)

Escopo: diff `b4403ea8...a0971417` (`tests/test_testes_tocados.py` e o fragmento `changelog.d/v049-testes-tocados-lento.md`). O código de controle (`bin/forge-testes`, filtro do pre-push, nunca portão de CI) não muda; muda só como o teste dele reaproveita leituras.

## Gatilhos
Gatilhos: teste de controle (filtro do pre-push), cache que poderia mascarar leitura do arquivo atual.

## Achados

## Sondas

## Detalhe dos achados
Pergunta do brief: o cache de textos de `tests/` deixa teste de controle passar sem ler o arquivo atual? Não.

- `tests/test_testes_tocados.py:44-50` (`na_raiz`): o cache vale só quando `Path(raiz) == RAIZ` (a árvore real, resolvida); qualquer outra raiz cai em `original(raiz)` e relê o disco. Raiz relativa (`Path(".")`) não casa e também relê: o desvio é sempre para o lado seguro (sem cache). O cache é por cópia carregada (`functools.cache` dentro de cada `setUpClass`), nasce na primeira chamada do processo de teste, depois do checkout do head; nenhum teste do módulo escreve sob `RAIZ` (toda escrita vai a `self.dir`, `Path(t)` ou `Path(d)`, temporários), e os textos lidos são os do arquivo atual da execução.
- `tests/test_testes_tocados.py:56-62` (`PLANOS_DA_RAIZ`): chave só pelo caminho, compartilhada entre `MapaCobreOQueOsTestesLeem` (:553) e `MapaCobreImportacaoEVarredura` (:994); as duas usam `na_raiz(carregar())` do mesmo script, sem `mock.patch` nessas classes, então o plano é o mesmo nas duas. As asserções (`modo == "completo" or modulo in planejados`, `assertGreaterEqual(total, 40)`) ficam idênticas.
- `importados` sob `functools.cache` é função pura do texto (`bin/forge-testes:507`), mesmo raciocínio já aceito no E14.783, que esta mudança só generaliza.
- O dicionário em cache é devolvido pela mesma referência; `bin/forge-testes` só o lê (:453-469, :528-539, :607-631) e `PlanoAfetados` também (:749, :790, :813). Sem caminho de ataque: não é achado.

Sonda de confirmação (não prova bloqueante, por isso fora de `## Sondas`): com `na_raiz(carregar())`, raiz de brinquedo com `tests/test_a.py` reescrito entre duas chamadas → texto novo (relido: True); `RAIZ` duas vezes → mesmo objeto (cache: True); `Path(".")` → fora do cache (True).

CI do head a0971417: `gh pr checks 1183` rc=0, todos os jobs do PR verdes (suíte 10/10, instalação de ponta a ponta, catraca, teto de pulados); suíte não rodada nesta máquina (ordem do dono). Mutante não rodado: mudança só de teste, sem spec do item.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, sonda local com a biblioteca padrão (carga 1,76 antes), `gh pr checks`. Varredura de segredo e de workflow não se aplica (diff sem configuração nem workflow).
