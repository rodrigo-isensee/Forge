"""Aviso de locale ausente que o bash imprime no stderr (REGEX-LOCALE-ANCORA, v048 E14.75).

Na máquina sem o locale pedido, o bash escreve `<programa>: line N: warning: setlocale: LC_X: cannot change locale (...)`,
com o caminho da cópia no lugar de `<programa>` (o CI tem o locale). O teste que mede a saída de um hook tira essa
linha, e só ela: a expressão é presa ao começo da linha e ao formato inteiro do aviso, para que uma linha do hook que
só imite o meio dele continue na medida.

`exigir_locale` (I2312-0576): sem o locale pedido, o bash cai no C, em que o `[0-9]` não casa dígito de outra escrita, e o
teste da guarda do dígito fica verde sem provar nada. Com `CI` no ambiente (o servidor e as
duas partes do `scripts/suite-partes.py`), isso reprova; sem ele, avisa e o teste segue.
"""
import os
import re
import subprocess
import warnings


def exigir_locale(teste, nome):
    """Confere no bash que, no locale `nome`, o `[0-9]` casa o U+0663: é o que o teste da guarda do dígito supõe.
    Com o `=~`, como na guarda do script: no `==`, o globasciiranges do bash fixa o `[0-9]` no ASCII em todo locale.
    O LOCPATH vai junto porque o script sob teste o herda: ele pode esconder um locale instalado."""
    r = subprocess.run(["bash", "-c", '[[ "$1" =~ ^[0-9]$ ]]', "bash", "\u0663"], stderr=subprocess.DEVNULL,
                       env={"PATH": os.environ.get("PATH", os.defpath), "LOCPATH": os.environ.get("LOCPATH", ""), "LC_ALL": nome})
    if r.returncode == 0:
        return
    motivo = (f"locale {nome} ausente (ou nele o [0-9] do bash não casa o U+0663): a guarda do dígito fica sem prova nesta máquina. "
              f"O que fazer: veja se ele está no `locale -a`; se não, instale-o (`localedef -i {nome.partition('.')[0]} -f UTF-8 {nome}`, como "
              "root); se está, confira o LOCPATH e o bash do PATH. Com CI no ambiente (as duas partes do suite-partes.py o ligam), reprova")
    if os.environ.get("CI"):
        teste.fail(motivo)
    warnings.warn(motivo, stacklevel=2)


AVISO_DE_LOCALE = re.compile(r"^\S+: line \d+: warning: setlocale: LC_[A-Z_]+: cannot change locale \(.*\n?", re.M)
