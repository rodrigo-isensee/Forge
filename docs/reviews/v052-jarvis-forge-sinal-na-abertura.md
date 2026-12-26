---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-jarvis-forge-sinal-na-abertura
commit: e167bd4ebb9e0e3e7fe0166b632f7174a854f46e
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-26
---
# Review: v052 (PR 1811, sinal na abertura do `jarvis-forge`)

Etapa E900.454, primeira rodada, no head e167bd4ebb9e0e3e7fe0166b632f7174a854f46e.

## Parecer
Reprovado, por um bloqueante no teste. A correção do atalho está certa e fica como está: o ajuste é só em `tests/test_jarvis_forge_sinal.py`.

A guarda do ramo sem token (`scripts/jarvis-forge:500`) não é provada de forma estável. O check de mutação da especificação nova passou na rodada 51898008048, no head de código, e reprovou na 51899997052, no commit seguinte, que só acrescenta o parecer de segurança: com o subshell retirado desse ramo, o teste passou. Com o mesmo código, o check obrigatório dá verde ou vermelho por sorteio, e uma regressão nesse ramo pode entrar sem aviso. Repetir a rodada não resolve.

## Respostas ao brief
- **A tolerância de até 3 restos é aceitável?** Sim, para o resto conhecido, e não é ela que reprova. Sem ela o teste ficaria instável no código certo: pela taxa pior que o PR declara (5 em 1396), cerca de 1 rodada em 3 teria ao menos um resto; com o limite em 3, cerca de 1 em 1000 passa dele. O preço é que uma regressão que só deixe o `claude` aberto, sem o atalho esperar, seria pega em parte das rodadas, não em todas. O teste compensa ao não tolerar o atalho que espera e ao imprimir os restos tolerados.
- **Onde a amostra falha, então?** No tamanho por ramo. As 120 voltas se dividem entre com e sem token, e o defeito num ramo só tem 60 chances. O próprio comentário (`tests/test_jarvis_forge_sinal.py:70`) aceita até 10% de erro por ramo, que é muito para um mutante de check obrigatório.
- **O subshell com `exec` é a menor correção?** Sim. É uma linha, sem `trap` novo. O `exec` direto perderia a limpeza do fim, e um `trap` de sinal encerraria o atalho no Ctrl+C tratado pelo `claude`; as duas alternativas têm mutante que morre. Código de saída, limpeza e token seguem iguais.
- **O tempo do teste cabe no CI?** Sim. O arquivo levou 37 s aqui, com carga de 8, e a amostra tem teto de 45 s. A parte mais lenta da suíte no head levou 9 min.
- **Afrouxamento real:** não. Nenhuma guarda, regra ou teste saiu. Em `tests/mutantes/v049-limpeza-jarvis-forge.json` só o trecho de origem acompanha a linha nova.

## Achados
- A1 (bloqueante) tests/test_jarvis_forge_sinal.py:206 · A amostra não prova o ramo sem token: sem o subshell só nele, o teste passou no CI (rodada 51899997052, mutação reprovada) e falhou na 51898008048, com código idêntico. Dê a cada ramo amostra própria e suficiente, ou force o instante do sinal, e prove com rodadas repetidas.
- A2 (recomendado) tests/test_jarvis_forge_sinal.py:227 · O teto de 45 s pode encerrar a amostra com poucas voltas e o teste passa calado: não há mínimo, e o total de voltas só aparece quando há resto. Exija um mínimo de voltas por ramo ou imprima sempre o total.

## Evidência
- `tests.test_jarvis_forge_sinal`: 9 testes, OK, em 37 s. `tests.test_jarvis_forge_limpeza` e `tests.test_jarvis_forge_gh_token`: 37, OK.
- Amostra no head, 3 rodadas de 120 voltas (28 a 32 s): nenhum resto. No atalho da develop, 3 rodadas, 156 voltas: 11 com o atalho esperando e 10 com o `claude` deixado aberto. A correção faz o que diz.
- Amostra com o subshell retirado só do ramo sem token, 20 rodadas locais: pega nas 20, mas em 2 delas só pelo limite de restos, e em 2 já depois da volta 80. A sobrevivência vista é a do CI; aqui ela não se repetiu.
- `forge-mutante` local: uma tentativa, recusada por carga; vale o check do CI.

Linha do CI: a rodada do head de código terminou verde. A seguinte, com o mesmo código, está vermelha na mutação (A1), por isso este parecer não grava a prova de CI verde.

Limites: não medido com o `claude` real nem em terminal de verdade.
