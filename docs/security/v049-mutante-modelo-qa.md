---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-modelo-qa
commit: dff470f9f977d248858acd81d6e56e0647d72091
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (E1.2095, PR 1472, mutante da linha do CI do modelo de parecer de QA, head dff470f9)

Gatilhos: controle do Forge (spec de mutante que cobra uma guarda de teste), sem regra de `docs/regras/`, hook, workflow nem item de `tests/config.json` tocado.

## Resumo
1.ª rodada, intervalo `ae04ec12...dff470f9` (1 commit de código, 2 arquivos, 12 linhas acrescentadas). Depois dele só entram os pareceres de review e QA (a6eaf271, 9f796ffe), fora de `tests/`, `templates/` e `bin/`.

- ci: dff470f9f977d248858acd81d6e56e0647d72091 verde

**Spec nova (`tests/mutantes/v049-modelo-parecer-linha-ci.json:15-24`).** Declara o mutante que apaga a linha de prova do CI do modelo de QA (`templates/projeto/docs/qa/_modelo.md:29`), espelho do mutante já existente do modelo de review (`:5-14`). É dado de teste: o executor só lê a spec, aplica a troca numa cópia temporária e roda os testes nomeados, sem shell e sem escrever na árvore de trabalho; o `arquivo` é caminho relativo do repositório, como o do mutante vizinho. Nenhum controle afrouxa: a spec só soma cobrança ao `forge-mutante --conferir`. O `de` aparece uma vez no arquivo alvo (`forge-mutante --conferir --base ae04ec12 --rev dff470f9`: "o trecho de cada spec do diff está no lugar").

**Mutante à mão.** No commit revisado extraído para o scratchpad, `ModelosLinhaDoCI.test_linha_do_ci_sozinha_e_comentario_na_linha_de_baixo` passa intacto (OK) e, com a linha da prova do CI apagada do modelo de QA, falha (FAILED, failures=1). O `forge-mutante` não rodou aqui: a máquina estava acima do teto de carga (saída 3, nada executado).

**Fragmento do changelog (`changelog.d/v049-mutante-modelo-qa.md:1-2`).** Texto descritivo, sem caminho sensível nem forma de segredo.

**Neutralidade (R-NEUTRO).** O diff cita só caminhos genéricos do próprio Forge.

## Riscos aceitos e ferramentas
Nenhum risco aceito.

Ferramentas: leitura estática do diff; `forge-mutante --conferir` e o teste guardião (intacto e mutado à mão) rodados aqui; CI pelo run do head dff470f9 (CI, Catraca e Obsoletas em `success`).

Lacuna: gitleaks fora do PATH, não instalado (R-CUSTO). O diff é dado de teste e fragmento de changelog, sem forma de segredo.
