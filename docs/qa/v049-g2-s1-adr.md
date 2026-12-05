---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-g2-s1-adr
commit: 563e1f47dc0c5b50da2f6257c36d0dadfb18b868
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-03
---
# QA: v049 (E1.17, PR 1159, emenda S1 da ADR 0019)

- ci: 563e1f47dc0c5b50da2f6257c36d0dadfb18b868 verde

## Achados
- A1 (recomendado) docs/adr/0019-parecer-como-status.md:135 · O critério de reversão da emenda manda a lista fechada sair da `develop`, mas depois da drenagem (E12) o caminho de arquivo já não existe no código e "volta a valer" não tem como ser cumprido; diga o que reverte depois do P9 e P10.

## Escopo e método
Diff `88c4886e..563e1f47`: só `docs/adr/0019-parecer-como-status.md` (+42/-1) e `changelog.d/v049-g2-s1-adr.md`. Texto de ADR em `proposta`, sem código nem guarda: sem teste novo a escrever, sem vermelho antes do verde e sem mutante (nenhum controle mudou). Plano antecipado não se aplica a emenda de texto; a conferência foi do texto contra o plano `g2-status-plano-0312.md` e contra o código da base.

Máquina: carga 15,2 (acima de 8) na leitura, então não rodei teste local; vale o CI do head, como o brief manda. `forge-check docs --base develop`: `docs: ok`.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Critério de reversão presente e mensurável (R-DECISAO) | leitura da seção "Critério de reversão da emenda" e da tabela "Leituras (emenda S1)": 4 medidas com meta (0, 0, 0, 1) | status aceito que o arquivo reprovaria; autor aprovando a si mesmo; `autoria.jsonl` escrito fora do hook | passou, com A1 |
| Testes prometidos aos cortes seguintes existem no plano | cada ponto E1 a E13 conferido com a linha do corte no plano (C1 M9.2, C3 M9.3, C4 paridade `pendencias_do_texto`, C7, C8, C11, C12, C13, C14, C15; P8 a P12 na seção "depois da virada"): todos têm corte e teste nomeado | corte sem teste que falhe antes | passou |
| Paridade de texto entre arquivo e status (E4) | teste de paridade nomeado no C4 do plano e na tabela de leituras (meta 0) | mesmo texto, vereditos diferentes | passou |
| M9.3 e M9.2 reabertos (E10) | S4 da segurança (`docs/security/g2-mitigacoes-ataques-0312.md`) como evidência; `test_c11_papel_autor_publica` cobre só `dev` contra `tech-lead`, como o review conferiu | autor do código = revisor | passou |
| Emenda não libera nada por texto | frase "Até lá, nada se libera por este texto" + estado `proposta` | virada antes do corte de código | passou |
| Referências cruzadas (AR-15, C1 a C15, P8 a P12, D-1 a D-3) | grep no plano e em `achados-recorrentes.md` | referência pendurada | passou |

## Cenários e resultado real
- PQ-3: `gh pr checks 1159` no head atual `0cf9fa32` (só acrescenta `docs/reviews/v049-g2-s1-adr.md`): tudo `pass`, sem falha; `bateria` e `catraca` esperam os pareceres e o rótulo. `mergeStateStatus` BLOCKED, `isDraft` true: o PR não é verde, só o CI do sha revisado. No `563e1f47` (check-runs pela API): nenhum run fora de success ou skipped, as 10 partes da suíte, `bateria (python 3.14)`, `catraca (conferência)`, instalação e `teto de pulados` inclusos.
- Leitura crítica: a tabela de leituras repete o `AAAA-MM-DD`/`pendente` da tabela da ADR, o formato que o review já aceitou; o `Afrouxa?` confere (E12 só registra, cada corte que tira algo leva o rótulo).
- A1 não bloqueia: a reversão da emenda vale até a drenagem, e a drenagem já pede a D-3 do dono; vira cartão depois do merge.
