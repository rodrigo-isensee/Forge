---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v049-h10-horas-por-entrega-grande
commit: a6bd1c9cafc81e9752cce05832f4646fcb8cc328
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: a linha `grande:` do `voltas --tempo` (PR 1919, E900.570)

## Parecer
Aprovado, sem achado próprio.

- ci: a6bd1c9cafc81e9752cce05832f4646fcb8cc328 verde

Lido uma vez nos check-runs do próprio commit: suíte nas 10 partes, mutação da spec do diff, verificações longas, instalação e catraca verdes. Os commits seguintes da branch só trazem os pareceres de segurança e de QA.

afrouxamento real: não. O diff acrescenta uma linha informativa à saída de um comando só de leitura. Não toca hook, regra, catraca, workflow nem `tests/config.json`, não muda código de retorno e não remove nem altera teste existente.

## O que foi conferido
- **A linha `entrega:` não mudou.** `linha_da_entrega` e `horas_da_entrega` estão fora do diff, e a chamada só ganhou um `print` depois do que já havia. O teste novo compara a linha `entrega:` inteira.
- **Nenhum leitor quebra.** A busca em `bin/`, `scripts/`, `hooks/`, `.githooks/`, `.github/`, `skills/`, `agents/` e `templates/` não achou programa que leia a saída de `voltas`. Quem a lê são os testes, e `tests/test_voltas_entrega_ligacao.py` filtra por ` entrega: `, texto que a linha nova não contém.
- **Metas num lugar só.** 120 e 60 são valores de código apenas em `bin/forge_voltas.py:156`; a comparação e a impressão usam as constantes.
- **Um mutante por limite.** `tests/mutantes/v049-h10-horas-por-entrega-grande.json` troca `<=` por `<` na meta e no alvo, em mutantes separados, e tem outro par para o lado de fora de cada limite. Os casos 60, 61, 120 e 121 min os separam. A condição de sem medida e a chamada também têm mutante.
- **Sem medida.** Parte aberta sai `nao-medido:<motivo>` com as duas comparações em `-`.
- **Tamanho e commits.** 15 linhas novas em `bin/`, um comportamento, teste num commit antes do código, fragmento em `changelog.d/`.

## Sobre a recomendação do QA (início da contagem)
Concordo que não bloqueia. O texto da etapa fala em primeira parte, e a linha usa a `parede` já existente, que conta também o movimento da mãe. Isso segue a meta escrita em `skills/trabalho-em-paralelo/ritmo-e-corte.md:20` ("do primeiro movimento à última parte") e mantém `minutos` igual à `parede` da linha de cima. O corpo do PR declara essa definição. Mudar o início é decisão sobre a medida, fora deste diff.

## Provas
- `python3 -m unittest tests.test_voltas tests.test_voltas_entrega_ligacao`: `Ran 58 tests`, `OK (skipped=1)`. Os testes novos do PR estão em `tests/test_voltas.py`.
- Suíte e mutação não foram rodadas à mão, por ordem do brief: valem as do CI. O log do CI não foi lido, só o estado dos checks.
