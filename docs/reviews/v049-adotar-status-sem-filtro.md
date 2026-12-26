---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-adotar-status-sem-filtro
commit: 8fd150bbff66d50c2d2cc02463ddfddf8a4f4a57
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049, diagnóstico do forge adotar (PR 1727, E1.3639 e E1.3671)

## Achados
- A1 (recomendado) bin/forge-adotar:205 · Projeto que define filtro na própria config: arquivo já salvo pode contar como não salvo, e a mensagem manda fazer commit ou stash, o que não resolve. Reproduzido; o PR declara o risco e a adoção para sem alterar nada. Sugestão: citar essa causa na mensagem.

## Parecer
Aprovado.

- ci: 8fd150bbff66d50c2d2cc02463ddfddf8a4f4a57 verde

**O diagnóstico dá o mesmo resultado que antes num repositório comum?** Sim. Rodei o `--so-ler` da `develop` e o do head em 16 repositórios montados para isso e comparei código de saída, saída e erro. Em 14 são idênticos: limpo, modificado, horário antigo, arquivo novo com acento, renomeado, apagado, HEAD destacado, com `develop` e remoto, com hook próprio, com `core.hooksPath` de outra ferramenta, com `core.autocrlf`, com `status.showUntrackedFiles=no`, com `status.short` e `status.branch`, e em conflito de merge. Os 2 diferentes têm filtro na config do próprio repositório (A1). Repositório com submódulo muda de propósito: o conteúdo não salvo dentro dele vira aviso. Esse caso não entrou na comparação; quem o cobre é o teste do diff.

**afrouxamento real: não.** Nenhuma regra, trava ou teste da fábrica sai ou enfraquece, e a catraca passou sem rótulo. As duas entradas antigas de mutante (`v0450-adotar-2.json` e `v0450-adotar-5.json`) só acompanham as linhas que mudaram. Uma checagem do produto fica mais permissiva: conteúdo não salvo dentro de submódulo não impede mais a adoção. Não a conto como afrouxamento porque o diagnóstico avisa, a troca de commit do submódulo continua aparecendo e a adoção não faz checkout nem commit dentro dele. No resto o diff é mais estrito: falha do git, que antes aparecia como "nenhum trabalho não salvo", agora impede a adoção.

**Código.** O comportamento novo está concentrado em `sem_programas`, `git` e `nao_salvos`, e o status antes e depois do "s" usa a mesma função. A config do usuário segue valendo. Cada guarda nova tem teste do ramo de falha e mutante declarado, e a mutação das quatro specs do diff está verde no CI.

**Testes.** Rodei as classes `ConfigDoRepositorioLido` e `Leitura` de `tests/test_adotar.py`: 28 testes, OK, com o git 2.53.0. Nessa versão o teste do gancho da config confere só a opção passada ao git. A parte viva pede o git 2.54 ou mais novo: a suíte do CI está verde e o CI registra o git 2.56.1 no job da catraca; não li a versão no log do job da suíte.
