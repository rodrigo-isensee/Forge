---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-commit-sumido-diz-o-comando
commit: bc6a2b0877c9d4dc993563ef35d72d86672723ad
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, etapa E900.1114 (PR 2007)

Diff lido inteiro, de `bb8a7215926e2070d6f4b3370e4ad6e80c72cf51` a `bc6a2b0877c9d4dc993563ef35d72d86672723ad`: 8 arquivos.

## Parecer
Aprovado, sem achado. Quem recebe o aviso do commit que o git não lê sai do problema com o comando da mensagem.

afrouxamento real: não. Em `bin/forge-check` mudam a docstring e o texto do último `return` de `motivo_do_ilegivel`. A condição da função e os dois pontos que a chamam (o `pr` e a volta) são os da develop: o que era recusado continua recusado, com o mesmo código de saída.

**O comando.** O sha da mensagem vem da leitura de `parecer conferido`, que só aceita 40 caracteres hexadecimais: sai inteiro e sem nada que o shell interprete. Nenhum script ou hook lê o texto antigo.

**No servidor real.** O PR declara que só exercitou um origin local. Conferi com o head de um PR antigo, ausente do clone: depois do `git fetch origin`, o pai seguia ilegível; depois do `git fetch origin <sha>`, ficou legível.

**Os quatro testes antigos.** Seguem comparando o texto inteiro, agora com o sha. Nenhum caso ou asserção saiu: ausente, sem pai, um e vários commits, branch de trabalho e integração, e o código de saída diferente de zero.

**O teste novo.** Tira o comando da saída do `forge-check pr` e o roda num clone sem o commit. Antes, prova que o `git fetch` sozinho não resolve; depois, que o pai ficou legível e que a mensagem sumiu.

**Limite aceito.** Com vários commits ilegíveis, a mensagem dá o comando do primeiro, e o seguinte aparece na próxima conferência. Está declarado no PR e a contagem segue na linha.

**Develop de hoje.** Trazer `5aaf8f115f4a89cade139088033f58fe03ecf8c1` não dá conflito nem muda o patch: o `git patch-id --stable` é o mesmo nas duas bases.

**Provas**
- `python3 -m unittest -q tests.test_commit_sumido_diz_o_comando`: 1 teste, OK.
- CI deste head: suíte, instalação, mutação da spec do diff e conferência da catraca verdes. Pendentes só os checks que esperam o parecer e o rótulo.
- Não rodado aqui: os quatro módulos antigos, a suíte e a mutação (máquina carregada); valem os do CI.

- ci: bc6a2b0877c9d4dc993563ef35d72d86672723ad verde
