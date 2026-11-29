"""Aviso de locale ausente que o bash imprime no stderr (REGEX-LOCALE-ANCORA, v048 E14.75).

Na máquina sem o locale pedido, o bash escreve `<programa>: line N: warning: setlocale: LC_X: cannot change locale (...)`,
com o caminho da cópia no lugar de `<programa>` (o CI tem o locale). O teste que mede a saída de um hook tira essa
linha, e só ela: a expressão é presa ao começo da linha e ao formato inteiro do aviso, para que uma linha do hook que
só imite o meio dele continue na medida.
"""
import re

AVISO_DE_LOCALE = re.compile(r"^\S+: line \d+: warning: setlocale: LC_[A-Z_]+: cannot change locale \(.*\n?", re.M)
