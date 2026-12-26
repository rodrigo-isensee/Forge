---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-prazo-do-git-sem-veredito
commit: dc15652d391ee5324bc8753b4dce6620fc775551
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052, E900.356 (PR 1788)

## Achados
- A1 (bloqueante) tests/test_testes_tocados.py:713 · a lista fixa dos módulos que cobrem o `bin/forge-mutante` não tem o `test_prazo_do_git_sem_veredito`, que o `COBRE` do módulo novo pôs no mapa; o teste falha no CI (suíte, parte 1/10) e na cópia do revisor. Acrescentar o nome à lista.
- A2 (recomendado) bin/forge-testes:1337 · o teste `isinstance(erro.__context__, subprocess.TimeoutExpired)` está repetido no `bin/forge-mutante:1117` e depende do contexto de um erro levantado com `from None` em outro módulo; um erro próprio do prazo no `forge_apoio_testes.py` diria isso num lugar só.

## Parecer
Reprovado pelo A1, só: a suíte do commit revisado está vermelha por causa da entrega. O código das duas ferramentas está certo, e a correção é de uma linha num teste.

**A1.** O módulo novo declara em `COBRE` as duas ferramentas, como deve. Com isso ele passa a entrar no plano de testes do `bin/forge-mutante`, e o `test_forge_mutante_tem_regra_no_mapa_e_nao_cai_na_suite_completa` compara esse plano com uma lista escrita à mão. A única diferença entre o obtido e o esperado é o nome do módulo novo. Não é falha de infraestrutura: rodar de novo não resolve.

**Algum outro `resolver` das duas ferramentas ficou sem tratamento?** Não. As chamadas, por caminho:
- `forge-testes --vermelho`: base e head, tratadas aqui.
- `forge-mutante` com spec: `--rev` e `--base`, tratadas aqui pelo `sha_de`.
- `forge-mutante`, em `base_do_diff` e `specs_do_rev` (`--cobertura` e `--conferir`): quem as chama já apanhava o `RuntimeError` e saía 2 com o motivo. Não precisavam mudar.

**O tratamento está num lugar só, sem duplicar?** Dentro do `forge-mutante`, sim: o `sha_de` serve às duas opções e absorveu as duas mensagens de referência ilegível, com o texto igual ao de antes. Entre as duas ferramentas, a condição que reconhece o prazo aparece duas vezes (A2). São duas linhas curtas, com teste e mutante de cada lado, por isso só recomendo.

**Outro erro do git segue como hoje?** Sim. O que não é prazo sobe igual, com a mesma mensagem e saída 1, e a referência que não existe segue com saída 2 e o texto de sempre. Os testes `test_outro_erro_do_git_segue_como_hoje` e `test_sem_estouro_igual_a_hoje` passam na base e no head, nas duas ferramentas, o que mostra que esse comportamento não mudou.

**Afrouxamento real: não.** A saída 2 também é falha, e nada que era recusado passa a ser aceito. Nenhum teste nem regra saiu, e o prazo é o mesmo.

**Prova e tamanho.** `forge-testes --vermelho` contra a base do PR, restrito ao módulo novo: os quatro testes de prazo falham na base e passam no head, por asserção. O módulo carrega e passa (8 testes) pelo `discover -s tests` e pelo nome completo, o que fecha a queda da rodada anterior. São 33 linhas de código, um comportamento só.

**CI.** Lido com a rodada do commit revisado terminada: a parte 1/10 da suíte está vermelha, pelo A1. As outras nove partes, a mutação da spec do pedido, a instalação e as verificações longas estão verdes.
