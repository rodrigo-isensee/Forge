---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-specs-teste-existente
commit: d426e182f4d5a529b61855f0aeaf857c779006e0
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049, specs de mutante com teste que existe (PR 1709, E1.3751)

## Achados
- A1 (recomendado) tests/mutantes/k164-mesma-base.json:17 · A guarda diz "merge puro da base libera", mas o teste citado não faz merge: cai por não achar o resultado gravado. Citar o teste novo do `git merge` deixa o texto certo; sondado: com `base = None` ele também falha.

## Parecer
Aprovado. afrouxamento real: não.

**O que foi conferido**
- Diff de 5 arquivos contra a base `01d6f5b935f3f0982a481c607170e4b73b2b263c`: uma linha em `bin/forge-testes`, duas specs, um módulo de teste novo e o fragmento. Nenhum hook, regra ou `forge-check` muda, e nenhum trecho `de`/`para` das specs muda; só os testes citados.
- Os cinco testes citados passam no head. Com cada um dos cinco mutantes aplicado sozinho numa cópia de rascunho, o teste citado falha por asserção, não por erro de carga.
- Os jobs de mutação das duas specs estão verdes no CI do head. O log deles não foi lido; a morte dos cinco vem da sonda local.

**Os testes novos conferem o motivo da recusa?** Sim.
- Base passada ao `cmd_pr` (`hooks/parecer.py:937`): o caso que libera exige código 0 e stderr vazio; o contraste, no mesmo caminho, exige código 2 e a frase que cita `src/app.js`. O 0 vem, portanto, da conferência, e não de um hook que não olhou.
- Base fora do fluxo (a guarda de `BASES_DO_FLUXO` em `bin/forge-check`): exige a frase que cita `src/outro.js`. Com o mutante, a recusa continua com código 2 e `R-REVIEW`, mas pela falta do resultado gravado, e o teste cai. Conferir só a recusa deixaria esse mutante vivo.

**O texto da guarda que diz "merge puro da base libera" precisa mudar agora?** Não. O mutante morre e o texto é só descrição; por isso A1 é recomendado. A saída mais simples é trocar o teste citado, não o texto.

**Decisão de escopo: a linha de `bin/forge-testes` é necessária e pertence a esta entrega; não deve sair.**
- O módulo novo importa `test_hooks` e `test_forge`, que executam o `forge-check`, e o mapa `FORGE_CHECK` tem de listar todo módulo assim. Sem a linha, `MapaDoForgeCheck.test_mapa_lista_todo_modulo_que_usa_o_forge_check` falha com `['test_k164_mesma_base'] != []`; com ela, passa. Tirá-la deixaria a suíte vermelha.
- A linha só acrescenta um teste à seleção; não muda lógica.
- A falta está no declarado do brief do autor, que pediu o módulo novo sem o mapa. O autor registrou a linha no corpo do PR.

**A conferência da entrega continua não cumprida.** Rodada sem gravar neste head, ela responde `escopo: fora do declarado no brief "bin/forge-testes"` e `resultado: não cumpriu`. Este parecer decide o mérito da linha e não substitui a conferência. A ferramenta está certa em recusar, e o merge deve esperar: quem coordena declara `bin/forge-testes` num brief selado da branch e refaz a conferência, sem registro à mão e sem mudar o código.

- ci: d426e182f4d5a529b61855f0aeaf857c779006e0 verde
