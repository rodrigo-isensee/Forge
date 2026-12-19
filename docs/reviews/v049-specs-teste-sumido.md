---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-specs-teste-sumido
commit: 70bc4fdcf8bf03a24cf4b2e0e12999b4c114a51a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-18
---
# Review: v049 (SIMPLIFICA-MUTANTES lote 1, PR 1595)

Primeira rodada, diff inteiro contra a `develop` (Base-sha 573b5309bf609df96253ee48d3a51d433d27eb36): 3 commits, 4 arquivos, só JSON em `tests/mutantes/` e o fragmento `changelog.d/v049-specs-teste-sumido.md`, como a etapa pede.

## Achados
- A1 (recomendado) tests/mutantes/heredoc-rapido.json:92 · A fatia vem de `i % FATIAS_DE_FIXTURES` sobre as fixtures ordenadas (tests/test_hooks.py:763): fixture nova antes da que mata o mutante a muda de fatia e a spec passa a citar a fatia errada. Cartão: teste por nome de fixture, como `test_fixtures_do_lote_furo_hook_a`.

## Parecer
Aprovado.

- Escopo: faz o que a etapa E1.2862 pede, nem mais nem menos. Nenhum mutante apagado nem isento; nada fora de `tests/mutantes/` e `changelog.d/`; não toca `bin/`, `tests/catraca.py` nem `diario.yml`.
- Testes declarados resolvem: `python3 -I bin/forge-mutante --conferir --todas` no head não acusa mais nenhuma das 3 specs (as linhas restantes são de outras specs, lote 2). `test_fixtures_fatia_1` e `_3` existem em tests/test_hooks.py:772 e :778; os dois `PrepararEstacao` novos, em tests/test_forge.py:2044 e :2102.
- Os mutantes morrem com o teste novo: os jobs `mutação (specs do diff)` do run 50394606876 (head 70bc4fdc) dão `morreu` em todos os mutantes das 3 specs (11 em heredoc-rapido.json, 6 em heredoc-rapido-p2.json, 11 em v047-ambiente-sobrevive-1.json). A rodada local com `--processos 1` não executou: o semáforo da máquina recusou pela carga (load1/nproc 1.00, teto 0.75); vale o CI.
- Afrouxamento real: não. Troca nome de teste que não resolve (o mutante não era conferido) por um que resolve e mata; nenhum invariante, regra ou entrada de `tests/config.json` muda.
- Commits: Conventional Commits em português, um por mudança coerente; o item do Entregar tem commit. Tamanho: 0 linhas de código (só JSON de teste e fragmento).
- Regras "leitura" do diff: neutralidade (`R-NEUTRO`) sem termo de projeto; fragmento de changelog presente, `CHANGELOG.md` e versão intocados.

- ci: 70bc4fdcf8bf03a24cf4b2e0e12999b4c114a51a verde
gh pr checks 1595: tudo pass no head, fora `bateria (espera parecer)` pendente, que espera este parecer.
