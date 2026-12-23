---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-selar-limpa-espera
commit: dced07076f35102fde23e8419351ac94ba36ae53
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-23
---
# Review: v049-copia-selar-limpa-espera (E1.3456, PR 1679)

## Achados
- A1 (bloqueante) bin/forge-copia:984 · espera íntegra apagada por erro de sistema: `manifesto()` (:477) engole o `OSError` da subpasta, a recusa sai como "não bate" e `sai` a trata como conteúdo. O brief da E1.3445 e a P4.1 mandam o `OSError` ficar. Reproduzido com EIO e com EMFILE (S1, S2)
- A2 (recomendado) bin/forge-copia:884 · o `rmtree` que cai no meio pode já ter tirado o `registro.json`: a rodada seguinte lê "em escrita", não imprime nada e a sobra fica muda no disco. Reproduzido (S2, S3). Tirar o `registro.json` por último, ou cobrir no corte dos prazos

## Sondas
- S1 · espera íntegra com `dm/n/f`; `os.open` de `n` sobe EIO uma vez; `deps --selar` · espera: recusada por erro de sistema, e a espera fica · obtido: `recusada: o manifesto.json não bate com a pasta da espera`, `; apagada`, espera fora do disco
- S2 · espera íntegra de 40 níveis (sem limite, promove); `RLIMIT_NOFILE` 30; `deps --selar` · espera: recusada por erro de sistema, e a espera fica · obtido: `não bate`, `; não consegui apagar (OSError: Errno 24)`, só `dm` no disco; rodada seguinte sem limite: nenhuma linha
- S3 · espera recusada pelo registro; `rmtree` tira o `registro.json` e sobe EIO; duas rodadas · espera: a segunda rodada diz a sobra · obtido: a segunda sai 0 sem nenhuma linha, e a pasta fica

## Parecer
**Reprovado** por A1. O resto da entrega está certo.

**O caso declarado pelo autor (A1).** O `manifesto()` já omitia a subpasta que não abre, mas antes deste PR isso só custava uma recusa, e a rodada seguinte promovia a espera. Agora custa a espera. A mesma falha tem dois destinos: em `dm`, a raiz do modelo, o `OSError` sobe e a espera fica (conferido); uma pasta abaixo, ela é apagada. O próprio critério de reversão do PR, "uma espera íntegra (...) apagada por uma rodada", é atingido. O dano é só de cache e a criação automática está desligada (`ESPERA_AUTOMATICA`), o que reduz a urgência, mas não cumpre o requisito.

**Correção sugerida.** A conferência da espera precisa receber o erro: por exemplo, um parâmetro de `manifesto()` que deixa subir o `OSError` da subpasta, usado só em `conferir_espera` (:810); os outros usos seguem como estão. Com teste da espera íntegra com erro na subpasta, que fica e promove na rodada seguinte, e um mutante da guarda.

**Os testes de `Promover` que mudaram.** São cinco, lidos um a um. Em `test_espera_que_nao_confere_nao_e_promovida` e nos dois de `.marca mudou durante a conferência`, `recusada(..., sai=True)` troca só "a espera está no lugar e igual à lista" por "saiu, e a linha diz `; apagada`"; código de saída, motivo, ausência de `promovida` e de traceback e `sem_modelo` seguem exigidos. No do `isarray`, o `rmtree` do teste virou a asserção de que a espera saiu. `test_segunda_espera_da_chave_recusa` só ganhou uma asserção. Quem chama `recusada` sem `sai` continua exigindo a espera intacta. Nenhuma outra exigência se perdeu.

**Afrouxamento real: não.** Nenhuma regra, invariante ou trava sai ou enfraquece; o A1 é defeito do comportamento novo.

**Conferido por leitura e execução.** O apagar vai pelo fd da pasta das esperas, sem seguir link; nome fora do padrão, sem `registro.json` e chave só com modelo ou só com âncora ficam; `--seco` não escreve. As classes `LimpaEspera`, `Promover` e `PorProjeto`: 40 testes, OK. Tamanho: +33 −4 em `bin/forge-copia`, um comportamento. Os três specs de mutantes estão verdes no CI; nenhum cobre o A1.

**CI.** `gh pr checks 1679` no head: suíte, mutação, instalação e catraca verdes; só `bateria (espera parecer)` pendente, à espera do parecer.

- ci: dced07076f35102fde23e8419351ac94ba36ae53 verde
