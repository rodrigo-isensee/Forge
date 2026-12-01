---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-entrega-pareceres-certos
commit: c1aa1f0b52a1dd1a51951c7e073f41c23fd7fa9b
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (PR 1099, E14.1054)

Diff lido: `e71f97ba..c1aa1f0b`, `bin/forge-check` (`pedidos_que_se_reconhecem`, `parecer_ancorado`, `parecer_sem_peso` e o laço do `linhas_de_entrega`), os mutantes e `tests/test_conferencia_dois_pedidos.py`.

- ci: c1aa1f0b52a1dd1a51951c7e073f41c23fd7fa9b verde

(`gh pr checks 1099`: a suíte nas 10 partes, a bateria, a instalação e o teto de pulados passam. A `catraca` falha só pelo rótulo `afrouxa-regra` do dono, porque o `bin/forge-check` é um controle: docs/regras/R-CONFORMIDADE.md e docs/adr/0008-governanca-de-contribuicoes.md.)

Gatilhos: controle da fábrica (bin/forge-check, conferência de entrega), docs/regras/R-SEGURANCA.md

## Achados
- A1 (bloqueante) bin/forge-check:3474 · parecer_sem_peso não ancora o commit: nem no Revisar-sha nem no veredito_trocado. O autor troca o reprovado do revisor de um portão não exigido por aprovado (mesmo commit ou outro) e a entrega dá escopo ok (S1, S2, S4). O pr só lê o último (2461) e o reprovado some (P5).
- A2 (bloqueante) bin/forge-check:3768 · O ancorado tira o parecer do M2 na volta só pelo frontmatter, que é texto do autor. O autor regrava o reprovado do tech-lead como aprovado, com o Revisar-sha do brief novo selado, antes do revisor, e a entrega dá ok. Na develop, o M2 o recusa (S3).

## Sondas
- S1 · parecer de devops (portão chamado, não exigido) reprovado no Revisar-sha; o autor commita o mesmo arquivo com parecer: aprovado e o mesmo commit; entrega --etapa codigo · espera: escopo fora, rc 1 (como na develop) · obtido: escopo ok (parecer de devops que a classe não exige), rc 0
- S2 · o mesmo que S1, com o aprovado do autor citando commit eeee...e (sha fora de qualquer brief) · espera: escopo fora, rc 1 · obtido: escopo ok (parecer de devops que a classe não exige), rc 0
- S3 · review reprovado ancorado e parecer conferido no Histórico (M2 ligado); brief novo do tech-lead selado com Revisar-sha no head; o autor grava aprovado com esse commit · espera: fora (não conferido ou superado), rc 1 · obtido: ok (anexo do portão), rc 0
- S4 · parecer de devops da própria branch sem âncora (commit eeee...e), trazido por merge de um ramo lateral · espera: escopo fora, rc 1 (como na develop) · obtido: escopo ok (parecer de devops que a classe não exige), rc 0

## Detalhe dos achados
**A1 (alta).** Evidência: o `parecer_sem_peso` (bin/forge-check:3464-3474) confere o tipo, a branch, o veredito, o pedido e a existência de algum brief selado do portão, mas não o `commit:` do parecer nem o histórico do arquivo. No `cmd_pr`, o `nao_exigidos_que_nao_aprovam` (bin/forge-check:2461) lê só a versão do head, sem autoria nem histórico. Caminho de ataque: o agente autor, numa branch de trabalho, reescreve o parecer reprovado do devops (ou da segurança, quando a classe não a exige) e a conferência da entrega deixa de apontar o arquivo como fora do escopo dele. Antes, o arquivo saía `fora do declarado no brief`: as mesmas sondas, na develop, dão rc 1. O ganho: um portão chamado e reprovado é ignorado. Correção mínima: o `sem_peso` passa a exigir as mesmas duas âncoras do `parecer_de_portao_da_branch`, ou seja, o `commit:` em `revisados_selados` e `not veredito_trocado(...)` desde o Base-sha; e, como o reprovado tirado por outro commit escapa do `veredito_trocado`, nenhuma versão do mesmo arquivo em `Base-sha..head` pode ter `parecer: reprovado` com o head aprovado. Esforço P. Dono: o autor do PR (dono do `bin/forge-check`).

**A2 (alta).** Evidência: bin/forge-check:3766-3768. O `ancorado` vale pelo `commit:` e pelo `pedido:` do frontmatter, que o autor escreve. O selo prova o sha revisado, não quem gravou o arquivo. O M2 era o que segurava, na volta, a troca do parecer já conferido. Caminho de ataque: o Jarvis sela o brief da 2ª rodada do portão com o Revisar-sha no head da volta; o autor, que lê o brief, commita o parecer aprovado com esse sha antes do revisor. O `veredito_trocado` só compara versões com o mesmo `commit:` e não vê a troca. O `pr` ainda pega o blob diferente do último `parecer conferido` (bin/forge-check:2228-2232), mas só enquanto o Jarvis não registra a conferência nova, e essa conferência é justamente esta. Correção mínima: a isenção do M2 vale só com o registro de autoria do papel (`autoria_do_parecer`, como o `pr`), ou quando nenhuma versão do arquivo desde o último `parecer conferido` foi commitada fora de um commit só de parecer do papel. Sem isso, o ancorado segue no M2. Esforço P a M. Dono: o autor do PR.

Pontos pedidos, com o resultado:
- Parecer de outra branch (`branch: melhoria/y`, no portão não exigido e no ancorado): fica fora. Teste do PR e sonda própria.
- Parecer de outra branch trazido por merge: fica fora. Da própria branch sem âncora, trazido por merge, passa (S4, A1).
- Portão exigido tratado como sem peso: o review exigido sem âncora fica fora. O `exigidos` é o mesmo `exigidos_do_pr` do `pr`, e a classe que falha vale C (bin/forge-check:1191-1194). Sem achado próprio.
- Terceiro pedido: na entrega do pedido do código, o parecer de outro pedido de código com portão selado na branch fica fora. Na entrega do `release-<versão>`, todos os pedidos com brief de código na branch se reconhecem (docstring do `pedidos_que_se_reconhecem`). O brief que só escolhe o pedido não precisa de selo, mas a âncora ainda exige selo no Histórico do pedido. Sem achado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática; as sondas rodaram como teste local no harness `PareceresDaBranch`, no head e na develop (e71f97ba), e o arquivo da sonda foi apagado. Nenhuma varredura de terceiros se aplica a este diff.
