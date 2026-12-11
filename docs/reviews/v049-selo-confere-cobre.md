---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-selo-confere-cobre
commit: 82060168704bd84ee7575aaac845395a785b45ae
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-11
escopo: incremental
---
# Review: v049 (o selo confere o Cobre, revalidação E1.1516)

Escopo: PR 1397, só o delta `d609bc60..82060168` (volta E1.1526). O parecer anterior (commit d609bc60) reprovou o head 3b2409ab pelos A1 a A3. O mérito da guarda já estava aprovado e não foi relido.

- ci: 82060168704bd84ee7575aaac845395a785b45ae verde
- Run 48769461122 (CI do 82060168): concluído com `success`. São 18 jobs verdes, entre eles as 10 partes da suíte e a `instalação (python 3.14)`, e 5 pulados (os de push na develop e a cobertura informativa).
- delta lido: `tests/fixtures/brief/corte-completo.md` (+1), `tests/fixtures/brief/item-so-em-etapas.md` (+1) e `tests/test_forge.py` (1 linha trocada).
- testes do delta: `python3 -m unittest` dos dois testes de `ConferirBrief` (A1 e A2) e da classe `MensagemDestinoDoBrief` (A3), no 82060168: 9 testes, OK.

A1 e A2 fecham: as duas fixtures ganham só a linha `Cobre: E1.1` e nenhuma asserção muda. O A3 fecha pela causa certa. A fixture do teste é `etapa-outro-papel.md`, que ganhou o `Cobre:` no 3b2409ab. Com isso, o `replace("Agente destino: forge:dev-exemplo\n\n", "")` deixou de casar, o cabeçalho ficou com o destino, e o caso "fora do cabeçalho" passou a dar rc 0. O `replace(..., "", 1)` volta a tirar só a linha do destino. As três asserções (rc 2, `--destino`, sem `<<<BRIEF`) ficam iguais.

As afirmações do autor conferem. `corte-sem-marca.md` não cita etapa. `pq-cmd-sem-espera.md` cita só E3.x, de outros papéis. `volta-anterior.md` já tinha `Cobre: E1.1` desde o e4d79cc5.

## Parecer
Aprovado no 82060168, com o CI do head verde. Os A1 a A3 fecham sem afrouxar nenhuma asserção.
