"""Remoto local dos testes que rodam `forge-check brief gerar --branch` (v049 E1.3263).

Com `--branch`, o `brief gerar` confere o `origin/<base>` local com o `<base>` do remoto (`git ls-remote`,
BRIEF-BASE-ATUAL-CONFERIDO) e recusa quando diferem. Contra o origin real, o teste fica vermelho sempre que a develop
anda durante o CI (o checkout não refaz o fetch). `repo_com_remoto` monta um repositório do teste com um remoto bare do
próprio teste, com a develop e a main em dia no clone: o `brief gerar` roda nele (`cwd` e `--raiz`), nunca no RAIZ."""
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import remoto_sem_manutencao, sem_git_herdado  # noqa: E402

BASES = ("develop", "main")


def _git(*args, cwd):
    subprocess.run(["git", "-C", str(cwd), *args], cwd=cwd, check=True, capture_output=True, text=True, timeout=60,
                   env=sem_git_herdado(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull))


def repo_com_remoto(pasta):
    """`<pasta>/repo`, na develop, com o `origin` em `<pasta>/remoto.git` e as `BASES` iguais nos dois lados (um commit vazio)."""
    pasta = Path(pasta)
    repo, remoto = pasta / "repo", pasta / "remoto.git"
    _git("init", "-q", "--bare", str(remoto), cwd=pasta)
    remoto_sem_manutencao(remoto)
    _git("init", "-q", "-b", BASES[0], str(repo), cwd=pasta)
    for chave, valor in (("user.email", "t@example.com"), ("user.name", "Teste")):
        _git("config", chave, valor, cwd=repo)
    _git("commit", "-q", "--allow-empty", "-m", "base", cwd=repo)
    _git("branch", BASES[1], cwd=repo)
    _git("remote", "add", "origin", str(remoto), cwd=repo)
    _git("push", "-q", "origin", *BASES, cwd=repo)
    _git("fetch", "-q", "origin", cwd=repo)
    return repo
