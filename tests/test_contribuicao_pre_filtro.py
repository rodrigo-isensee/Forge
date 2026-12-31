"""ENVIO-SO-AFETADOS (v052 E900.1454): o verificar-contribuicao.sh filtra as linhas com um grep só antes do laço. O oráculo é o
próprio script sem o filtro (o laço lendo todas as linhas, como era): saída, erro e código iguais. O ganho se mede contando as
chamadas do grep, sem relógio; erro do filtro recusa o envio."""
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_manutencao  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
COBRE = ("scripts/verificar-contribuicao.sh",)
SCRIPT = (RAIZ / "scripts/verificar-contribuicao.sh").read_text(encoding="utf-8")
LACO = 'done <<<"$candidatas"'
AMBIENTE = sem_manutencao({k: v for k, v in os.environ.items() if not k.startswith("GIT_")})
AMBIENTE.update(GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_SYSTEM="/dev/null")
# valores montados em pedaços para a varredura do próprio Forge não achar este arquivo
TOKEN = ("ghp" + "_" + "Ab3" * 8).encode()
CASA = ("/home/" + "fulano/x").encode()
SEGREDOS = [TOKEN, b"sk" + b"-" + b"a" * 24, b"github" + b"_pat_" + b"c" * 24, b"AKIA" + b"D" * 16,
            b"-----" + b"BEGIN RSA PRIVATE KEY", b"pass" + b"word=hunter22", CASA]


class PreFiltro(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="forge-pre-filtro-"))
        self.addCleanup(shutil.rmtree, self.tmp)
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        self.git("init", "-q", "-b", "trabalho")
        self.git("commit", "-q", "--allow-empty", "-m", "base")
        self.base = self.git("rev-parse", "HEAD")

    def git(self, *args):
        comando = ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args]
        return subprocess.run(comando, cwd=self.repo, env=AMBIENTE, check=True, capture_output=True, text=True).stdout.strip()

    def commit(self, arquivos):
        self.git("reset", "-q", "--hard", self.base)
        for nome, dados in arquivos.items():
            (self.repo / nome).write_bytes(dados)
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", "muda")

    def rodar(self, script=SCRIPT, prefixo="", **extra):
        comando = prefixo + 'exec bash --noprofile --norc -c "$1" segredo "$2"'
        r = subprocess.run(["bash", "-c", comando, "-", script, self.base], cwd=self.repo, env=dict(AMBIENTE, **extra),
                           capture_output=True, timeout=300)
        return r.returncode, r.stdout, r.stderr

    def grep_falso(self, corpo):
        pasta = self.tmp / "bin"
        pasta.mkdir(exist_ok=True)
        real = shlex.quote(shutil.which("grep"))
        (pasta / "grep").write_text(f"#!/bin/sh\n{corpo}\nexec {real} \"$@\"\n")
        (pasta / "grep").chmod(0o755)
        return f"{pasta}{os.pathsep}{AMBIENTE['PATH']}"

    def test_mesmo_resultado_que_o_laco_sobre_todas_as_linhas(self):
        self.assertEqual(SCRIPT.count(LACO), 1)
        sem_filtro = SCRIPT.replace(LACO, 'done <<<"$linhas"')
        todos = b"".join(s + b"\n" for s in SEGREDOS)
        casos = {
            "cada padrão": ({"a.md": todos}, 1),
            "primeira e última linha, sem quebra no fim": ({"a.md": TOKEN + b"\nok\nok\n" + CASA}, 1),
            "tabulação": ({"a.md": b"\t\t" + TOKEN + b"\t\n\tpass" + b"word=ab\t\n"}, 1),
            "caractere inválido": ({"a.md": b"\xc3 " + TOKEN + b"\n\xff\xfe\n" + CASA + b" \xc3\n\xe2\x82\n" + TOKEN + b"\n"}, 1),
            "byte nulo": ({"a.md": b"\0" + TOKEN[:5] + b"\0" + TOKEN[5:] + b"\nx\0\n" + CASA + b"\0\n"}, 1),
            "linha enorme": ({"a.md": b"x " * 200_000 + TOKEN + b"\n" + b"y" * 300_000 + b"\n"}, 1),
            "nome com espaço, tab e segredo no nome": ({"com espaço.md": TOKEN, "t\tb.md": CASA, TOKEN.decode(): b"limpo\n"}, 1),
            "exceção, runner e .env": ({"a.md": TOKEN + b" forge:exemplo\ncd /home/" + b"runner/w\n", ".env": b"X=1\n"}, 1),
            "delta limpo": ({"a.md": b"nada\n" * 30}, 0),
            "delta vazio": ({}, 0),
        }
        for rotulo, (arquivos, codigo) in casos.items():
            for local in ("C", "C.UTF-8"):
                with self.subTest(rotulo, local=local):
                    self.commit(arquivos)
                    novo = self.rodar(LC_ALL=local)
                    self.assertEqual(novo, self.rodar(sem_filtro, LC_ALL=local))
                    self.assertEqual(novo[0], codigo, novo)
                    self.assertNotIn(TOKEN, novo[1] + novo[2], "o valor não pode sair")

    def test_milhares_de_linhas_limpas_gastam_um_grep_so(self):
        registro = self.tmp / "chamadas"
        caminho = self.grep_falso(f"echo x >> {shlex.quote(str(registro))}")
        self.commit({"a.md": b"linha comum\n" * 3000})
        codigo, saida, erro = self.rodar(PATH=caminho)
        self.assertEqual(codigo, 0, saida + erro)
        self.assertEqual(len(registro.read_text().split()), 1)

    def test_erro_do_grep_do_filtro_recusa(self):
        self.commit({"a.md": b"nada\n"})
        for saida_do_grep in ("2", "137"):
            with self.subTest(saida_do_grep):
                codigo, saida, erro = self.rodar(PATH=self.grep_falso(f'[ "$1" != -aE ] || exit {saida_do_grep}'))
                self.assertEqual(codigo, 2, saida + erro)
                self.assertNotIn(b"ok:", saida)

    def test_entrada_do_filtro_que_nao_abre_recusa(self):  # o here-string grande vai para arquivo; falhar sai com 1, como "nada"
        self.commit({"a.md": b"linha comum\n" * 20_000 + TOKEN + b"\n"})
        codigo, saida, erro = self.rodar(prefixo='trap "" XFSZ; ulimit -f 0; ')
        self.assertNotEqual(codigo, 0, saida + erro)
        self.assertNotIn(b"ok:", saida)


if __name__ == "__main__":
    unittest.main()
