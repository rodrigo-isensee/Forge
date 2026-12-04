---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-espera-amarela
commit: 7feffe0342e21a1fe5ad264102264bc8a7fd9a2a
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049-espera-amarela (PR 1166, E1.92)

Revisão de código do cartão ESPERA-AMARELA (entrega E1.83, volta E1.88) no head 7feffe03, base 8c39a5ea. Instância diferente da autora.

- ci: 7feffe0342e21a1fe5ad264102264bc8a7fd9a2a verde (`gh pr checks 1166` rc=0: as 10 partes da suíte, passos, verificações longas, pareceres, teto de pulados, instalação 3.14 e os agregadores em espera, todos `pass`)
- mutantes: `bin/forge-mutante tests/mutantes/v049-espera-amarela.json` no 7feffe03: os 7 mutantes morreram
- testes do diff: `python3 -m unittest tests.test_ci_workflow.EsperaAmarelaSemNomeIgual tests.test_vigiar_ci`, 28 testes OK

## Achados
- A1 (bloqueante) bin/forge-vigiar-ci:92 · o vigia só reconhece a espera pelo nome antigo do job; com o agregador renomeado, o rollup real (job novo verde, sem o status até a release) nunca dá fim=verde (S1), e antes dava (S3); o teste trocou a fonte do nome para o status do espera.yml e simula um check run que não existe mais
- A2 (recomendado) bin/forge-vigiar-ci:95 · o status pendente bateria (espera parecer) gravado pelo espera.yml segura o vigia mesmo com a espera reconhecida (S2 e S4, anterior a este diff); vira cartão: ignorar o pendente dos nomes de espera

## Sondas
- S1 · veredito() do bin/forge-vigiar-ci do head, rollup com bateria (passos), bateria (pareceres), catraca (conferência), catraca e bateria (suíte verde, falta parecer) em SUCCESS · espera: ('fim=verde', 0) · obtido: None (segue esperando)
- S2 · o rollup do S1 mais o status bateria (espera parecer) em PENDING · espera: ('fim=verde', 0) · obtido: None
- S3 · o rollup do S1 com o job de nome antigo bateria (espera parecer) em SUCCESS, sem status (o caso antes do diff) · espera: ('fim=verde', 0) · obtido: ('fim=verde', 0)
- S4 · o rollup do S3 mais o status bateria (espera parecer) em PENDING · espera: ('fim=verde', 0) · obtido: None

## Parecer
Reprovado por A1. O diff nos workflows está correto e pequeno: o agregador em espera ganha nome próprio, o gatilho do pending no espera.yml segue o nome do job, os exigidos `bateria`, `bateria (python 3.14)` e `catraca` não mudam, e os testes novos de `tests/test_ci_workflow.py` prendem as três coisas (os 7 mutantes de tests/mutantes/v049-espera-amarela.json mortos). A documentação (`docs/protecao-de-branch.md`, fragmento do changelog) registra a janela de transição.

O defeito está no consumidor dos nomes: `bin/forge-vigiar-ci` (`ESPERA`, linha 29) casa a espera pelo nome `bateria (espera parecer)`, que era o do job agregador verde. Depois deste diff esse nome só existe como status pendente, e só depois da release. Na janela de transição, que já vale para o próprio PR 1166 (os checks dele trazem `bateria (suíte verde, falta parecer)` e nenhum `bateria`), o vigia do autor fica esperando até chegar o parecer (S1 contra S3). O `tests/test_vigiar_ci.py:47` passou a ler o nome do `espera.yml`, e o fixture `rollup_real_em_espera` monta esse nome como check run verde, coisa que o CI não produz mais: por isso o teste fica verde com o defeito presente (item 12 do checklist, falso mais frouxo que o real).

Sugestão ao autor: o vigia reconhece a espera pelo sufixo do job agregador (o `espera=` do ci.yml e do catraca.yml, como o teste lia antes), e o teste volta a ler essa fonte, com um caso do rollup real do S1. O pendente do status (A2) é anterior ao diff e fica para cartão.
