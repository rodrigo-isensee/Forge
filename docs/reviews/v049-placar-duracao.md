---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-placar-duracao
commit: 9a42eae638636fa70317c0cc2cc2d2aa75ae532b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-15
---
# Review: v049

## Achados
- A1 (recomendado) tests/test_placar_duracao.py:79 · sem a linha do total, o teste cai por KeyError em d["total"], não por asserção (o job de mutação do CI marca "(erro) o teste declarado deu erro sob o mutante"); um assertIn("total", d) antes deixaria a morte legível.
- A2 (recomendado) scripts/placar-mutacao.py:154 · o total é o teto da soma real, não a soma das linhas por spec (o próprio teste fixa 1 + 1 com total 1); a docstring e o fragmento do changelog não dizem isso e quem soma as linhas acha divergência. Uma frase na docstring basta.

## Sondas

## Parecer
Aprovado. O diff faz o que o E1.2246 pede, nem mais nem menos: cada rodada do `forge-mutante` é cronometrada com `time.monotonic()`, a linha `duracao: <spec> <n> s` (com ` recusada` na recusa) e o total saem só no stderr, o stdout e o rc 0 não mudam. A linha do mapa em `bin/forge-testes` e os dois ajustes em `tests/test_testes_tocados.py` são o escopo do E1.2310 (o mapa leva ao teste novo).

Leitura (`docs/engineering/praticas.md`, regras "leitura" que alcançam o diff): nomes claros, função `segundos` pequena e de um propósito, sem duplicação; regras com ID respeitadas (R-TETO intacto: nenhuma rodada nova, só o relógio em volta da existente; R-NEUTRO sem termo de projeto). Nenhuma linha do stderr nasce do texto do `forge-mutante` (só spec aceita e inteiros), o que o ataque 6 trava. Segurança: parecer do `security-engineer` pela classe, não refeito aqui.

Tamanho (H1): 15 linhas em `scripts/placar-mutacao.py` e 1 em `bin/forge-testes`, um comportamento. Classe C pela `bin/forge-testes` (`forge-check pr v049 --previo --base develop`, rc=0).

Guardas do diff: o piso `max(0.0, ...)` em scripts/placar-mutacao.py:138 e o ramo ` recusada` em :141 têm mutante declarado em `tests/mutantes/v049-placar-duracao.json` e teste do ramo de falha por comportamento (relógio controlado no módulo carregado, sem ler a fonte; subprocesso com ambiente limpo e `-I`). Mutação: a local foi recusada por carga; li o job "mutação (specs do diff)" do run 49534908305 no head 9a42eae6 (`--base HEAD^1`): os 6 mutantes morreram, um deles por erro (A1).

Testes do item rodados à mão nesta cópia: `python3 -m unittest tests.test_placar_duracao tests.test_placar_recusa_folga`, 15 testes OK em 5,2 s. O teste de tempo real tolera +1 s por spec, sem igualdade exata; os de arredondamento e relógio para trás não dormem.

- ci: 9a42eae638636fa70317c0cc2cc2d2aa75ae532b verde
run 49534908305 concluído com sucesso; todos os checks verdes, fora `bateria (espera parecer)`, que espera este parecer.
- suíte: rc=0 módulos=tests.test_placar_duracao tests.test_placar_recusa_folga
