### Corrigido
- O `forge-check pr`, que a catraca do CI de cada PR para a develop roda, cobra no estrito o bloco `## Achados` do parecer da branch, como o `forge-check docs --base`: a linha "- Nenhum." reprova já no PR do item, e não só na marca (CI-ITEM-ACEITA-NENHUM-NO-PARECER).
