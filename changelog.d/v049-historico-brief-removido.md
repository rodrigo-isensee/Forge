### Corrigido
- hook conformidade: o Write e o Edit que tiram ou trocam a linha brief selado (ou outra linha protegida) do Histórico do pedido recusam também pelo file_path com barra dupla, ./ ou ../ (o caminho sai normalizado antes do regex do pedido) (I-213, v049 E1.113).
