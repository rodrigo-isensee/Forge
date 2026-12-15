---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-h10-horas-por-entrega
commit: 7da0411d0db5a3d7f06da8ed42aa91853203d80b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049-h10-horas-por-entrega (E1.2237, PR 1494)

Revalidação. A rodada anterior (122a0aac, reprovada com A1 e A2) fica no git. Delta lido pelo `forge-check parecer delta`: `122a0aac..7da0411d`; no domínio só `bin/forge_voltas.py` (`horas_da_entrega`, `:177-180` e `:194`). Testes e specs de mutantes do delta ficam fora do domínio; li os casos novos só para conferir as sondas.

Gatilhos: controles do Forge (`bin/forge_voltas.py`, sensível da catraca); medida que vai alimentar a meta de horas da entrega grande.

## Achados anteriores
- A1 fechado: `bin/forge_voltas.py:177-180`. Uma chave com cara `<mae>-p[0-9]+` (`fullmatch`, mãe escapada) que o padrão 1..9 recusa derruba todos os campos com `nao-medido:parte-fora-do-padrao:<ID>`. Sonda S1 refeita no head: todos os campos saem `nao-medido:parte-fora-do-padrao:ENT-P10`. Variações: P0, P00, P01, P12 ao lado de P2 e `ENT-P10` em maiúsculas também saem `nao-medido`.
- A2 fechado: `bin/forge_voltas.py:194`. Com um só movimento até a chegada, `ativos[n]` vale None e o esforço sai `nao-medido:sem-tempo-ativo:<ID>`. Sonda S2 refeita no head: `esforco=nao-medido:sem-tempo-ativo:ENT-P2`, partes=2, parede=40.0.

## Verificações
- `tests.test_voltas_entrega` no 7da0411d: 15 testes OK (os novos `test_s1_*` e `test_s2_*` incluídos).
- Variações fora da cara de parte, sondadas: `ent-p1 0` (espaço), dígito arábico-índico, dígito de largura total e `ent-p10` com quebra de linha não casam nenhum dos dois padrões e somem. Não é achado: as chaves vêm de células de `docs/kanban/historico.md`, cortadas por `|` e aparadas (`bin/forge-check:7526`), e o ID de cartão do Forge é ASCII (`ID_DE_CARTAO`, `bin/forge-check:9467`). Fica como dimensão para o review da ligação, que ainda não tem chamador.
- Parte com dois movimentos no mesmo minuto soma esforço 0. Não é achado: há intervalo medido (zero). A2 tratava a falta de intervalo.
- ci: 7da0411d0db5a3d7f06da8ed42aa91853203d80b verde, fora `bateria (espera parecer)` (`gh pr checks 1494`; a suíte das 10 partes e a mutação das duas specs do diff passaram).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte: CI do head, não rerrodada inteira localmente. Ferramentas: leitura estática do delta, unittest local do arquivo e sondas locais da função com o `ctx` falso do próprio teste.
