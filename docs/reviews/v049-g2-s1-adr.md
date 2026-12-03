---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-g2-s1-adr
commit: 563e1f47dc0c5b50da2f6257c36d0dadfb18b868
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-03
---
# Review: v049 (E1.16, PR 1159, emenda S1 da ADR 0019)

- ci: 563e1f47dc0c5b50da2f6257c36d0dadfb18b868 verde

## Escopo lido
Diff `88c4886e..563e1f47`, um commit (`docs(adr): emenda S1 da ADR 0019 (v049 E1.6)`): `docs/adr/0019-parecer-como-status.md` (+42/-1: uma frase na linha Estado e a seção nova "Emenda S1") e o fragmento `changelog.d/v049-g2-s1-adr.md`. Sem código, sem guarda: teto H1 e mutantes declarados não se aplicam. Corpo do PR lido, com as duas seções que o tech-lead acrescentou (Projeto de origem, Como medir). Revisor: instância diferente da autora do E1.11.

## Achados
- A1 (recomendado) docs/adr/0019-parecer-como-status.md:105 · "o G2 vai ao topo do para fazer" lê como erro de digitação; sugestão: "vai ao topo da coluna `para fazer`" (ou o nome da coluna entre crases).

## Parecer
Aprovado. A emenda faz o que o E1.6 pede (herança na leitura, M1.4 pela dona do `origin`, lista fechada M20.1, D-A a D-F, M9.3 na leitura com M9.2, a linha `- ci:` no status, o que sai na drenagem, numeração), fica `proposta` e só vai a `vigente` depois da segurança, como o pedido manda. Não libera nada por texto: cada ponto vale com o PR do corte que traz o código.

Conferi contra o código da base `88c4886e` cada nome que a emenda cita como existente: `vigentes` com a docstring "ADR 0019 emendada" (`bin/forge_pareceres.py:265`), `repositorio_do_remoto` e `lista_fechada` (`bin/forge_pareceres.py`), `.github/pareceres-lista-fechada.json` lido em `bin/forge_pareceres.py` e `bin/forge-fechar`, `publicado_no_pr` passando a `veredito_do_parecer` só `{"parecer", "commit"}` (`bin/forge-check:2340`, a lacuna que a emenda descreve), `CHECKS_FORA_DA_LINHA_DO_CI = ("bateria (pareceres)", "bateria", "catraca")` (`bin/forge-check:2409`), `PROVA_DO_CI_VIA`, `PAPEL_DO_BRIEF_DO_PARECER`, `conferir_criterio`, `fora_do_delta`, `dominio_mais`, `parecer_commitado`, `pareceres_conferidos`, `MEDIDA_DO_CORPUS` e a regra E50.6 (`bin/forge-check:3766`). Não há `parecer herdar` no código, o que confirma E1. O `test_c11_papel_autor_publica` (`tests/test_forge_pareceres.py:847`) cobre só `dev` contra `tech-lead`, como a seção "Por que o existente não basta" afirma.

R-DECISAO: traz critério de reversão próprio da emenda, "Por que o existente não basta" com evidência de execução (sonda S4 da segurança) e de leitura, a tabela de leituras com medida e meta, e as perguntas ao dono (D-1 a D-3, D-1b e a de C13) sem decidi-las. "Afrouxa?": concordo que não afrouxa; E12 só registra o que sairá, e cada corte que tira algo leva `afrouxa-regra`. A frase nova na linha Estado mantém intacta a nota datada de 29/11, que o `NotaSquashNaDevelop` conta (uma só). Corpo do PR: "Projeto de origem" e "Como medir" batem com a ADR (mesma ordem do dono, mesmas quatro medidas da tabela). "Sem teste novo" tem justificativa aceitável: texto de ADR em `proposta` não ganha teste de estrutura que envelhece (AR-9).

Verificação: `gh pr checks 1159` no head `563e1f47` (runs 47204005446 e 47204005323, `headSha` conferido) com todos os checks concluídos verdes, as 10 partes da suíte, `bateria (python 3.14)`, `catraca (conferência)` e a instalação inclusas; só `bateria (espera parecer)` fica pendente, esperando os pareceres. O PR segue em rascunho com `mergeStateStatus` BLOCKED, que espera os três pareceres: não chamo o PR de verde, só o CI do sha revisado. Trabalho leve: a carga da máquina ficou acima de 8 nas leituras (21,7 no início, 27,3 depois de 150 s), então **não rodei** os testes afetados (`NotaSquashNaDevelop`, `test_changelog`); vale o CI do head. Sem mutante, porque o diff não tem guarda.

Checklist: faz o pedido, nem mais nem menos (1); segue ADR 0004, 0008 e R-DECISAO (2); texto legível, com um tropeço (A1) (3); sem superfície de código (4 a 6); justificativa de sem teste (7); commit único em Conventional Commits em português (9); critério de reversão e evidência presentes (10).
