---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-status-sem-controle-bidi
commit: 3e9180cfe706874626be96b93be31d39cde74f58
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-20
---
# QA: v049 status sem controle bidi (PR 1627, E1.3140)

- ci: 3e9180cfe706874626be96b93be31d39cde74f58 verde
Os checks do head estão verdes: suíte 1 a 10 de 10, mutação das specs do diff (v0441-review-3), instalação, catraca (conferência), pareceres e passos. Pendente só `bateria (espera parecer)`, que espera este parecer.

Afrouxamento real: não. A guarda `sem_controle` só ganhou faixas (U+200B a U+200F, U+202A a U+202E, U+2066 a U+2069); nada foi removido ou relaxado. O mutante da guarda C1 (em tests/mutantes/v0441-review-3.json) foi reescrito para continuar mutando só a faixa C1.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| R1081-RTL-NO-STATUS: marcas bidirecionais e de largura zero saem como espaço no Histórico | `test_marca_bidirecional_vira_espaco` (todas as 5+5+4 marcas, 0 impressas) | primeira e última de cada faixa | passou |
| Regressão: C0, DEL e C1 continuam filtrados | `test_controle_c1_vira_espaco` e demais 11 do módulo | C1 (U+0080 a U+009F) | passou, 12/12 |

## Cenários e resultado real
- Vermelho antes do verde: `bin/forge-testes --vermelho 034ce1de4 --modulos tests.test_forge_status` saiu 0: `test_marca_bidirecional_vira_espaco · H=ok · B=falha · prova (asserção)`; `contagem: não prova (passa na base)=11; prova (asserção)=1`; `bin/forge-status` revertido à base.
- Mutação própria, nas 3 faixas novas (uma removida por vez, na cópia): `\u200b-\u200f`, `\u202a-\u202e` e `\u2066-\u2069` mataram todas o teste novo (FAILED failures=1). A árvore ficou limpa depois.
- Mutante da guarda C1 reescrito (`\x7f-\x9f\u200b` para `\x7f\u200b`): o CI rodou a spec `v0441-review-3.json` ("mutação (specs do diff)", verde). `bin/forge-mutante --cobertura --base 034ce1de4` não lista condição sem mutante ("spec editada · tests/mutantes/v0441-review-3.json"). Não rodei o `forge-mutante` à mão (carga alta); vale a mutação do CI.
- Módulo local: `python3 -m unittest tests.test_forge_status` com 12 testes, OK.
- Janela de carga (cgroup, `cpu.pressure` ausente; `cpu.stat`): no fim, nr_throttled 60904 de nr_periods 123156, throttled_usec 14586326203. A carga do nó é alta, mas o que roda é um módulo de 2 s e o CI do head fez o resto.
- Fora do escopo desta passada: acessibilidade e E2E (não há tela); contrato de API não mudou.
