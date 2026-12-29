---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-prazo-do-git-vizinhos
commit: ab98566db316abffdf5aa7cc39e52ce242c4689b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, prazo do git na raiz do forge-testes e na spec do forge-mutante (E900.771, PR 1950)

## Parecer
**Aprovado**, sem achados. Nos dois pontos, o prazo estourado sai com código 2 e uma linha no stderr; o resto segue como antes.

afrouxamento real: não. As duas ferramentas continuam falhando quando o prazo estoura: só o código muda, de 1 para 2, e o CI, o diário e o pre-push reprovam com os dois. Nenhuma asserção, guarda ou limite de tempo saiu. A catraca pede o rótulo porque `bin/forge-mutante` é arquivo protegido.

- ci: ab98566db316abffdf5aa7cc39e52ce242c4689b verde

Run 52520771431: as 10 partes da suíte, a instalação e a mutação da spec do diff verdes. Pendentes, só os que esperam o parecer ou o rótulo.

### As perguntas do brief
**1. Só o prazo estourado muda de saída?** Sim.
- **forge-testes:** a condição nova vem antes do `sys.exit` antigo, que não mudou. Fora de um repositório, a ferramenta ainda sai 1 com a mensagem de antes (executado).
- **forge-mutante:** o `raise` devolve qualquer outro `RuntimeError` como veio. A spec que o commit não tem continua sendo `ValueError`, tratada dentro de `specs_fora_do_commit`.

**2. A leitura do `__context__` é segura no caminho real?** Sim.
- **Por leitura:** o `git_lido` levanta o `RuntimeError` dentro do `except`, com `from None`. Isso esconde o contexto no rastro, mas não o apaga. O git que responde com erro levanta fora de `except`, sem contexto, e não se confunde com prazo.
- **Por execução:** com o git verdadeiro e o limite do módulo reduzido, sem injetar erro, as duas ferramentas saíram 2 com a linha esperada: `git rev-parse: não rodou (TimeoutExpired)` e `git show: não rodou (TimeoutExpired)`.
- É a mesma leitura já usada em `vermelho` e em `sha_de`.

**3. O motorista do teste ainda prova os casos antigos?** Sim. O alvo agora casa pelo último argumento, sem exigir `rev-parse`, mas os casos antigos conferem a mensagem inteira, que traz `git rev-parse`: estouro em outro comando os deixaria vermelhos. O alvo vazio, dos casos sem estouro, não casa com nenhum comando.

**4. A spec de mutação guarda as duas condições?** Sim. Cada condição tem um mutante que a desliga, um que a torna sempre verdadeira e um que troca a saída 2 por 1. Os seis trechos casam uma única vez com o código, e a mutação do CI está verde. Nas outras specs, nenhum trecho desses três arquivos mudou de contagem entre a base e o head.

### O que foi conferido
- `python3 -m unittest tests.test_prazo_do_git_sem_veredito` no head: 13 testes, `OK`.
- O estouro real nas duas ferramentas, num repositório descartável.
- O corpo do PR e o fragmento descrevem o que o diff faz, inclusive o `git status` vizinho que ficou fora desta entrega.
- Não rodei a suíte nem os mutantes à mão: a prova deles é o CI deste head.
