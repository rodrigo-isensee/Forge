---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-g2-r1-adr-vigente
commit: 6e0a0f54edead3d1dc34e62e2050ba1b8d4fa995
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049, R1 do G2 (PR 1190, ADR 0019 e Emenda S1 passam a vigentes)

- ci: 6e0a0f54edead3d1dc34e62e2050ba1b8d4fa995 verde

## Critério → teste → resultado
Diff contra `cc4aec78`: 2 arquivos, só texto (`docs/adr/0019-parecer-como-status.md`, `changelog.d/v049-g2-r1-adr-vigente.md`). Sem código e sem spec de UX; a obrigação é a E1.254 (mudar o estado, sem adiantar nenhum ponto).

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.254: a ADR passa a vigente e a condição citada existe | CT-01: o parecer `docs/security/v049-g2-s1-adr.md` está em `7b94372d` (ancestral do head), `parecer: aprovado`, e a seção 9 do modelo de ameaças e a M20.2 existem | referência a commit e seção inexistentes | passou |
| E1.254: vigente não adianta ponto algum | CT-02: leitura do diff; as duas linhas de Estado dizem que cada ponto segue só a partir do PR do corte; nenhuma outra linha mudou | liberação indevida por texto | passou |
| R-FLUXO, nota de 29/11 intacta | CT-03: `tests.test_forge.NotaSquashNaDevelop` (a ADR 0019 é um dos 4 arquivos) | exatamente 1 nota datada por arquivo | passou (1 teste, OK) |
| Fragmento de changelog | CT-04: `changelog.d/v049-g2-r1-adr-vigente.md` com `### Alterado` e uma linha | n/a | passou (CI `bateria` verde) |

## Cenários e resultado real
- CI do head (`gh pr checks 1190`): todos verdes (suíte 1/10 a 10/10, pareceres, passos, verificações longas, instalação 3.14, catraca, teto de pulados, árvore já provada); só `bateria (espera parecer)` pendente, que espera este parecer.
- Vermelho antes do verde e mutação: não se aplicam, sem teste novo nem código alterado.
- Revalidação (E1.262, delta 89e0cdf9..6e0a0f54, volta da E1.258): 2 arquivos, só texto. `docs/adr/README.md` passa a "vigente desde 2026-12-04" e duas frases de Estado da ADR 0019 tratam a condição como cumprida. Nenhuma linha nova libera ponto. `python3 -m unittest tests.test_forge.NotaSquashNaDevelop`: Ran 1 test, OK. CI: o run 47380763231 é do sha 6e0a0f54, tudo verde (suíte 1/10 a 10/10, pareceres, passos, verificações longas, instalação 3.14, catraca, teto de pulados, árvore já provada); só `bateria (espera parecer)` pendente. Sem vermelho nem mutação (sem teste novo nem código).
- Observação sem bloqueio (tratada na E1.258): o texto de Estado manteve o trecho antigo ("passa a `vigente` só depois dele"), redundante com o novo; a emenda diz o mesmo.
