---
id: R-REVIEW
titulo: Code review em toda entrega, numa passada
verificada_por: `forge-check classe`, `forge-check pr` e `forge-check parecer delta`; hook `parecer` (no PR e no merge)
---
# R-REVIEW: Code review em toda entrega, numa passada

Revisar em: 2027-01-07
Medida: 477 revalidações, 89% sem achado, parecer preso ao sha (estudo 0.43.1)

- **Code review** do `tech-lead` em toda entrega, em paralelo ao QA e à segurança, no mesmo head, com o checklist da skill `engineering-practices`. Rigor por classe (`forge-check classe`): `rigor-por-classe.md` dela. Gatilhos de segurança (`R-SEGURANCA`) e de devops valem em qualquer classe.
- **Uma passada:** os portões rodam uma vez, juntos, no fim; os bloqueantes e o `recomendado` de segurança voltam ao autor numa volta só (`R-QA`); aprovado segue sozinho para a junção.
- Outra instância revisa: a instância autora não revisa o próprio cartão.
- **O que bloqueia:** um parecer só reprova (`bloqueante`) por defeito de comportamento provado, requisito da especificação não atendido ou segurança com gatilho. Com evidência: repro, teste que falha ou `arquivo:linha`. Estilo, nome, estrutura e preferência são sugestão (`recomendado`); a de review e QA vira cartão depois do merge; a de segurança é corrigida antes. O cartão vai às ideias, fora do pedido do dono. Promover a bloqueante exige a marca `critério mudou:` com o motivo no achado.
- Negócio (`R-DECISAO`): pergunta ao dono `(negocio)` em `## Negócio`, sem cartão; já no diff sem decisão do dono, `bloqueante`.
- **Parecer preso ao domínio:** o parecer vale enquanto seu domínio não muda; commit fora do domínio não o invalida. A revalidação lê só `forge-check parecer delta <parecer>`. Bloqueante novo fora dele vira cartão. O `commit:` do parecer é o `Revisar-sha:` do brief, não o HEAD com pareceres (`forge-check parecer novo`).
