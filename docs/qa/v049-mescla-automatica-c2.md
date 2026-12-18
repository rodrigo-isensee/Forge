---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mescla-automatica-c2
commit: 86b48aa2513a66e6c51e2eeef358939cccfa462f
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-18
---
# QA: v049-mescla-automatica-c2 (E1.2729, PR 1585, revalidação do fragmento do changelog, só o delta)

afrouxamento real: não (o delta é só texto do fragmento `changelog.d/v049-mescla-automatica-c2.md`; nenhuma guarda, teste nem código muda).

Aprovado. O delta desde o parecer anterior (`forge-check parecer delta`, intervalo 58322a9a..86b48aa2) é um arquivo: o fragmento do changelog, reescrito para o comportamento atual (A1 recomendado do review). Conferi a frase contra `reler_no_merge` em `bin/forge-fechar` (linhas 2615 a 2631) e ela bate: rodada do head em status diferente de completed, volta a rascunho (sem pôr em pronto), título, rótulo ou item marcado do corpo com afrouxa-regra, status de parecer-* mudado desde o 3c, leitura que falha (falha fechada), e sem a opção nada muda.

- ci: 86b48aa2513a66e6c51e2eeef358939cccfa462f verde

## Critério → teste → resultado (só o delta)
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Fragmento descreve o comportamento atual do `--disparo` (A1 do review) | leitura do diff contra `reler_no_merge` | n/a (texto, sem lógica) | confere |

## Cenários e resultado real
- `gh pr checks 1585` no head 86b48aa2: todos os jobs concluídos e verdes (suíte 1/10 a 10/10, instalação, mutação das specs do diff, teto de pulados, catraca e conferência); só `bateria (espera parecer)` pendente, que espera o parecer. Os jobs `skipping` são de push na develop.
- Sem mudança de código no delta: vermelho antes do verde e mutantes não se aplicam (os 19 mutantes do parecer anterior valem; `bin/forge-fechar` e os testes são idênticos).
- Sem tela, E2E nem rede real: acessibilidade não se aplica.
