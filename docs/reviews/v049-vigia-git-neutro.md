---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-vigia-git-neutro
commit: d42c2379e7d42af8d83351b94f10926c7060836c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049-vigia-git-neutro (PR 1726, E1.3833)

afrouxamento real: sim. O `vigia` avisa menos dentro de repositório aninhado registrado no índice (`R-CONFORMIDADE`), como o dono autorizou em 24/12/2026. Nenhum bloqueio muda.

## Achados
- A1 (recomendado) changelog.d/v049-vigia-git-neutro.md:2 · a lista do que fica sem aviso não cita o commit novo num repositório aninhado dentro de outro, sem arquivo mudado; o corpo do PR já cita. Somar o caso ao fragmento.
- A2 (recomendado) docs/hooks.md:96 · o parágrafo "O que não detecta" do `vigia` não cita as perdas deste PR; o corpo do PR registra a pendência. Levar a mesma lista para lá.

## Sondas

## Parecer
Aprovado.

- **Escopo:** 13 linhas tocadas em `hooks/vigia.py`, um comportamento só. A opção nova do `git status` vale para a leitura do `vigia`; `arquivos_em_vigor` e `hashes` passam a contar o link pelo destino.
- **Só o aviso muda:** as três funções alimentam apenas os achados `em-vigor` e `git` de `verificar`. O adiamento do `Stop` por time parado não as lê, e nenhum outro hook as usa.
- **A lista do corpo do PR é completa e verdadeira:** comparei o hook da base com o do head em 44 casos (26 com o aninhado dentro da pasta vigiada, 18 com a própria pasta vigiada como repositório aninhado). Só quatro mudanças deixaram de ser avisadas, nas duas montagens: permissão, índice do aninhado, pasta que o hook não percorre e arquivo acima de 2 MB. Todas estão declaradas. Os outros itens da lista (o que já estava solto na abertura, o limite de 3.000 arquivos e o commit em aninhado de segundo nível) conferi por leitura do código.
- **O que segue avisado no aninhado:** arquivo mudado, criado, apagado ou renomeado, commit novo, repositório apagado e link novo, quebrado, em laço ou de pasta.
- **Fora do aninhado nada se perde:** arquivo comum, grande, com permissão ou índice mudados e aninhado sem registro dão a mesma saída; o link quebrado sai como `em-vigor` em vez de `git`.
- **Testes:** os 9 novos rodam o hook como processo, com um controle que prova que a montagem funciona. As guardas mudadas têm mutante declarado em `tests/mutantes/v049-vigia-git-neutro.json`, e a mutação da spec está verde no CI.

Rodado aqui: `tests.test_vigia_git_neutro` (9, OK), `tests.test_hook_vigia` e `tests.test_vigia` (39, OK); `tests.test_ambiente_git.LeituraEstatica`, `tests.test_forge.SaidaSanitizada` e `tests.test_testes_tocados.MapaDoForgeCheck` (22, OK).

- ci: d42c2379e7d42af8d83351b94f10926c7060836c verde
