---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-o1-espera-pendente
commit: 26a4e01620c8c55eb5433ce0e5c37d399487bc01
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-28
---
# QA: v048 O1-ESPERA-PENDENTE (PR #990, E14.190)

Escopo: `tests/catraca.py` (`so_protegido`: só mudança em arquivo protegido devolve espera, rc 3, com ou sem a marca no título), 2 testes em `EsperaNaoEVermelho`, spec `v048-o1-espera-pendente.json` (O1-M1 a M3) e M2/M3 de `v0481-espera-amarela` realinhados. Diff lido contra a Base c6edfe25. Afrouxa `R-CONFORMIDADE` só no sentido do vermelho virar pendente: a espera sai pelo `espera()` já existente, o check segue exigido e o merge continua barrado até o rótulo. Nada além disso passou: custo (`R-CUSTO`), falha do git (`NAO_LIBERAVEL`), rótulo já valendo, API sem resposta (`falhas`) e qualquer violação que não seja "mudança em <arquivo>" (`all(map(arquivo_da_violacao, viol))`) seguem o caminho de antes e saem rc 1.

- ci: 26a4e01620c8c55eb5433ce0e5c37d399487bc01 verde via 4ab74268b1f90887058ccbc40cfe47ee8cd8536c

O run do `Revisar-sha` foi substituído pelo envio dos pareceres seguintes; o descendente 4ab74268 difere só em `docs/reviews/` e `docs/security/`, e o `gh pr checks 990` dele está verde (bateria, suíte 1 a 5, instalação, catraca conferência e espera rótulo).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Só protegido, sem marca no título: rc 3 e texto "só há mudança em arquivo protegido e falta o rótulo do dono" | `EsperaNaoEVermelho.test_so_protegido_sem_titulo_e_espera_sai_3` | título sem marca | passou (vermelho na base: `B=falha`) |
| Protegido junto de outra violação (dono trocado), sem marca: segue rc 1, sem "espera" | `EsperaNaoEVermelho.test_protegido_e_dono_trocado_sem_titulo_sai_1` | caso misto | passou (passa na base por desenho: guarda do que não pode afrouxar; morre pelo O1-M2) |
| Marca no título, API sem resposta, custo e git falho seguem como antes | testes existentes de `EsperaNaoEVermelho` e `EsperaDoRotuloSoComAApiRespondendo` e M1-M8 de `v0481-espera-amarela` | API fora, título | passou |

## Provas
- Vermelho: `bin/forge-testes --vermelho c6edfe25 --modulos test_catraca`: `vermelho: base=c6edfe252eb2 head=26a4e01620c8 módulos=test_catraca`; `test_so_protegido_sem_titulo_e_espera_sai_3 · H=ok · B=falha · prova (asserção)`; `test_protegido_e_dono_trocado_sem_titulo_sai_1 · H=ok · B=ok · não prova (passa na base)`; `contagem: não prova (passa na base)=453; prova (asserção)=1`.
- Mutantes (um por linha de guarda mudada: 2319, 2320, 2321; conferido contra o diff):
  - `bin/forge-mutante tests/mutantes/v048-o1-espera-pendente.json`: `O1-M1 · morreu · tests/catraca.py:2320`, `O1-M2 · morreu · tests/catraca.py:2319`, `O1-M3 · morreu · tests/catraca.py:2321`, rc=0.
  - `bin/forge-mutante tests/mutantes/v0481-espera-amarela.json`: M1 a M8 `morreu`, rc=0 (M2 e M3 realinhados ao novo trecho).
