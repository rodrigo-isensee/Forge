### Corrigido
- O aviso de tamanho do registro de erros (`bin/forge_erros.py`) diz os bytes lidos do arquivo, no mesmo descritor da leitura (`ler_bytes`), não o do texto recodificado, que triplicava os bytes inválidos; o arquivo apagado ou trocado depois da leitura não levanta exceção nem muda o aviso (v049 E1.2068).
