---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-semaforo-livre
commit: 654fdd784600300e7ee37f54505c6ccc4a633da9
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (O7 PR1, livre() do semáforo)

1.ª rodada, E14.225, PR #993 no head 654fdd78 contra a base c6edfe25.

## Escopo lido
- `hooks/pesado.py` (+18): constantes `CARGA_MAXIMA` e `FOLGA_GB` e a função pura `livre(proc, vivas, nproc)`. Nenhuma chamada nova na admissão: em `hooks/`, `livre(` só aparece na definição, e o único chamador é o teste.
- `tests/test_pesado_livre.py` (8 testes), `tests/mutantes/v048-semaforo-livre.json` (4 mutantes), `changelog.d/v048-semaforo-livre.md`.
- Tamanho (H1): 18 linhas de código, um comportamento.

## Checklist
- Pedido e desenho (`docs/devops/desenho-o7-semaforo-pesado.md`, item 1 e PR1): load1/nproc < 0,75 e MemAvailable >= 2 GB + 4 GB, ou nenhuma vez viva; sem medida e com vez viva, não admite. O código faz isso, nem mais nem menos.
- Import tardio de `agentes`: o ciclo existe (`hooks/agentes.py:83` importa `pesado`). O import fica dentro da função, depois do retorno rápido de `vivas <= 0`, e um erro de import sobe, não é engolido.
- Medida: reaproveita `agentes.medir` e `agentes.nucleos`, sem duplicar a leitura de `/proc`. `None` e `nproc` 0 caem em `False` (espera, nunca falha).
- Guardas: 4 linhas de guarda mudadas (`if vivas <= 0`, o ternário `nproc is None`, `if carga is None or ... not nproc` e o retorno com os dois limites). Os 4 mutantes morrem, mas a catraca não aceita a cobertura: a linha 176 não tem mutante, e o M4 troca o `return False`, fora do nó da condição da linha 177 (ver A1).
- Testes: bordas exatas (9/12 = 0,75 espera, 8,99 admite; 6,0 GB admite, 5,9 espera), carga por núcleo (10 em 16 e em 12), cada medida ausente em separado. O padrão `nproc=None` fica sem teste.
- Commit: Conventional Commits em português, com a etapa citada.

## Verificação
- `python3 -m unittest tests.test_pesado_livre`: 8 testes, OK.
- `bin/forge-mutante tests/mutantes/v048-semaforo-livre.json`: M1, M2, M3 e M4 morreram (spec 29a0c3bd).
- `bin/forge-mutante --cobertura --base c6edfe25`: "sem mutante · hooks/pesado.py:176 · nproc is None", "sem mutante · hooks/pesado.py:177 · carga is None or memoria is None or (not nproc)" e "por quê · :177 · M4 · a troca sai do nó da condição".
- CI do PR #993 no 654fdd78: suíte (5 partes), bateria, instalação e árvore verdes. `catraca (conferência)` está vermelha, e não por esperar parecer ou rótulo: o log diz "R-QA: guarda de hooks/pesado.py mudada sem mutante declarado" para as linhas 176 e 177, e a `catraca` repete esse resultado. Sem o CI do head verde, não aprovo.

## Achados
- A1 (bloqueante) hooks/pesado.py:176 · R-QA: a catraca (conferência) do CI está vermelha. As guardas das linhas 176 (nproc is None) e 177 (a condição) não têm mutante no nó da condição; o M4 troca o return. Declare um mutante por condição (ex.: `memoria is None` -> `False`) e teste o ramo nproc=None via FORGE_NPROC.
- A2 (recomendado) hooks/pesado.py:179 · o piso usa agentes.PISO_GB_PADRAO e ignora o piso_memoria_gb da config do projeto (agentes.piso_de_memoria). Quando o PR2 ligar livre() à admissão, passe o piso configurado para não divergir do R-TETO-DISPONIBILIDADE.

## Sondas
- S1 · bin/forge-mutante --cobertura --base c6edfe252eb20da14d82745164a86c484c57775c · espera: toda guarda mudada coberta · obtido: sem mutante em hooks/pesado.py:176 e :177; M4 sai do nó da condição

## Parecer
Reprovado, só por A1. A função está correta, segue o desenho do O7 PR1, não mexe na admissão e testa as bordas. Falta a cobertura de mutantes que a catraca exige (R-QA): sem ela, o check obrigatório segue vermelho e o merge não sai. Correção: mutantes por condição nas linhas 176 e 177, mais um teste do padrão `nproc=None` com FORGE_NPROC no ambiente. Na volta, o review lê só o delta. A2 vira cartão para o PR2 e não devolve a entrega.
