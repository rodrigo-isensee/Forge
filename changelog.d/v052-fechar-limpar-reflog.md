### Corrigido
- `forge-fechar --limpar`: o clone fica quando há commit que só o reflog dele guarda (desfeito, emendado, de antes de um rebase) ou quando a pasta de trabalho dele aponta para outro lugar, como no `forge-copia limpar`; na dúvida ou com o git falhando, também fica. O motivo sai na tela, com o comando de leitura que o mostra (v052 E900.651).
