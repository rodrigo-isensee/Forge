---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-erros-p2
commit: 8fb62fc063ad2efcc5add0107a12cfe067f458e4
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 erros pela ferramenta, P2 (PR 1102, E14.1167, volta 3)

- ci: 8fb62fc063ad2efcc5add0107a12cfe067f458e4 verde

Revalidação do delta `5868ab88..8fb62fc0`: só a renumeração de M42/M43 para M47/M48 em `tests/mutantes/v048-erros-p2-6.json` (o A1 da volta 2). Plano e tabela das rodadas anteriores seguem válidos. Regra `R-QA`.

## Critério → teste → resultado (só o delta)
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Ids dos mutantes únicos no conjunto das 6 specs (A1) | `bin/forge-mutante` com as 6 specs numa rodada | id repetido entre specs | passou (rc=0) |
| Mutantes M47 (`bin/forge_erros.py:276`) e M48 (`:174`) seguem mortos após renumerar | mesmo teste da S2 (ConsertoSemVermelho) | linha de guarda mudada | morreram |

## Cenários e resultado real
- Rodada das 6 specs juntas (log `/root/.forge-contrib/wt/mutantes-v048-erros-p2-qa4.log`): `bin/forge-mutante tests/mutantes/v048-erros-p2*.json` → `forge-mutante: pedido=v048-erros-p2 rev=8fb62fc063ad spec=…` (6 hashes); 48 linhas `morreu`, nenhum sobrevivente, nenhum sem veredito; M47 `morreu · bin/forge_erros.py:276`, M48 `morreu · bin/forge_erros.py:174`; rc=0.
- CI: `gh pr checks 1102` no head 8fb62fc0 (igual ao Revisar-sha): suíte 1 a 10/10, python 3.14, instalação, passos, pareceres, verificações longas, teto de pulados, catraca e conferência verdes; só `bateria (espera parecer)` pendente (espera este parecer).
- Delta sem código nem teste de produto: não há teste novo, logo sem vermelho a repetir.

## Notas
- A1 da volta 2 resolvido. `forge-check proximo --etapa E14.1167` recusa a etapa de 4 dígitos (defeito conhecido), sem efeito no parecer.
