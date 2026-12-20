---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-esperar-a-vez-unica
commit: b4344bc9b4a7d8618b54e24917ee1f23e02a2741
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-20
---
# Review de segurança: v049-esperar-a-vez-unica

PR 1622 (E1.3080, I-274 A3), diff `465c89297..b4344bc9b`, etapa E1.3105.

## Gatilhos
Gatilhos: código de controle da fábrica em `bin/` (o `forge-testes`, executado pelo `.githooks/pre-push` no plano dirigido), semáforo de carga e memória, specs de mutante das guardas do semáforo.

## Veredito: afrouxamento real, por cobertura
A troca da espera em si é equivalente à cópia antiga, ramo a ramo: dispensa (envio, hook ausente ou link simbólico) em `bin/forge_semaforo.py:35`, calada; prazo vencido, espera inválida ou erro ao chamar viram `CAUSA_PRAZO` (`bin/forge_semaforo.py:42`) e só essa causa avisa (`bin/forge-testes:1531`), como antes; rc do hook diferente da vez segue calado, como antes; o hook vem do clone do script e o cwd é o mesmo (`bin/forge-testes:1530`). Provado por `tests/test_esperar_a_vez_unica.py` (4 OK local) e pela CI do head.

O afrouxamento está na carga: o `forge-testes` passa a executar, ao carregar (`bin/forge-testes:113-115`, nível do módulo, também no `--listar`), um segundo arquivo irmão, `bin/forge_semaforo.py`. A guarda E13.1 do v0456 (decisão do dono, 2026-11-10) recusa o plano dirigido do pre-push quando o arquivo irmão carregado pelo caminho é link simbólico (`.githooks/pre-push:585`), mas cobre só `bin/forge_apoio_testes.py`. Com o módulo novo, o mesmo ataque que a E13.1 fecha volta por outro arquivo: S1 prova que o plano dirigido segue e executa código de fora do clone. A guarda não foi editada; o que encolheu foi a parte do código executado que ela cobre.

## Achados
- A1 (bloqueante) .githooks/pre-push:585 · a guarda E13.1 recusa só bin/forge_apoio_testes.py como link simbólico; o forge-testes agora executa também bin/forge_semaforo.py ao carregar (bin/forge-testes:113), e o plano dirigido roda código de fora do clone. explorável: S1. Correção: somar [ ! -L bin/forge_semaforo.py ] e o teste.
- A2 (recomendado) tests/test_pre_push_link_apoio.py:1 · a guarda lista os módulos à mão; o próximo spec_from_file_location do forge-testes repete o A1. Um teste que lê os arquivos carregados pelo caminho em bin/forge-testes e exige cada um na condição da linha 585 fecha a classe.

## Sondas
- S1 · fixture Base de tests/test_pre_push_afetados.py; bin/forge_semaforo.py comitado como link simbólico para arquivo fora do clone que grava uma marca; FORGE_PREPUSH_SUITE=afetados · espera: plano recusado, suíte inteira, sem marca · obtido: rc=0, plano dirigido, marca gravada

## Detalhe dos achados
**A1.** Evidência: `.githooks/pre-push:585` (condição da função `afetados`), `bin/forge-testes:113-115` (carga pelo arquivo), S1. Na mesma sonda, o apoio como link é recusado (suíte inteira, código de fora não executado) e o semáforo com alvo ausente também cai na suíte inteira: só o alvo presente fora do clone passa.
Caminho de ataque: quem escreve na branch (agente ou contribuidor) comita `bin/forge_semaforo.py` como link simbólico para um caminho absoluto fora do clone, gravável por outro processo ou por ele mesmo depois do review. O diff mostra só o caminho, não o código; quem envia a branch com o plano dirigido executa esse código no carregamento do `forge-testes`, antes de qualquer teste, e ele pode trocar o plano (rodar nada). É o caso que a E13.1 descreve para o apoio. Limites: o plano dirigido é opção (`FORGE_PREPUSH_SUITE=afetados`), e o CI segue juiz (no runner o alvo não existe e a ferramenta falha fechada). Severidade: baixa. Esforço: P.
Correção mínima: em `.githooks/pre-push:585`, a condição passa a recusar os três arquivos que o plano executa: `bin/forge-testes` (já), `bin/forge_apoio_testes.py` (já) e `bin/forge_semaforo.py` (novo); em `tests/test_pre_push_link_apoio.py`, o caso do semáforo como link (suíte inteira, plano recusado); e a guarda nova numa spec de `tests/mutantes/`. Dono: o autor do E1.3080 (o pre-push é hook do repositório, não workflow).

**A2.** Recomendado, volta ao autor junto com o A1 (`R-SEGURANCA`). Dimensão nova da matriz desta família: "arquivo irmão carregado pelo caminho". Hoje a lista é manual, e foi assim que o módulo novo ficou de fora. Esforço: P. Dono: o mesmo do A1.

Sem achado no resto do diff: o MAPA e os testes que copiam o `forge-testes` só passam a copiar o módulo; as specs de mutante reapontadas mantêm a guarda no arquivo novo; nenhum workflow, lista de proteção ou regra tocados. CI do head `b4344bc9b4a7d8618b54e24917ee1f23e02a2741`: todos os checks concluídos e verdes (run 50642211981).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura estática do diff, a sonda S1 local (fixture do próprio repositório, em pasta temporária) e `tests.test_esperar_a_vez_unica` e `tests.test_pre_push_link_apoio` locais (6 OK). Faltam no ambiente (lacuna, sem instalação): varredor de segredos, SAST e linters de workflow; o diff não traz segredo nem workflow, e o passo de segredo roda no CI.
