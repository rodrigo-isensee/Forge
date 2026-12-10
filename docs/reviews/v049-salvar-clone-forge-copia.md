---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-salvar-clone-forge-copia
commit: e04847613977f014b45b2fdf5266278f4d37bd5f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-10
---
# Review: v049 (SALVAR-RECUSA-CLONE-DO-FORGE-COPIA, PR 1388)

Etapa E1.1422, brief v049-tech-lead-763, head e0484761, base 261ce0da. Primeira rodada.

- ci: e04847613977f014b45b2fdf5266278f4d37bd5f verde

## Achados
- A1 (recomendado) hooks/salvar.py:26 · o R1 dos ataques (E1.1406) não entrou: o GIT_SEGURO segue sem `-c gc.auto=0 -c maintenance.auto=false`, e o gc automático do `commit` do salvar ainda pode rodar fora do sandbox numa cópia sem gc.auto. Anterior ao diff; vira cartão.
- A2 (recomendado) tests/test_salvar_clone_forge_copia.py:104 · o corpus de recusa não traz `gc.recentobjectshook` nem `extensions.worktreeconfig`, as duas chaves vizinhas que o comentário de FIXAS cita como o motivo da lista exata (A3 e A6 dos ataques). Acrescentar os dois casos ao subTest.

## Sondas

## Parecer
Aprovado. Faz o que o cartão pede, nem mais nem menos: `config_permitida` aceita `gc.auto=0`, `maintenance.auto=false` e `remote.origin.tagopt=--no-tags` por chave e valor exatos (dict `FIXAS`, comparação `==` sobre a saída `-z` do git), e o resto da lista segue positiva e por `fullmatch`.

Conferido na leitura:
- **Segurança (ataques E1.1406):** o conserto é mais estreito que o proposto nos ataques (lá só a chave; aqui chave e valor), então A2 (valor hostil) e A7 (valor inválido) também ficam recusados. O R2 é cumprido: nada de prefixo nem cópia da `CONFIG_PERMITIDA` do forge-copia, e o comentário de hooks/salvar.py:33-34 diz por quê. Chave repetida é conferida em cada par; chave booleana sem `=` dá valor vazio e é recusada. O git devolve seção e nome em minúsculas, e as chaves de FIXAS estão em minúsculas (A9).
- **Efeito sobre o A5:** com o valor exato, a cópia que passa ou não tem `gc.auto` (igual à base) ou tem `gc.auto=0`; o diff não alarga o risco anterior, só não o fecha (A1).
- **Testes:** vermelhos na base para os dois casos do defeito e para o teste preso ao `bin/forge-copia clone` real (subprocesso com `-I`, ambiente sem GIT_*, HOME e config global isolados, remoto bare local, sem rede); controles de outro valor, chave vizinha e origin diferente. O `bin/forge-testes` e o `test_testes_tocados` ligam o `bin/forge-copia` ao teste novo, o que prende a lista do salvar ao que o forge-copia grava.
- **Guardas e mutantes:** uma guarda mudada (hooks/salvar.py:62), um mutante declarado (SCF-M1, `== valor` trocado por `in FIXAS`) e morto na mutação oficial (`/root/.forge-contrib/mutante-1388.log`: `SCF-M1 · morreu · hooks/salvar.py:62`); o `de` do M31 em `tests/mutantes/v0481-d6-resto-5.json` foi realinhado à linha nova.
- **Tamanho:** 5 linhas de código em hooks/salvar.py e 1 em bin/forge-testes, dentro do teto H1; um comportamento só.
- **Commits:** três, Conventional Commits em português, testes primeiro (086531c6), conserto (344a5f42) e realinhamento do mutante (e0484761). Fragmento em `changelog.d/` no formato.

Sem suíte nem mutação nesta cópia (brief): CI do head (`gh pr checks 1388`) todo verde fora `bateria (espera parecer)`, pendente pelo parecer.
