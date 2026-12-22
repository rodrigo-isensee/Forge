---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-selar-diz-certo
commit: 3f64137bfeb77d7f5f0741ac00e643b3d035c2f5
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-22
---
# Review: v049-copia-selar-diz-certo (PR 1664, E1.3394)

## Parecer
Aprovado, sem achado. Li o diff inteiro de `de2284e29` a `3f64137bf`.

### Perguntas do brief
- **Fecha o A2 do review do PR 1658: sim.** Com o modelo, a âncora ou a `.novo` da chave no lugar, a prévia diz `recusaria` com o motivo da execução. `test_seco_preve_o_que_ja_existe` compara as duas saídas em 12 casos.
- **Fecha o A3: sim.** `marcar_uso` roda só depois de `promover` devolver None, com a âncora já valendo, e transforma o `OSError` em aviso. A linha segue `promovida`, com código 0. Os testes cobrem a gravação que falha e a marca antiga que não sai.
- **A prévia usa a mesma regra da execução: sim, para o modelo e a âncora.** `ocupada` é a única conferência, chamada por `prever` e por `promover`. A `.novo` é a exceção: a execução a recusa pelo `O_EXCL` do `gravar`, que a prévia não pode usar sem escrever. A prévia faz `lstat` e sobe o mesmo erro; o teste compara o texto das duas, então uma divergência fica vermelha. Aceito.
- **O verbo `recusaria` na prévia: aceitável.** É o par de `promoveria`, já definido no PR 1653 e descrito no cabeçalho do script. `recusada` afirmaria algo que não aconteceu. O que precisava ser igual é o motivo, e é.
- **O limite das duas esperas da mesma chave: está no corpo do PR**, em "O que não foi verificado": a prévia diz `promoveria` para as duas e a execução recusa a segunda.

### Outros pontos lidos
- **Pasta que falta.** `abrir_se_ha` tolera só `FileNotFoundError`; link segue recusado, com código 1. A execução não diverge na pasta de estado ausente, porque `travar` a cria antes.
- **`ha` sem fd.** O `lstat` com `dir_fd=None` olharia a pasta corrente; a guarda evita isso e tem teste.
- **Não afrouxa.** Nenhuma guarda saiu e nenhuma recusa anterior à âncora virou promoção.

### Checklist
- **Tamanho (H1).** 57 + 15 = 72 linhas em `bin/`, abaixo do teto de 150.
- **Testes.** À mão, só as classes `Promover` e `Selar`: 61 testes, OK.
- **Mutantes.** Não rodei a mutação à mão. Os três jobs `mutação (specs do diff)` do CI estão verdes, incluída a spec antiga realinhada. Li o resultado dos jobs, não o log deles.
- **Commits.** O teste vermelho vem antes do conserto, e o fragmento do changelog cobre a mudança.

- ci: 3f64137bfeb77d7f5f0741ac00e643b3d035c2f5 verde
Do `gh pr checks 1664`: tudo concluído e verde; só `bateria (espera parecer)` está pendente, à espera dos pareceres.
