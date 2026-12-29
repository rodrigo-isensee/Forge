"""Carga de uma ferramenta (`bin/forge-check` ou um `.py`) pelo caminho, sem o `load_module()` do carregador, obsoleto e marcado para
sair no Python 3.15 (TESTES-LOAD-MODULE-315, v052 E900.803). O registro em `sys.modules` fica como ele o deixava."""
import importlib.util
import sys
from importlib.machinery import SourceFileLoader


def carregar(nome, caminho):
    """Registra e executa o módulo; nome já registrado reexecuta no mesmo objeto; na falha, sai do registro só o módulo novo."""
    novo = importlib.util.module_from_spec(importlib.util.spec_from_loader(nome, SourceFileLoader(nome, str(caminho))))
    modulo = sys.modules.setdefault(nome, novo)
    vars(modulo).update(vars(novo))
    try:
        novo.__loader__.exec_module(modulo)
    except BaseException:
        if modulo is novo:
            sys.modules.pop(nome, None)
        raise
    return sys.modules[nome]
