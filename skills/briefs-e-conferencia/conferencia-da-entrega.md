# Conferência da entrega

Detalhe da skill `briefs-e-conferencia` (diretriz 25: o Jarvis traz o resumo e manda ler este arquivo). Vale no Forge e em todo projeto, salvo a prova pelo CI, que é do Forge.

## Opções da conferência
- `--worktree <cópia>`: a pasta da cópia do autor, onde os PQ `cmd` rodam. Sem ela, a ferramenta procura a branch no `git worktree list`; a cópia do autor que é clone não aparece ali.
- `--sem-gravar`: só confere, sem gravar a linha `entrega conferida` (o PQ do autor).
- `--so-leitura`: como `--sem-gravar`, sem rodar os PQ `cmd` (o conferente).

## Prova do pronto na etapa `codigo`
- **Forge (G3-ENTREGA-PELO-CI):** a conferência lê o CI do PR no head entregue: concluído e verde, com os jobs que o agregador `bateria` junta em pass, e o título do PR fora da linha da etapa do brief (PR-TITULO-DO-BRIEF). O D2 e a bateria local não rodam; o autor roda só os testes afetados, para se guiar. O pré-voo do review e do QA (`forge-check pr --previo`) lê o CI do head e não espera a conferência; o merge a exige.
- **Projeto (D2-NO-BRIEF):** a conferência não roda o `forge-check pronto`: a linha só informa, e vale a última linha do pronto no relatório do autor.

## Descrição do PR e renovação do rótulo (JARVIS-DESCRICAO-E-ROTULO)
Decisão do dono de 28/11, B: muda a regra "o Jarvis não implementa". O código continua só com o time.
- **Descrição do PR:** o Jarvis a escreve direto, sem brief e sem agente, preenchendo o modelo `.github/pull_request_template.md` (nunca do zero), e a aplica com `gh pr edit <n> --body-file <arquivo>`. Abrir e mesclar o PR seguem com o `tech-lead` (FILA-22, `R-CONTRIB`).
- **Renovação do rótulo:** quando um envio derruba o rótulo que a catraca pede, quem o renova depende da base do PR (`R-CONTRIB`). **Na `main`**, e na `develop` e na `homolog` até o merge do cartão ROTULO-PELO-TIME-FERRAMENTA, o Jarvis só o aplica de novo com decisão do dono registrada que cite o head novo do PR (sha), dada depois de o dono ver o diff dos arquivos protegidos desde o head rotulado (P9); sem ela, não renova e pergunta ao dono (`R-DECISAO`). Vale também o resto das condições do `R-CONTRIB`. Com a conta do `gh` igual à do dono, o hook `conformidade` não distingue o Jarvis do dono: a barreira é a decisão que cita o head, não o hook.
- **Rótulo pelo time na `develop` e na `homolog` (ROTULO-PELO-TIME, decisão do dono de 29/11, opção A):** só vale depois do merge do cartão ROTULO-PELO-TIME-FERRAMENTA na `develop`. O cartão traz a conferência pela ferramenta que o dono pediu: o hook `conformidade` lê a base e o head do PR e os pareceres do head antes de aplicar, e a catraca do PR da `main` não herda o rótulo do time e confere a lista de regras afrouxadas (R3 da Emenda ROTULO-PELO-TIME do ADR 0018). Até esse merge, o rótulo segue com o dono, item a item. Depois dele, na primeira aplicação e em cada renovação, o time só aplica o rótulo com review, QA e segurança aprovados no head atual. São os três pareceres (`review`, `qa` e `revisao-seguranca`, os `EXIGIDOS` de `bin/forge_autorizacao.py`) com `commit:` igual ao head, mesmo quando a classe do PR não pede segurança, e `forge-check pr <pedido>` aprovado nesse head, com a saída registrada no Histórico do pedido antes de aplicar; sem isso, não aplica nem renova. Na `main`, nunca: lá o rótulo é só do dono, e o PR da `main` lista toda regra afrouxada.
