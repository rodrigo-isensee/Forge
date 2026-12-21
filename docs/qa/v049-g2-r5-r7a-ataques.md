---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-g2-r5-r7a-ataques
commit: 327f47cf08ac337a1df308bc9a1009ce95f7b3bb
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-21
---
# QA: v049 lista de ataques dos cortes R5, R6 e R7a do G2 (PR 1644, só documentos)

- ci: 327f47cf08ac337a1df308bc9a1009ce95f7b3bb verde
`gh pr checks 1644` no head 327f47cf: suíte 3.12 partes 1 a 10, mutação (lista e specs do diff), instalação 3.14, teto de pulados, catraca e conferência: pass; só `bateria (espera parecer)` pendente, que espera este parecer.

O diff é um modelo de ameaças (`docs/security/ameacas/v049-g2-r5-r7a.md`) e um fragmento de changelog; não há código nem teste a rodar, então não há vermelho antes do verde nem mutante a executar. A conferência foi do documento contra o critério do brief: cada ataque tem critério testável e fronteira clara.

## Critério → teste → resultado
Sem especificação de UX. A obrigação é a do brief: cada ataque com sonda, esperado, legítimo e corte que bloqueia.

| Obrigação | Verificação | Fronteira protegida | Resultado |
|---|---|---|---|
| R5.1 a R5.7 (7 ataques) têm sonda de entrada, esperado com rc e texto, e corte | leitura das 7 linhas | fork, outro repositório, dois PRs, `gh` ilegível, atrás, divergente, objeto ausente, variável de ambiente, `pr` sem `--previo` | passou: todas com esperado observável (rc, linha, arquivo gravado ou não) |
| R6.1 a R6.8 (8 ataques) | leitura das 8 linhas | `pending` com rc 3 exato, `failure` só com reprovado, precedência, erro antes da gravação, TOCTOU | passou; o R6.5 depende da decisão A1 |
| R7a.1 a R7a.9 (9 ataques) | leitura das 9 linhas | rc 3 mascarado, `exit 3`, teto de espera, rc 2/127/143, head trocado, rascunho | passou; R7a.7 a R7a.9 separam o bloqueante do recomendado |
| Mutantes mínimos por corte (6, 7 e 7) ligados a um ataque cada | leitura | uma guarda por mutante | passou, com as lacunas de A3 |
| Referências ao código de hoje (S1 a S4, linhas) | conferência no head | linha citada | passou no conteúdo; as linhas andaram (A4) |
| CA de aceite do pedido | CI do head | — | verde, e2e incluso |

## Achados
- A1 (recomendado) docs/security/ameacas/v049-g2-r5-r7a.md:75 · R6.5 diverge do desenho (rc 3 só para o `ausente`). O teste do R6 não pode ser escrito antes de o arquiteto decidir; registre a decisão (ou o ADR com as duas posições) antes do código do R6.
- A2 (recomendado) docs/security/ameacas/v049-g2-r5-r7a.md:31 · R5.7 e R6.2 citam `test_p2_*` e `test_p4_failure_rc1` como se existissem; só os `m13`, `c11` e `status_que_nao_vale` existem. Marque os `p2`/`p4` como "a criar" para o QA do corte não procurar um teste que não há.
- A3 (recomendado) docs/security/ameacas/v049-g2-r5-r7a.md:98 · Sem mutante para R5.5 (prefixo da linha de aviso), R6.6 (chamador do `agregar`), R6.7 (head velho) e R7a.8; sem "legítimo" em R5.6, R6.3, R6.4, R6.7, R7a.4 a R7a.6. Some um mutante ou um teste estrutural por ataque e um caso legítimo no corpus.
- A4 (recomendado) docs/security/ameacas/v049-g2-r5-r7a.md:23 · As linhas citadas (`:1867`, `:1718`, `:2225-2244`, `:5105-5121`, `:1776`, `:1859`) andaram no head (ex.: `previo_dos_checks` em `:1895`). Cite o símbolo junto da linha; o QA do corte confere pelo nome.
