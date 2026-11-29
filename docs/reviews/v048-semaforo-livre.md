---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-semaforo-livre
commit: 4a40c34cf7abc00288630c0d82ae12f53c5b154d
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (O7 PR1, livre() do semáforo)

Revalidação, E14.230, PR #993 no head 4a40c34c. Leio só o delta da volta 1 (8ef5bb90..4a40c34c); a 1.ª rodada (E14.225, head 654fdd78) reprovou só por A1.

## Escopo lido
- `forge-check parecer delta docs/reviews/v048-semaforo-livre.md`: "revalida: sim (este parecer barrou: o último parecer não é aprovado)".
- delta lido: `tests/mutantes/v048-semaforo-livre.json` (+40 -0, M5 a M8) e `tests/test_pesado_livre.py` (+9 -0, um teste novo). `hooks/pesado.py` não mudou no delta.

## Checklist
- A1 da 1.ª rodada: resolvido. M5 troca a condição da linha 176 (`nproc is None` -> `False`); M6, M7 e M8 trocam cada termo da condição da linha 177 (`carga is None`, `memoria is None`, `not nproc`), dentro do nó da condição, não o `return`. Um mutante por condição.
- Cada mutante morre por asserção: com a condição invertida, a medida válida de `test_ociosa_com_vez_viva_admite` passa a dar `False`; no M5, `nproc` fica `None`, `not nproc` devolve `False` e o `assertTrue` com FORGE_NPROC=16 falha.
- Teste novo `test_nproc_omitido_usa_o_nucleos_do_ambiente`: cobre o padrão `nproc=None` pelos dois lados da borda (10/16 admite, 10/12 espera), com `mock.patch.dict` em `os.environ`, que restaura o ambiente. Determinístico, sem depender dos núcleos da máquina.
- Commits: Conventional Commits em português, com a etapa citada.

## Verificação
- `python3 -m unittest tests.test_pesado_livre`: 9 testes, OK.
- `bin/forge-mutante tests/mutantes/v048-semaforo-livre.json` (rev 4a40c34cf7ab, spec f1211cc3): M1 a M8 morreram; M5 em :176, M4 e M6 a M8 em :177.
- `bin/forge-mutante --cobertura --base c6edfe25`: "coberta" em :172 (M1), :176 (M5), :177 (M6, M7, M8) e :179 (M2, M3); nenhuma linha "sem mutante".
- `catraca (conferência)` e `catraca` verdes no head 4a40c34c.
- ci: 4a40c34cf7abc00288630c0d82ae12f53c5b154d verde

## Achados
- A2 (recomendado) hooks/pesado.py:179 · da 1.ª rodada, segue como cartão para o PR2: o piso usa agentes.PISO_GB_PADRAO e ignora o piso_memoria_gb da config do projeto; ao ligar livre() à admissão, passe o piso configurado (R-TETO-DISPONIBILIDADE).

## Sondas

## Parecer
Aprovado. O delta fecha o A1: cada condição das linhas 176 e 177 tem mutante que morre por asserção, o padrão `nproc=None` tem teste, a catraca (conferência) está verde e o CI do head está verde por inteiro. A2 não devolve a entrega e vira cartão para o PR2.
