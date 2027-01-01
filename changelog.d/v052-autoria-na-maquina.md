### Corrigido
- publicação de parecer: o `forge-check parecer publicar` confere quem escreveu o parecer no registro de autoria da pasta da máquina (`~/.forge/maquina/autoria/`). Parecer já publicado segue valendo; o que foi escrito antes desta versão e ainda não foi publicado é recusado com a correção na mensagem: o papel o regrava com a ferramenta Write (v052 E900.1063)
- registro de autoria do parecer: o hook `conformidade` grava primeiro na pasta da máquina e, se ela não recebe o registro, avisa com a causa e a correção; a abertura dos arquivos não espera (v052 E900.1694)
