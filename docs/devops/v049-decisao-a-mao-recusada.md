---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-a-mao-recusada
commit: c35e4d7867b3303f0e399bc3446fb478d4a3c49b
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-18
---
# Parecer de devops: v049, DECISAO-A-MAO-RECUSADA-NA-HORA (PR 1579), revalidação E1.2771

Revalidação do parecer anterior (head 9fae4178) lendo só o delta `9fae4178..c35e4d78` (`forge-check parecer delta`). Nenhum arquivo de `.github/`, `Dockerfile*`, `compose*` ou IaC mudou.

afrouxamento real: não

- ci: c35e4d7867b3303f0e399bc3446fb478d4a3c49b verde

## O que conferi
- **Domínio do delta:** só `bin/forge-testes` entra no domínio do parecer. Acrescenta a regra `bin/forge_dono\.py` ao MAPA (testes `RODAM_OS_HOOKS` mais `test_forge_dono`, `test_forge`, `test_oraculo_v047`; os três arquivos existem). O MAPA é first-match por `fullmatch`, então a regra genérica `bin/forge` não a encobre. Só acrescenta cobertura (S1: o hook carrega `LINHA_DO_REGISTRO` desse módulo); nada sai nem é pulado. `py_compile` ok.
- **Fora do domínio, lido só por evidência de CI:** S1 e S2 (`hooks/conformidade.py`), S3/S4 (pedido por link simbólico ou duro), o caso livre que passou do p1 ao p2 e os mutantes `-4`, `-5` e `-6` são código e teste de outros pareceres. No head, `test_decisao_a_mao_recusada` roda nas partes da suíte e as sete `mutação (specs do diff)` (v048 selo 1 e 2; v049 decisão à mão, -2 a -6) estão verdes.
- **Custo do corpus (`R-CUSTO`):** `MEDIDA_DO_CORPUS` sobe de 7177351 para 7180061 (+2710 passos); acumulado +29895, +0,418% sobre 7150166 (`tests/apoio_volta_unica.py:337`, conta em `tests/provas/v0479-corpus-custo.md:669`). Dentro da alçada de custo dos hooks (até +0,5%). Sem minutos novos de CI além dos mutantes novos, em paralelo (30s a 1m23s).
- **CI do head (G3):** `gh pr checks 1579` com todos os runs no head c35e4d78: suíte 3.12 partes 1 a 10 (3m51s a 7m36s), `teto de pulados`, `instalação`, `mutação (lista das specs)`, `bateria` (pareceres, passos, verificações longas, python 3.14) e `catraca (conferência)` verdes. Isentos pelo brief e pendentes: `bateria (espera parecer)` e `catraca (espera rótulo)`. O job `catraca` aparece vermelho (4s) numa tentativa anterior do mesmo sha; a `catraca (conferência)` seguinte passou, e o check exige o rótulo do dono, fora do meu domínio.

## Veredito
Aprovado. Sem achado bloqueante nem recomendado. Afrouxamento real: não.
