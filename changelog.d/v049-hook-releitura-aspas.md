### Corrigido
- hook conformidade: na releitura da palavra que estava entre aspas duplas, a aspa simples ou dupla (escapada) de fora das substituições vale como literal, como no bash, e deixa de esconder a substituição de comando que o bash roda (N1 do modelo hook-texto-nao-executado, ataque A2; teste test_hook_releitura_aspas) (v049 E1.1791, E1.1853).
