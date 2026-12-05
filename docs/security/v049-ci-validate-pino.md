---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-ci-validate-pino
commit: c4dea821315589ce771a494c7338004d33c33e65
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049, CI-VALIDATE-PINO-ESCONDE-AVISO (E1.552, PR 1253)

- ci: run 47545259672 do head 4b9b7754 (código idêntico a c4dea821 em `.github/` e `tests/`; os commits seguintes só trazem pareceres): suíte 1-10/10, `bateria (passos)`, `bateria (verificações longas)` e `instalação` verdes; `bateria` vermelha só por `bateria (pareceres)` (os pareceres reprovados de review e QA). No log do passo: `2.1.337 (Claude Code)`, o aviso de bin/ impresso e a anotação `##[warning]aviso aceito`.

Gatilhos: CI/pipeline (`.github/workflows/ci.yml`), controle do Forge (validação do plugin), cadeia de suprimentos (pino do CLI).

## O que conferi
- Superfície: o passo (ci.yml:594-605) lê só `RUNNER_TEMP`, que o runner define e um PR não muda sem editar o workflow (o que a catraca já barra sem o rótulo do dono). Não há variável de ambiente que decida o resultado, nem arquivo de sistema lido (nada de cgroup); a anotação `::warning` (ci.yml:603) é texto fixo, sem dado do PR. A saída do validate já ia ao log antes da mudança; o `cat` (ci.yml:596) não abre exposição nova a comandos de workflow.
- Falha segura: sem `continue-on-error`; rc 0 sai 0; qualquer outra combinação sai com o rc original (ci.yml:605). Sob o `-e` do shell padrão do runner, nenhuma das guardas sai cedo por engano (substituição de comando em argumento e `[` em lista `&&`). Análise estática do `run:` extraído: limpa.
- Saída real da 2.1.337 neste head (local, mesma versão do CI): exatamente um `⚠ Found 1 warning:`, o aviso de bin/, um bloco "plugin directory warning" que o próprio CLI declara não mudar o resultado, e a última linha da falha do `--strict`. O passo, com essa saída e rc 1, sai 0; com um erro real acrescentado, sai 1.
- Forja pela saída: o validate ecoa conteúdo do plugin (seção "Provides": nomes de arquivos de bin/, matchers de hooks, agentes, skills). Linha injetada só pode **acrescentar** linhas: um cabeçalho de aviso a mais faz a contagem de ci.yml:598 dar 2 e reprova; não dá para apagar o cabeçalho real de erro ou de vários avisos (ci.yml:600) nem a última linha. Nome de arquivo não forja o aviso de bin/, porque o padrão de ci.yml:599 contém `/`. O único caminho que passa está em A1.
- Cadeia de suprimentos: o pino continua exato (`@2.1.337`), com `--allow-scripts` restrito ao próprio pacote e o instalador do binário logo depois (ci.yml:586), como antes. O e2e (ci.yml:417) e o diário seguem na 2.1.296: não é questão de segurança (A1 do parecer de devops).
- Testes do PR: `tests.test_ci_validate_pino` local, 7 OK. Concordo com o A3 do review (o subprocesso herda o ambiente, `BASH_ENV` incluso): na estação, um `BASH_ENV` poderia mascarar o teste; no CI o ambiente é do runner. Não acrescento achado, já está bloqueante lá. O A3 do QA (rc diferente de 1 aceito) também não é explorável por quem abre o PR: exige que o CLI imprima a saída completa, com a última linha, e depois saia com outro código.

## Ataques do corpo do PR
| Ataque | Teste | Conferido |
|---|---|---|
| Segundo aviso escondido junto do de bin/ | test_outro_aviso_junto_do_de_bin_reprova | passa; a guarda de :598 sozinha não é provada (A1 do review e do QA) |
| Outro aviso sozinho no lugar do de bin/ | test_outro_aviso_sozinho_reprova | passa |
| Erro real passa com o aviso de bin/ | test_erro_real_com_o_aviso_de_bin_reprova | passa; :600 sem caso isolado (A2 do review e do QA) |
| Pino volta à versão antiga | test_instalacao_da_validacao_usa_a_versao_do_time | passa e prova vermelho na base |
| Aviso aceito sem aparecer no log nem na anotação | test_aviso_de_bin_aparece_no_log_e_nao_reprova | passa e prova vermelho na base |
| Validação limpa deixa de passar | test_validacao_limpa_passa | passa |
| Tolerância com `continue-on-error` | test_passo_nao_usa_continue_on_error | passa |

## Achados
- A1 (recomendado) .github/workflows/ci.yml:599 · não explorável: o aviso de bin/ é aceito em qualquer linha; com bin/ vazio e um aviso real único, uma linha forjada no "Provides" passaria. Exige apagar bin/ inteiro, o que quebra a suíte. Correção: exigir o aviso logo após o cabeçalho.

## Sondas

## Detalhe dos achados
A1 · evidência: ci.yml:599 conta a linha do aviso de bin/ em qualquer posição do arquivo; a sonda local com a saída real da 2.1.337, trocando o aviso de bin/ por outro e injetando a linha de bin/ na seção "Provides", saiu 0 · caminho de ataque: um PR que esvazia bin/ (o aviso real some) e que tem um aviso novo único precisaria ainda de um campo ecoado com quebra de linha; esvaziar bin/ derruba a fábrica e a suíte inteira, por isso não é explorável · severidade: baixa · correção mínima: casar o aviso na posição dele, por exemplo exigir que a linha de bin/ seja a segunda depois do único `⚠ Found 1 warning:` (`grep -A2`), com um teste da entrada acima · esforço: P · dono: devops-engineer.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usadas: leitura estática, a análise estática de shell do ambiente, a 2.1.337 local para a saída real e o passo extraído com um CLI falso. Ausentes no ambiente (lacuna, não instalei): gitleaks, zizmor, actionlint, osv-scanner; o diff não traz segredo nem ação nova de terceiros.
