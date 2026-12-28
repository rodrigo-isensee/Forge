### Corrigido
- forge-check pr (e --previo): a conferência do head deixa de comparar, uma a uma, as entregas conferidas que já estão na base quando o diff da branch, sozinho, já as recusa; o veredito, as mensagens e o código de saída não mudam. Num pedido com 688 entregas conferidas, a chamada caiu de 83 mil para 1,1 mil subprocessos (BRIEF-GERAR-E-PREVIO-LENTOS, v049 E1.4133).
