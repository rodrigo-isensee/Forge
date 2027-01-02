---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-testes-hooks-rapidos
commit: 7ece407a6590c45250ae1bd50e1c3ca8029f49d5
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-02
---
# Review de segurança: test_hooks com os hooks num fork (PR 2113, E900.1909)

Aprovado, sem bloqueante. Só testes: nenhum hook, comando ou workflow muda.

afrouxamento real: não. Nenhuma asserção nem teste saiu, os casos que provam o hook como o Claude Code o parte seguem por subprocesso, e as 382 chamadas comparadas deram o mesmo resultado nos dois modos. O fork pode esconder um tipo de defeito (A1), que as fatias de fixtures, mantidas por subprocesso, acusam.

- ci: 7ece407a6590c45250ae1bd50e1c3ca8029f49d5 verde

## Gatilhos
Gatilhos: nenhum da lista; parecer pedido pelo brief (classe C, apoio dos testes de trava).

## Achados
- A1 (recomendado) tests/test_hooks.py:827 · não explorável: o filho herda os submódulos da biblioteca padrão já carregados no pai; hook que use um sem importá-lo passa no fork e falha num processo novo. Hoje as fatias por subprocesso acusam. Correção: teste que exija a importação própria. Vira cartão.

## Sondas

## O que foi conferido
- **Asserções e testes:** o diff tira quatro linhas, todas de chamada ou de assinatura; cada uma volta com o parâmetro ou o servidor novo. A contagem de linhas com `def test_` ou `self.assert` é 1070 na base e no head.
- **O que segue por subprocesso:** prazo de produção, `como_o_claude_code` e passo lento (linha 660); `LANCADOR` trocado, `subprocess` espiado e ambiente de partida diferente (linha 766); as fatias de fixtures (linha 992).
- **Estado herdado:** com um hook de brinquedo, ambiente, argumentos, caminho de importação, pasta, máscara de arquivos, sinais, alarme, linhas de execução e opções do interpretador saíram iguais aos de um processo novo. Uma variável falsa posta no pai não chegou ao filho. Nenhum descritor do pai sobra além do tubo de resposta. O cache dos hooks não passa: os módulos do repositório são relidos.
- **Trocas na biblioteca padrão:** uma troca que o pai faça (`mock.patch`) chegaria ao filho. Nas trocas lidas em `tests/test_hooks.py`, as funções são chamadas direto, sem `rodar` dentro delas.
- **Código de saída:** recusa (2), saída com texto, exceção e morte por sinal chegam ao teste como num processo novo, também pelo servidor de fork. Duas diferenças, nenhuma vira aprovação: `os._exit` chega como -9, e código acima de 255 não é reduzido a um byte. Nenhum hook usa `os._exit`.
- **Prazo:** o estouro veio em 1 s, com o filho morto.
- **Chamadas reais nos dois modos:** 64 testes de `SalvarAoParar`, `HookDir36`, `HookSessaoDoForge`, `test_hooks_fila27` e `test_parecer_atalho_do_forge`, verdes. De 383 chamadas, 382 foram refeitas num processo novo a partir da mesma pasta: código, saída e erro iguais, salvo data e duração, que a comparação ignora; 246 são recusas. A que ficou fora usa um FIFO.
- **CI do head:** as 10 partes da suíte, a instalação, a mutação do diff e a catraca verdes, sem rótulo; pendente só a `bateria`, que espera parecer.

## Detalhe dos achados
**A1.** Severidade informativa; esforço P; dono: o autor da E900.1907. Sem caminho de ataque: é fidelidade do teste.
- Prova: em cópia descartável, troquei `import urllib.parse` por `import urllib` em `hooks/conformidade.py:33`. Das 10 fixtures da conferência do rótulo pela API, 7 falham num processo novo e nenhuma falha no fork.
- Por que não bloqueia: essas fixtures rodam por subprocesso nas fatias, então a suíte acusaria o defeito. Nos hooks e no `bin/forge-check` de hoje, todo submódulo que precisa de importação própria a tem; não há defeito escondido agora.
- Correção mínima: um teste que leia os hooks e o `bin/forge-check` e exija a importação própria de cada submódulo usado, e uma linha no comentário da linha 751 dizendo que as fatias ficam por subprocesso também por isso.

**Alcance maior que o descrito.** O `rodar` é importado por outros módulos de teste, que passam a usar o fork sem que o PR o diga. O CI os rodou verdes; dois deles estão na comparação acima.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura estática e sondas locais; nem o módulo inteiro, nem suíte completa, nem mutação nesta máquina. Não comparei nos dois modos as classes restantes; para elas vale o CI. Ausência de varredura: gitleaks, osv-scanner, Semgrep e zizmor não foram rodados; o diff não tem dependência nem workflow, e a leitura dele não achou segredo.
