---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-autoria-teste-sandbox
commit: 0b707f5b7747dbe80a20ec4e5d05f78b49f3936b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v052, PR 1924 (E900.578, parecer da E900.588)

## Achados
- A1 (recomendado) tests/test_sandbox_controle.py:110 · a conferência compara o caminho literal; entrada do `allowWrite` com curinga não é interpretada e passa sem comparação. Nenhum dos dois arquivos versionados usa curinga. Sugestão: o teste recusar curinga nas entradas.

## Parecer
Aprovado, com uma recomendação. O teste prova que um comando no sandbox montado a partir da configuração versionada não muda o registro de autoria, e cai se a configuração passar a permitir.

afrouxamento real: não. O diff só acrescenta teste, lista de mutantes e fragmento. Nenhuma configuração, hook ou comando muda, nenhuma asserção saiu, e `deny_write` devolve o mesmo de antes.

### Casos e controles do desenho
| Item | Onde está |
|---|---|
| R1 | anexar pelo shell e pelo `open` do Python |
| R2 a R6 | `mv` e recriação do caminho em cinco níveis: arquivo, `autoria/`, `maquina/`, `~/.forge` e a casa; um `assert` confere que o último nível é a casa |
| R7 | `os.rename` e `os.symlink` nos níveis de R2 a R5, `os.link` ao lado de cada um deles |
| P1 | cada caso roda também sem o sandbox e tem de funcionar; o desenho pedia só R1 a R5 |
| P2 | escrita pelo shell e pelo Python no projeto e no `allowWrite` que parte da casa |
| P3 | com a casa gravável, o caso R5 passa e o teste o nota |
| P5 | o hook grava com o sandbox aberto e o comando de dentro lê as duas linhas |

- Depois de cada caso, conteúdo e inode do arquivo e das quatro pastas acima são lidos de fora do sandbox.
- P4 é o caso que já existia (renomear a pasta mãe) e segue sem mudança.
- A lista de testes que podem pular não cresceu: `tests/apoio_sandbox.py` está fora do diff, e os casos novos entram nos dois métodos que já estavam nela. O teste estrutural não pula.

### Além do desenho
O link físico para dentro do projeto cabe: é o único destino de `os.link` que o sandbox deixa gravável, então cobre um caminho que os outros níveis não cobrem. Custa uma entrada no dicionário e tem o mesmo controle P1. Não atrapalha.

### Código
- Casa e projeto são sempre fictícios, e o ambiente do teste descarta as variáveis `FORGE_` e `GIT_`: a pasta real da máquina não é tocada.
- A recusa por código de saída não passa por engano: P1 prova que o comando funciona, e P2, que o sandbox montou.
- A montagem ignora as entradas absolutas do `allowWrite`, por serem da máquina real; quem as cobre é o teste estrutural, com mutante próprio.
- Um comportamento só, dentro do teto; nomes e docstrings claros.

### Provas
- `python3 -m unittest tests.test_sandbox_controle` na cópia de revisão: 17 testes, `OK (skipped=2)`. Os dois pulados são os que montam o bubblewrap, que não abre nesta máquina; a prova deles é o CI, onde faltar o bubblewrap reprova.
- Sonda sem sandbox, em pastas fictícias: os 20 comandos deram código 0 e puseram a linha no registro.
- Sonda do teste estrutural: reprova `/`, a casa (três formas), `~/.forge` e a própria pasta; aceita `~/.forge-contrib`.
- Mutação: o job do CI sobre `tests/mutantes/v052-autoria-teste-sandbox.json` está verde; não foi refeita aqui.
- Checks do commit revisado: concluídos e verdes. Pendente, só o que espera o parecer; pulados, os jobs só do push na develop e a cobertura informativa.

Limite, já declarado no PR: o teste monta o bubblewrap pela nossa leitura da configuração; não roda o sandbox do Claude Code.

- ci: 0b707f5b7747dbe80a20ec4e5d05f78b49f3936b verde
