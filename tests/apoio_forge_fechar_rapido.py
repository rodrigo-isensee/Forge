"""Apoio dos testes do forge-fechar para gastar menos tempo fora do programa testado (S-SUITE-RAPIDA). Não é módulo de teste.

Modelo de repositório: o `remoto.git` e o `proj` de partida são montados uma vez por processo e copiados para cada teste. O modelo fica numa
pasta própria, que nenhum teste recebe: quem lê e escreve é sempre a cópia, com o `origin` dela apontando para o remoto dela. O teste
que troca o que monta o repositório (ambiente, config global, `git` ou o método `git` dele) ganha outro modelo (`_retrato`).
Falsos: o `#!/usr/bin/env bash` de um `gh`, `git` ou `forge-check` falso gasta um `env` e uma busca no PATH em cada chamada; com o caminho do
bash na primeira linha, o mesmo texto roda direto.
"""
import atexit
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import sem_manutencao  # noqa: E402

ENV_BASH = "#!/usr/bin/env bash\n"
BASH = shutil.which("bash")
_modelos = {}  # (chave, montar, retrato do teste) -> pasta do modelo pronto


def bash_direto(texto):
    """O mesmo script com o bash chamado direto; texto que não começa por `#!/usr/bin/env bash` volta igual."""
    if not texto.startswith(ENV_BASH):
        return texto
    return f"#!{BASH}\n{texto[len(ENV_BASH):]}"


def _retrato(teste):
    """O que o `teste` tem que muda o repositório de partida: o ambiente, a config global que ele aponta, o `git` que o PATH dele acha e o
    método `git` dele. A pasta de cada teste sai do texto, senão nenhum modelo seria reaproveitado."""
    raiz = str(teste.tmp)
    env = teste.env
    ambiente = tuple(sorted((nome, valor.replace(raiz, "<tmp>")) for nome, valor in env.items()))
    arquivos = (env.get("GIT_CONFIG_GLOBAL"), shutil.which("git", path=env.get("PATH")))
    caminhos = [Path(a or "") for a in arquivos]  # sem o arquivo (variável ausente, git fora do PATH) fica a pasta atual, que não se lê
    conteudos = tuple(c.read_bytes() if c.is_file() else None for c in caminhos)
    metodo = getattr(teste, "git", None)
    return ambiente, conteudos, getattr(metodo, "__func__", metodo)


def copiar_modelo(chave, teste, montar):
    """Põe em `teste.remoto` e `teste.proj` uma cópia do modelo de `chave`; o que havia ali sai.

    `montar(teste)` cria o modelo em `teste.remoto` e `teste.proj`, que nessa hora apontam para a pasta do modelo, e roda uma vez por
    processo para cada `chave`, `montar` e `_retrato` do teste; se falha, nada fica guardado. O que `montar` usa e o retrato não vê (outro
    método do teste, uma constante do módulo) vai na `chave`. O `origin` do modelo tem de ser o remoto dele, para a cópia apontar para o
    dela."""
    remoto, proj = teste.remoto, teste.proj
    marca = (chave, montar, _retrato(teste))
    if marca not in _modelos:
        pasta = Path(tempfile.mkdtemp(prefix="fechar-modelo-"))
        atexit.register(shutil.rmtree, pasta, ignore_errors=True)
        teste.remoto, teste.proj = pasta / "remoto.git", pasta / "proj"
        try:
            montar(teste)
        finally:
            teste.remoto, teste.proj = remoto, proj
        _modelos[marca] = pasta
    modelo = _modelos[marca]
    for nome, destino in (("remoto.git", remoto), ("proj", proj)):
        shutil.rmtree(destino, ignore_errors=True)
        shutil.copytree(modelo / nome, destino, symlinks=True)
    config = proj / ".git" / "config"
    texto, velho = config.read_text(encoding="utf-8"), str(modelo / "remoto.git")
    if velho not in texto:
        raise AssertionError(f"o modelo {chave!r} não tem o remoto dele no config: a cópia ficaria ligada a outro repositório")
    config.write_text(texto.replace(velho, str(remoto)), encoding="utf-8")
    # o índice copiado guarda o inode dos arquivos do modelo: sem reler, um `git diff-files` veria todos mudados
    subprocess.run(["git", "-C", str(proj), "update-index", "-q", "--refresh"], env=sem_manutencao(teste.env), capture_output=True, check=True)
