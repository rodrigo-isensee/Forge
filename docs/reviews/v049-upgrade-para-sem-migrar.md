---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-upgrade-para-sem-migrar
commit: 9705484dd4635c8e0cf9b157d2c423bd9751671c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-23
---
# Review: v049 (E1.3479, PR 1683, entrega da E1.3465)

- ci: 9705484dd4635c8e0cf9b157d2c423bd9751671c verde

Lido no `gh pr checks 1683`: suíte 10/10, instalação, mutação da spec do diff, verificações longas, teto de pulados e catraca passaram. Pendente só a `bateria`, que espera os pareceres.

## Achados
- A1 (recomendado) migrations/0.50.5/migrar:18 · a mensagem manda voltar à branch de origem e apagar a do upgrade, mas a última linha que a pessoa lê, do forge-upgrade:193, diz "Resolva à mão na branch". Quem corrige e commita nela e repete recebe só "a branch já existe" (saída 2). Alinhar as duas
- A2 (recomendado) bin/forge-upgrade:61 · defeito anterior a este PR: sem develop e parado na branch do upgrade, a base vira ela mesma; --apagar-mesclada apaga a referência da branch atual, o switch falha e o commit da correção fica sem branch. Recusar quando a base é a própria branch do upgrade

## Parecer
Aprovado, sem bloqueante.

**Faz o que o cartão pede.** As duas saídas "não alterado" (`migrar:36` e `:92`) saem 1 no stderr. O `forge-upgrade`, sem mudança, para antes de gravar o `.forge/versao`. Ausente, sandbox desligado com arquivo legível e entradas já presentes seguem saindo 0.

**Caminho de volta de quem fica parado: basta.** A mensagem traz o motivo, diz que a versão não foi gravada e dá os passos. Sonda em projeto temporário com chave repetida, seguindo a mensagem (corrigir, voltar à `develop`, commitar, apagar a branch, repetir): saída 0, versão 0.50.5 gravada e migração commitada. O ponto fraco é a frase do `forge-upgrade` que vem depois e aponta para outro caminho (A1). Seguir essa frase não perde nada quando há `develop`, só obriga a voltar à mensagem ou ao LEIA; por isso não bloqueia. Sem `develop`, há o defeito antigo do A2.

**Sandbox desligado e settings fora do formato: parar é aceitável.** Sondas com chave repetida e sandbox desligado, chave repetida sem bloco `sandbox`, BOM e arquivo vazio: todas param com saída 1, com o motivo. Com JSON inválido não há como saber se o sandbox está ligado. Com chave repetida daria para saber em parte dos casos, mas isso pediria uma segunda leitura tolerante para poupar um conserto que a pessoa precisa fazer de qualquer modo. O custo é uma parada por projeto, reversível e explicada; o PR a declara em "Riscos e pendências".

**Abertura automática.** `bin/forge_sempre_atual.py:891-903` já trata a falha: remove a worktree, apaga a branch pela metade, registra o motivo e tenta de novo na abertura seguinte. Não trava a sessão nem deixa branch sobrando.

**Escopo ampliado (mapa do `forge-testes`): necessário.** Numa cópia avulsa com o mapa da base e o teste novo, `MapaCobreOQueOsTestesLeem.test_todo_arquivo_lido_por_um_modulo_roda_esse_modulo` reprova: `bin/forge-upgrade` não levava ao `test_migracao_0_50_5`. A mudança só acrescenta o módulo; nada sai do mapa.

**Afrouxamento real: não.** A migração ficou mais estrita, o mapa roda mais testes e as asserções trocadas passam a exigir saída 1 com o texto da correção. Nenhum teste saiu.

**Migração já publicada.** Editar a 0.50.5 alcança quem ainda não passou por ela. Quem já passou não é alcançado, e o LEIA e o changelog dizem o que conferir à mão.

**Mutantes.** Os dois declarados cobrem as duas saídas mudadas e morreram no CI. As 4 specs anteriores da mesma migração não rodam neste diff; por leitura, os trechos que trocam seguem no arquivo e os testes citados ainda os distinguem pelo texto ("recusado", "aviso:"), não só pelo código de saída.

**Testes rodados aqui:** `tests.test_migracao_0_50_5` (17, verdes) e `tests.test_testes_tocados.Mapa` (26, verdes).
