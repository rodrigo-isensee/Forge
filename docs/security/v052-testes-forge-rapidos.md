---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-testes-forge-rapidos
commit: be2a278e8d5e5217227dfea4f426107c71631c0c
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-02
---
# Review de segurança: test_forge com o forge-check num fork (PR 2107, E900.1856)

Aprovado, sem bloqueante. Só testes: nenhum controle do Forge muda, e nenhum teste de recusa, de trava ou de registro vazio perdeu força.

afrouxamento real: não. As asserções e os testes são os mesmos, e as chamadas comparadas deram o mesmo resultado nos dois modos.

- ci: be2a278e8d5e5217227dfea4f426107c71631c0c verde

## Gatilhos
Gatilhos: nenhum da lista; parecer exigido em todo PR fora da promoção.

## Achados
- A1 (recomendado) tests/test_forge.py:763 · não explorável: o prazo por SIGALRM no filho não tem teste próprio; se ele deixar de armar, nenhum teste acusa, e uma chamada presa só para no limite do job. Correção: um teste com script que dorme, exigindo o estouro. Vira cartão.

## Sondas

## O que foi conferido
- **Força dos testes:** o diff não muda nenhuma linha de asserção nem de `def test_`. Rodei 315 testes das classes que usam os auxiliares trocados, com 570 chamadas feitas nos dois modos a partir da mesma pasta. Código de saída, saída, erro e arquivos gravados foram iguais em todas; 312 delas terminam em recusa ou erro (código 1 ou 2). Ficaram fora da conta o índice do git, o `FETCH_HEAD` e o identificador que o cliente da forja sorteia a cada execução.
- **Código de saída:** com script de brinquedo, saída numérica, saída com texto, exceção e morte por sinal chegam ao teste com o código esperado; queda nunca vira zero.
- **Espia:** com o `subprocess.run` trocado, a chamada volta ao subprocesso (linha 774), e o teste que exige um mínimo de chamadas vistas segue valendo.
- **Ambiente:** o filho recebe só o `env` dado. `GIT_DIR`, `FORGE_*` e `CLAUDE_PROJECT_DIR` falsos no pai não chegaram a ele. `rodar_na_raiz` (linha 787) trocou a cópia do ambiente do processo pelo `ambiente_limpo()`, que tira essas variáveis. O que o `ambiente_limpo()` não retira segue herdado, como já era na base; o PR não acrescenta herança nenhuma.
- **Prazo:** o alarme é armado só no filho, sobre ele mesmo (linhas 762 a 765). Na sonda, o estouro veio em 1 s, um processo vizinho seguiu vivo, o pai ficou sem alarme pendente, e um fork alheio, fora da chamada, não recebeu alarme. O processo neto também não o recebe e termina sozinho.
- **Projeto de partida copiado:** em três combinações de ramo e stack, a cópia tem os mesmos 63 arquivos, modos e conteúdo do projeto montado direto, salvo o índice do git, e nenhum arquivo cita a pasta do modelo. O `core.hooksPath` é relativo, então o pre-push testado é o da cópia. Os testes que conferem o `forge-init` seguem a rodá-lo.
- **CI do head:** as 10 partes da suíte, a instalação, a mutação do diff e a catraca verdes, sem rótulo; pendente só `bateria (espera parecer)`.

## Detalhe dos achados
**A1.** Severidade informativa; esforço P; dono: o autor da E900.1803. Sem caminho de ataque: afeta só quem roda a suíte. O comportamento de hoje está certo, pela sonda acima; falta o teste que o guarde.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura estática e sondas locais, no máximo duas ao mesmo tempo; nem suíte completa nem mutação nesta máquina. As specs antigas de mutação que citam este módulo não rodaram com a mudança, como o PR declara. Ausentes do ambiente: gitleaks, osv-scanner, Semgrep e zizmor; o diff não tem dependência nem workflow, e a leitura dele não achou segredo.
