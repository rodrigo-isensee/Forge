---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-auditoria-testes-doc
commit: a5e46a5cdf7ab4070fcb556e7622253474c6db49
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-12
---
# Review de segurança: v049-auditoria-testes-doc (PR 1415, E1.1620)

- ci: a5e46a5cdf7ab4070fcb556e7622253474c6db49 verde

Escopo: diff `develop` (711643cd) até a5e46a5c, dois arquivos novos: `docs/qa/auditoria-testes-2611.md` (123 linhas) e `changelog.d/v049-auditoria-testes-doc.md`. Os commits depois de a5e46a5c (37353ea7, d18a7598) só trazem os pareceres de QA e de review.

## Gatilhos
Gatilhos: nenhum no diff (só documento); o conteúdo propõe mexer em teste de controle de segurança dos hooks (T-9), avaliado abaixo.

## Achados
- A1 (recomendado) docs/qa/auditoria-testes-2611.md:83 · T-9 diz "nenhum" defeito perdido no CI, mas os 3 módulos guardam pisos por família (`minimo`) das fixtures de controle dos hooks `conformidade` e `parecer`; o piso geral de test_hooks (460 de 3.752) não pega o sumiço delas. Corrigir a célula e marcar T-9 como controle de segurança.

## Sondas

## Detalhe dos achados
Ataques do brief:
1. Segredo, token, caminho de home, host interno ou dado de projeto no relatório ou no fragmento: não explorável. Busca por padrões (caminhos de home e de área de trabalho, prefixos de token, chave privada, URL, IP, e-mail, `localhost`) nos dois arquivos em a5e46a5c: só a palavra "segredo" como nome de job (`auditoria-testes-2611.md:20`). O repositório citado em `:120` é o da própria fábrica, já presente na `develop` (ADR 0013). Neutralidade verde no CI do head.
2. Remoção de teste de controle de segurança ou de regra protegida: nada é tirado neste PR (diff só com os dois documentos) e cada remoção da seção 4 vai ao dono pelo `R-DECISAO`. T-5 e T-6: os trechos seguem em `invariantes` de `tests/config.json` (conferido), então a regra continua protegida. T-9 é o único que toca controle de segurança: `tests/test_hook_destino_opaco.py:25-43` exige ao menos 60, 15, 11 e 193 fixtures `opaco-*` de `conformidade`, e `tests/test_hooks_parecer_pasta.py:26-65` e `test_hooks_parecer_repo.py:33` fazem o mesmo para `parecer`; `tests/test_hooks.py:755` só exige 460 do total de 3.752, e as 310 `opaco-*` e as 296 `pasta/texto/heredoc-*` podem sumir sem ele falhar. Caminho: o dono aprova T-9 pela célula "nenhum", e depois um PR que apaga ou renomeia fixtures de desvio já corrigido passa verde no CI. Não explorável neste PR (nada aplicado); severidade baixa, esforço P, dono `qa-engineer`: a célula cita a perda dos pisos por família, ou T-9 propõe levar os pisos para `test_hooks` antes de tirar os módulos do CI; quando aplicado, T-9 pede parecer de segurança (`R-SEGURANCA`).
3. Arquivo fora dos dois do diff (hook, workflow, script): não explorável; `git diff --name-status 711643cd a5e46a5c` lista só os dois arquivos novos.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: busca por padrões e leitura; o detector de segredos e o SAST não estão no PATH (lacuna do ambiente, mitigada pelo tamanho do diff: dois arquivos de texto lidos inteiros).
