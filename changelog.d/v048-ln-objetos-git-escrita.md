### Corrigido
- Hook conformidade: link (ln, ln -s, link, cp -l, cp -s, os.link, Path.hardlink_to) com origem em .git/objects/ recusa também pelo git rev-parse (direto, por variável ou curinga); o link físico deixava gravar no objeto (v048 E14.1199).
