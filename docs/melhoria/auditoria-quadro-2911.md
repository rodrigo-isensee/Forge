# Auditoria do quadro: Pronto para fazer × develop (29/11/2026)

Medido (`R-DECISAO`): 92 cartões da seção Pronto para fazer de `~/.forge-contrib/KANBAN.md` (quadro de 28/11 07:5x, arquivo de 29/11 02:40), conferidos na `origin/develop` 62d6f42f (`git fetch` no clone do agente; HEAD de 29/11 05:40) por `git log origin/develop --grep <ID>`, `gh pr list --state merged --limit 120`, `git ls-remote` das branches `melhoria/v048-*` e leitura do código citado. Prova de entrega = PR e sha de merge; sem PR, o código na develop (arquivo:linha). Limite: a leitura é estática, nenhuma sonda de runtime foi rodada. Total: entregue 30, parcial 10, do dono 9, acompanhamento 1, pendente 42.

## Entregue (30): o Jarvis move para Pronto
| Cartão | Prova |
|---|---|
| O1-ESPERA-PENDENTE | #990 a25d07ab (com #948 e #971) |
| BATERIA-PARECERES-ESPERA-AMARELA | #971 1cd1f2c4 |
| CONTADOR-DEVELOP-DESATUALIZADA | #973 adc1d8b0 |
| JARVIS-DESCRICAO-E-ROTULO, JARVIS-CONFERE-CHECKS-15MIN | #972 03eeb589 (agents/jarvis.md:31) |
| AGENTE-PRESO-SEM-BAIXA | #963 a1971853 (aviso "waiting on shell" não achado no código; conferir ao fechar) |
| HOOK-PARADA-CONTA-REDIRECAO | #962 6aa7f201 |
| HOOK-DISABLE-AUTO | #969 390cb3f1 (AUTO-MERGE-SEM-AVISO, juntado, não verificado) |
| HOOK-NAO-PROTEGE-RAIZ-DO-FORGE | hooks/conformidade.py:4370 EM_VIGOR_NA_RAIZ com .devcontainer/ e .githooks/ (#930 cdf7ca7b, #936 50e5b609, #940 21aada57); falta só refazer as sondas s0 e s2 que o cartão manda; branch `melhoria/v0481-hook-raiz-forge` sobrou |
| DEVCONTAINER-CLAUDE-NO-PATH | #965 bfdc8fbf |
| F6-TESTE-UMA-VEZ | #929 2bdf1a2e, #932 6716f239, #959 9479650b |
| F3-DEVELOP-SO-NO-FIM | #924 8ca922ac |
| QA-TESTING-SOB-DEMANDA | #958 ae194fa9 (forge-check:10219 já roda test_orcamento_instrucao) |
| CHANGELOG-DATA-ASCII | #986 4d17a687 (branch `v048-changelog-data-ascii` sobrou) |
| CHANGELOG-RELEASE-VERSAO-VALIDA | #975 1f07a639 |
| MUTANTE-CONFERIR-SPEC-DE-TESTE | #985 a3b2ae05 (branch `v048-mutante-conferir-spec-de-teste` sobrou) |
| MUTANTE-SPEC-DIVIDIDA-PEDIDO | #981 bf7ffe44 |
| FECHAR-USA-FORGE-CHECK-DA-ARVORE | #983 9aace7c8 |
| FORGE-CHECK-PARECER-POR-BRANCH | #978 0c34ead1 |
| BRANCH-VALIDA-HEAD | bin/forge-check:1759 recusa `HEAD` (#978); branch `v048-branch-valida-head` sobrou |
| FORGE-COPIA-ORIGEM-REMOTA | #956 ed6e6dbf |
| DONO-DA-GERACAO-DOS-TEMPOS | #959 9479650b |
| CONFERENTE-GIT-A-E-ATUAL | #984 c6edfe25 |
| REGEX-LOCALE-ANCORA | #980 6369a0d9 |
| GERADOR-DIAGNOSTICO-EXCECAO | #979 0885e4f8 |
| C2A-RECOMENDADOS | #982 23fd6311 (A2, `str(int(pr))`, não verificado) |
| CATRACA-AGREGADOR-PERMISSOES | #977 ca8f49af |
| ARQUIVO-TRAVADO-APROVA-COM-COMANDO | #974 c75017bd |
| AVISO-ANTES-DO-LIMITE-DE-ETAPAS | #874 7e38f842 (avisa acima de 50 etapas e arquiva) |
| LIMPEZA-QUADRO | feita pelo E1.1 do v048 em 27/11 (docs/anexos/limpeza-quadro-2711.md); o cartão ficou aberto |

## Parcial (10)
| Cartão | Entregue | Falta |
|---|---|---|
| SEG-GIT-FORA-DO-SANDBOX | #957 c11e3809 (ponto único do git) | conserto G1 na branch `v048-git-neutro` e6aade17 (sem PR); chamadas do jarvis-forge e dos hooks |
| O2-ABRIR-PR-UNICO | PR1 #987 5e366f60 | PR2 e PR3 nas branches `v048-abrir-pr-arquivos` 4bd4f749 e `v048-abrir-pr-modelo` f385a2ab; PR4 e PR5 |
| O6-VIGIA-CI-POR-PR | PR-2 #991 62d6f42f | PR-1 #988 aberto (`v048-reinicio-sem-envio`); PR-3 depois do dono (ADR 0003) |
| O7-SEMAFORO-PESADO | PR1 #993 15f48d85 | PR2 e PR3 em `v048-semaforo-carga` 07bb890b e `v048-semaforo-teto` f4a9ef4b; PR4 toca .githooks/pre-push (dono) |
| VALIDAR-YAML-DO-WORKFLOW | #967 8c29c299 (scripts/validar-yaml-workflow.py) | "verde só com os checks obrigatórios presentes no head" (run de 0 jobs): não achado |
| F5-TAMANHO-PELA-FERRAMENTA | #933 996a4812 e recusa na abertura (bin/forge-check:1544, bin/forge_tamanho.py:98) | teto medido a cada volta do brief; branches `v0481-f5-tamanho-2` e `-3` sem PR |
| AFETADOS-LOCAIS | #960 9e1df7c5, #881 (forge-check pronto) | lista jarvis-scripts/testes_rapidos.txt não existe; aviso de 10 min |
| LIMPEZA-MP6-NAO-DEU-CONTA | #890 ca558906, #963 (--limpar) | pastas soltas em wt/ (WT-PASTAS-SOLTAS), clones de itens fechados sem PR |
| GERADOR-UNICO-JUNTAR-REGERAR | #946 05441491 (gerador único) | `forge-check pronto` chamar o script e o `--regerar` sair (nada em bin/forge-testes) |
| BRIEF-BASE-ATUAL-CONFERIDO | forge-check:10079 recusa Base-sha fora da branch | conferir Base-sha atual contra a develop no brief com `Branch:` (o cartão diz que a falha voltou) |

## Do dono (9): arquivo travado, afrouxa regra, ou ato dele
O5-SESSAO-COPIA-DEVELOP (ele troca o comando), ROTULO-PELO-TIME-BARRADO (comando de configuração), CATRACA-ROTULO-SO-AFROUXA (trava, decide depois da recomendação), REMOVER-TRAVA-PESADO (afrouxa; vai com o O7 PR4), ENVIOS-PESADOS-LIMITE-SIMULTANEO (conflito com o anterior), PREPUSH-MODELO-FALHA-ABERTA (templates/projeto/.githooks/pre-push:274 ainda com `$(dirname "$0")`, travado), RULESET-DEVELOP-APAGAR-REESCREVER (ruleset 26701749), CLAUDE-MD-VERSAO-ATE-9 (.claude/CLAUDE.md:17 ainda diz correção → patch), VERSAO-E-CHANGELOG-SEM-REVIEW (afrouxa R-REVIEW).

Acompanhamento do agile-coach, fora da contagem: MEDIDA-TETOS-RETRO.

## Fila dos pendentes reais (42): defeitos e Métricas primeiro
Arquivos prováveis lidos nos cartões e no código; o tech-lead confirma ao quebrar o brief.

Defeitos
1. BRIEF-SONDA-ESCRITA-FALSA (destrava o #988): bin/forge-check (checagem de escrita do brief selar).
2. O7-VIGIA-PRAZO: hooks/pesado.py:481.
3. M2-PAPEL-APOS-REINICIO (reproduzir antes): hooks/, bin/forge-check.
4. ENTREGA-ISENTA-CATRACA-CONFERENCIA (alta): bin/forge-check (G3-ENTREGA-PELO-CI).
5. MERGE-SEM-ENTREGA-CONFERIDA: bin/forge-fechar, bin/forge-check.
6. C1B2-PROTOCOLO-VAZIO: hooks/conformidade.py:312, docs/hooks.md:77, tests/mutantes/v0481-f1p2-c1b2-4.json.
7. PR-DESCRICAO-PELO-MODELO: branch pronta `v048-abrir-pr-modelo` (bin/forge-abrir-pr).
8. FECHAR-LINKS-DOS-AUXILIARES: bin/forge-fechar:366, 368, 957.
9. ENTREGA-RECONHECE-PARECER-DE-RELEASE: sem PR com o ID; 0.48.0 e 0.48.1 já fecharam; pedir ao Jarvis a prova antes de abrir brief (bin/forge-check, bin/forge-fechar).
10. HOOK-LEITURA-COM-VARIAVEL: hooks/conformidade.py.
11. FECHAR-RELE-PR-NO-ERRO: bin/forge-fechar passo 6.
12. VOLTAS-REVISOR-WT-RUIDO: bin/forge-check, bin/forge-copia.
13. FORGE-CHECK-TMP-FORA-DO-CLONE: bin/forge-check (a criação das pastas -proc e -casa não foi achada por grep; localizar antes).
14. MOVIMENTO-ID-REPETIDO: bin/forge-check:5710 (cmd_movimento).
15. HOOKSPATH-SO-LEITURA: hooks/conformidade.py (só leitura de core.hooksPath).
16. VERMELHO-POR-CLASSE (junta VERMELHO-ERRO-NA-BASE): bin/forge-testes:1276.
17. PREVIO-ACEITA-CI-DO-REVISADO: bin/forge-check:2338.
18. ESPERA-AMARELA-RECOMENDADOS e CATRACA-PROMOCAO-API-FALHA-ESPERA: .github/workflows/ci.yml:466, tests/catraca.py:1836, docs/protecao-de-branch.md:29.
19. SEGURANCA-RECOMENDADO-NAO-EXPLORAVEL: skills/briefs-e-conferencia/autor-ate-o-merge.md, agents/jarvis.md:31.
20. BRIEF-PEDIDO-UMA-FONTE, BRIEF-D2-CORPO-E-CAMINHO-LITERAL, BRIEF-SEM-PR-PROVA-PENDENTE: gerador do brief em bin/forge-check.
21. C5A-PENDENCIAS-DO-STATUS: bin/forge_pareceres.py, hooks/parecer.py, tests/catraca.py.

Métricas (ordem do dono 28/11 21:44, "depois dos 7")
22. M2-REGISTRO-RITMO-DIA (agile-coach): docs/kanban/, bin/forge-ritmo.
23. M2-MOVER-VARIOS: bin/forge-check (cmd_movimento).
24. M2-REFILA-POR-TEMPO e M2-CAIXA-DECISOES: bin/forge-check, bin/forge_dono.py.

Na frente e demais
25. O3-CORTE-300-NO-BRIEF e O4-PROXIMO-SO-DO-DONO: bin/forge-check, bin/forge_tamanho.py.
26. GERADOR-BRIEF-SOBRE-BRANCH, FORGE-CHECK-GIT-EM-LOTE, FORGE-TESTES-MAPA-WORKFLOWS, PR-MAIN-CITA-ROTULOS (bin/forge-fechar:1626), RASCUNHO-POR-AGENTE, CUSTO-HOOK-REDUZIR, PR-DE-REGRA-NA-HORA-DA-DECISAO.
27. BP10-HIGIENE-SEGREDO (hooks/aviso_segredo.py, hooks.json, docs/indice-forge.md), BP9-IDENTIDADE-AGENTES, BP12-DADO-REAL-CEDO, BP15-ENTREGA-DE-PRODUTO (os três últimos com proposta de FECHAR no quadro, aguardando o dono).

Limpeza de branches sobradas, sem trabalho: `v048-changelog-data-ascii`, `v048-mutante-conferir-spec-de-teste`, `v048-branch-valida-head`, `v0481-hook-raiz-forge`.
