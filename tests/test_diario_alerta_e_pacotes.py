"""v052 E900.1094 (cartão SIMPLIFICA-CI): o aviso do diario.yml continua na issue que o próprio fluxo abriu, e a instalação de
pacotes lê só as fontes do Ubuntu, como a do ci.yml. O `run` de cada passo é extraído do yml e executado com comandos falsos."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FLUXOS = RAIZ / ".github" / "workflows"
TITULO = "CI diário quebrou na develop"

# gh falso: aplica os filtros de `issue list` como o gh (`--app x` é o autor `app/x`, nome exato) e grava cada chamada
GH_FALSO = """import json, os, sys
args = sys.argv[1:]
with open(os.environ["LOG"], "a", encoding="utf-8") as f:
    f.write(json.dumps(args) + "\\n")
if args[:2] == ["issue", "list"]:
    op = dict(zip(args[2::2], args[3::2]))
    achadas = [i for i in json.loads(os.environ["ISSUES"])
               if op["--state"] in ("all", i["state"]) and op["--search"] == '"%s" in:title' % i["title"]
               and ("--app" not in op or i["author"] == "app/" + op["--app"])]
    assert op["--jq"] == ".[0].number // empty" and op["--json"] == "number"
    print(achadas[0]["number"] if achadas else "", end="")
"""
# apt-get falso: grava os argumentos; o update que lê as fontes de terceiros falha como o servidor externo fora do ar
APT_FALSO = """#!/bin/sh
echo "$*" >> "$LOG"
case " $* " in
  *" update "*) case " $* " in *" Dir::Etc::sourceparts=/dev/null "*) exit "${UPDATE_RC:-0}" ;; *) exit 100 ;; esac ;;
esac
exit 0
"""


def passo(arquivo, nome):
    """O `run` do primeiro passo cujo nome começa por `nome`, sem o recuo do YAML."""
    resto = (FLUXOS / arquivo).read_text(encoding="utf-8").split(f"      - name: {nome}", 1)[1]
    linhas = []
    for linha in resto.split("        run: |\n", 1)[1].splitlines():
        if linha.strip() and not linha.startswith("          "):
            break
        linhas.append(linha[10:])
    return "\n".join(linhas) + "\n"


class Base(unittest.TestCase):
    def roda(self, script, falsos, ambiente):
        """Roda o script como o GitHub (`-e -o pipefail`), em ambiente limpo; devolve o resultado e as linhas do log."""
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        (tmp / "falsos").mkdir()
        for nome, texto in falsos.items():
            (tmp / "falsos" / nome).write_text(texto, encoding="utf-8")
            (tmp / "falsos" / nome).chmod(0o755)
        env = {"PATH": f"{tmp / 'falsos'}:/usr/bin:/bin", "HOME": str(tmp), "LOG": str(tmp / "log"), **ambiente}
        r = subprocess.run([shutil.which("bash"), "--noprofile", "--norc", "-e", "-o", "pipefail", "-c", script], cwd=tmp,
                           env=env, capture_output=True, text=True, timeout=30)
        log = tmp / "log"
        return r, log.read_text(encoding="utf-8").splitlines() if log.exists() else []


class AlertaNaIssueDoProprioFluxo(Base):
    def chamadas(self, *issues):
        """As chamadas de escrita do passo do aviso, dado o que está no repositório: (número, autor, estado)."""
        lista = [{"number": n, "author": autor, "state": estado, "title": TITULO} for n, autor, estado in issues]
        gh = f"#!{sys.executable} -I\n{GH_FALSO}"
        r, log = self.roda(passo("diario.yml", "Abre a issue"), {"gh": gh}, {
            "ISSUES": json.dumps(lista), "GH_TOKEN": "x", "REPO": "o/r", "RUN_URL": "u", "SUITE": "failure",
            "INSTALACAO": "success", "MUTANTES": "success"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        linhas = [json.loads(linha) for linha in log]
        self.assertEqual(linhas[0][:2], ["issue", "list"])
        return [c[1:3] for c in linhas[1:]]

    def test_issue_de_outro_autor_nao_recebe_o_aviso(self):
        self.assertEqual(self.chamadas((9, "pessoa", "open")), [["create", "--repo"]])
        self.assertEqual(self.chamadas((9, "app/outro", "open")), [["create", "--repo"]])

    def test_entre_as_abertas_escolhe_a_do_proprio_fluxo(self):
        self.assertEqual(self.chamadas((9, "pessoa", "open"), (7, "app/github-actions", "open")), [["comment", "7"]])

    def test_a_do_proprio_fluxo_ja_fechada_abre_outra(self):
        self.assertEqual(self.chamadas((7, "app/github-actions", "closed")), [["create", "--repo"]])


class PacotesSoDoUbuntu(Base):
    def instala(self, **ambiente):
        """Só o trecho do apt: as conferências do env que vêm depois dependem dos pacotes de verdade."""
        script = passo("diario.yml", "env com -a").split("alvo=", 1)[0]
        return self.roda(script, {"sudo": '#!/bin/sh\nexec "$@"\n', "apt-get": APT_FALSO}, ambiente)

    def test_servidor_externo_fora_do_ar_nao_derruba_a_instalacao(self):
        r, log = self.instala()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(log[1:], ["install -y --no-install-recommends rust-coreutils gnu-coreutils"])

    def test_falha_nas_fontes_do_ubuntu_reprova_o_passo(self):
        r, log = self.instala(UPDATE_RC="100")
        self.assertEqual((r.returncode, len(log)), (100, 1), r.stdout + r.stderr)

    def test_os_comandos_do_apt_sao_os_mesmos_do_ci(self):
        def apt(arquivo):
            return [linha for linha in passo(arquivo, "env com -a").splitlines() if linha.startswith("sudo apt-get ")]
        self.assertEqual(len(apt("ci.yml")), 2)
        self.assertEqual(apt("diario.yml"), apt("ci.yml"))


if __name__ == "__main__":
    unittest.main()
