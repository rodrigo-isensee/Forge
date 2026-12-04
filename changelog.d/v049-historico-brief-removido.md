### Corrigido
- hook conformidade: o Write e o Edit que tiram ou trocam a linha brief selado (ou outra linha protegida) do Histórico do pedido recusam também pelo file_path com barra dupla, ./, ../, relativo à pasta do hook ou por link simbólico de arquivo ou de pasta (o regex do pedido lê o caminho real, como a guarda irmã do acréscimo da linha à mão) (I-213, v049 E1.113).
