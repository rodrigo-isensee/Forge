### Corrigido
- **Data do release só com algarismo ASCII:** `bin/forge-changelog release` conferia a data com `\d`, que casa dígito Unicode (arábico-índico, largura total) e o gravava no `CHANGELOG.md`; agora a data aceita só `[0-9]` e para com 'Data no formato AAAA-MM-DD.' sem gravar nada (v048 E14.127, E14.134).
