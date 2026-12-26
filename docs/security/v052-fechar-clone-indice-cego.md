---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-clone-indice-cego
commit: cabb79f12a1389872c464e2833fb747553c637e1
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052, limpeza de clones que lê as marcas do índice (E900.195, PR 1759)

**Veredito:** aprovado, sem achado. **Afrouxamento real: não.** O diff de `bin/forge-fechar` só acrescenta um motivo para o clone ficar (`bin/forge-fechar:1015` e `:1029-1040`); nenhum motivo que já existia saiu, e nenhum caso medido que ficava na develop passa a sair.

Gatilhos: nenhum da lista da R-SEGURANCA; o parecer foi pedido pelo risco de perda de trabalho.

## Achados

## Sondas

## O que foi conferido
Sondas em repositório de brinquedo, com pasta pessoal e remoto temporários, no head e na base `47f44b173584100a0bc85d95b5a20c3dcc5e7b7f`, nas duas limpezas: a dos clones da branch do item e a dos clones antigos.

1. **Casos do levantamento.**
   - C1 a C6 (com variantes de C4, C5 e C6), C8 e C9: ficam no head, nas duas limpezas; na base, saíam nas duas.
   - C7 e C15: ficam no head e na base.
   - C16 (nome com quebra de linha, sem marca): sai, como esperado, na limpeza da branch (`test_nome_com_quebra_de_linha_sem_marca_sai`); a dos antigos usa a mesma função.
   - O clone limpo de controle saiu em todas as rodadas: a sonda não passa à toa.
2. **Falha da leitura.** Erra para o lado de guardar: o clone só é dado como limpo quando a lista chega ao fim com o comando sem erro (`bin/forge-fechar:1032` e `:1037`). Provado com o comando que falha depois de imprimir a saída (`test_indice_que_nao_se_le_fica`) e com índice ilegível.
3. **Ordem.** O índice é lido depois do `status`, como o levantamento pede. As duas limpezas passam pela mesma conferência (`preso_na_copia`) antes de apagar.
4. **Programa do clone.** A leitura passa pelo git neutro do script e não roda nada que o clone define: com programas de isca na config, nos atributos e nos ganchos do clone, nenhuma das duas limpezas acionou a isca. O controle, sem a blindagem, acionou.
5. **Aviso.** É verdadeiro nos dois motivos (marca no índice ou índice que não se lê), traz o comando de conferência e não imprime nome de arquivo do clone.

**Custo aceito, sem risco de segurança:** o clone com a marca e sem mudança, ou com sparse-checkout, também fica (C8 e C9). O custo é disco.

## CI e mutação
No head `cabb79f12a1389872c464e2833fb747553c637e1`: a suíte (10 partes), a instalação, a catraca e a mutação das specs do diff passaram. O mutante trocado no segundo envio faz o erro do `ls-files` valer como leitura completa, que é a guarda que ele declara provar. Aqui rodou só `tests/test_fechar_limpar_clone.py`: 34 testes, todos verdes.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. O que o PR declara fora do item continua fora e não piora com ele. Ferramentas: leitura do código e sondas locais; a suíte e a mutação não rodaram aqui.
