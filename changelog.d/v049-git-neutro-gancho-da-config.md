### Corrigido
- O git que o `bin/forge-check` e os hooks chamam ignora mais programas definidos na cópia lida; a cópia com submódulo preenchido, que ele deixa de abrir, é recusada com o motivo na conferência da entrega e não é reaproveitada pelo brief (v049 E1.3619, E1.3658).
- O `forge-check docs` avisa quando há submódulo que ele não confere, e o `forge-patch` usa o mesmo git do `forge-check` e recusa a cópia com submódulo preenchido (v049 E1.3665).
- O `diff`, o `show` e o `log` entre commits, no git que o `bin/forge-check` e os hooks chamam, mostram do submódulo só a troca de commit (v049 E1.3682).
