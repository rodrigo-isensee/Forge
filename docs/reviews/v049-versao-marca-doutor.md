---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-versao-marca-doutor
commit: 2bed7b2de36e9a05d8f80df0312c9c610b486ea0
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-22
---
# Review: v049 (PR 1656, PR-1b2, E1.3347, revalidação da volta 1)

Delta lido: `42b332d49..2bed7b2de`, pelo `forge-check parecer delta`. O código muda em `bin/forge_versoes.py` e `hooks/doutor.py`; o resto é teste, spec de mutantes e fragmento. O parecer anterior, reprovado em `42b332d49`, está no commit `2bda11022`; o que ele diz do resto do corte (3 s divididos, V1.1f, trava) segue valendo.

## O que fechou do parecer anterior
- **A3 (bloqueante): fechado.** O doutor passa a `ultima` que vai gravar, e `patch_sem_guarda` dá `false` se a da segunda consulta for outra (`bin/forge_versoes.py:156`). A S1 tem teste.
- **A1 (recomendado): fechado.** O teste da exceção afirma `self.hook.erros`, e o mutante que tira o `registrar_erro` morre.
- **A2 (recomendado): aberto.** O PR o declara em "Riscos e pendências" e o deixa para o PR-1e1, que lê o campo. Não bloqueia.

## Achados
- A2 (recomendado) hooks/doutor.py:108 · segue da 1.ª rodada: o motivo `erro` da segunda consulta se perde, e `false` por rede lenta fica igual a `false` por falta de marca. O PR o deixa para o PR-1e1; prender a esse corte num cartão.

## Sondas
- S1 · 1.ª saída: v0.50.1 e v0.50.2 com marca, v0.50.3 sem; 2.ª saída: a mesma sem a v0.50.3; atual 0.50.0 · espera: ultima 0.50.3 com patch_sem_guarda false · obtido: ultima 0.50.3 com patch_sem_guarda false
- S2 · 1.ª saída: v0.50.1 e v0.50.2 com marca; 2.ª saída: a mesma mais a v0.50.3 com marca; atual 0.50.0 · espera: ultima 0.50.2 com patch_sem_guarda false · obtido: ultima 0.50.2 com patch_sem_guarda false
- S3 · as duas saídas iguais: v0.50.1 e v0.50.2 com marca; atual 0.50.0 · espera: ultima 0.50.2 com patch_sem_guarda true · obtido: ultima 0.50.2 com patch_sem_guarda true

## `ultima_esperada` omitida
O comportamento é o de antes. Comparei a função de `42b332d49` com a do head, sem o parâmetro, em 20.000 saídas sorteadas (tag sem marca, sha trocado, tag anotada, versão repetida, falha de rede, versão atual ilegível): nenhuma diferença, com 1.452 casos `(True, None)`. O único chamador fora dos testes é o doutor.

## Limite que fica
Se uma tag sem marca do meio do intervalo some entre as duas consultas e a `ultima` não muda, o campo dá `true` (executado). Não é achado: a `ultima` gravada e as marcas batem com a segunda saída, e uma consulta só, feita naquele instante, daria o mesmo registro. A etapa E1.3333 aceita essa forma: `false` quando a `ultima` difere.

## Parecer
Aprovado. A correção é a mínima, cabe no H1 e só aperta: o ramo novo só devolve `false`.

- Regras "leitura" do `docs/engineering/praticas.md` no delta: nome do parâmetro, docstring e duplicação ok.
- À mão, só o que o delta toca: `tests.test_doutor`, 161 testes OK; `tests.test_versoes_marca_sem_guarda` com `PatchSemGuardaNoCache`, 48 OK.
- Mutação do delta: os 5 mutantes novos de `tests/mutantes/v049-versao-marca-doutor-2.json` morreram, e a `--cobertura` com base em `42b332d49` dá a guarda nova como coberta.
- Regras "ferramenta", citadas do CI do head: suíte nas 10 partes, mutação das 2 specs, catraca (conferência) e instalação verdes.

- ci: 2bed7b2de36e9a05d8f80df0312c9c610b486ea0 verde
`gh pr checks 1656` lido nesse head (run 51058401146, concluído com `success`): todos verdes, fora `bateria (espera parecer)`, que espera o parecer.
