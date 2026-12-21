"""COPIA-APAGA-AO-ENVIAR, M14 do A14 (corte P5a, v049 E1.3217): no `varrer --apagar --entregues`, a branch de um autor de `autores`
do agentes.json (H2-AUTOR-FICA-ATE-O-MERGE) dentro do prazo e sem lápide segura a cópia; `autores` fora da forma segura; com lápide
ou fora do prazo, a cópia sai. O varrer do fechar (sem --entregues) não lê `autores`. O origin é um remoto nu local, o principal fica
fora da pasta das cópias, o gh é um falso que não pode rodar, sem SANDBOX_RUNTIME nem token herdado e com HOME e XDG_STATE_HOME
temporários (AR-4)."""
import datetime
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from importlib.machinery import SourceFileLoader
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import remoto_sem_manutencao, sem_manutencao  # noqa: E402

BIN = Path(__file__).resolve().parent.parent / "bin" / "forge-copia"
QUEM = ("-c", "user.name=t", "-c", "user.email=t@t")
ID, OUTRO = "a" + "1" * 16, "a" + "2" * 16
FORA_DO_PRAZO = 200 * 3600  # passa do expiracao_horas padrão (2 h)
ENTREGUES = ["varrer", "--apagar", "--entregues"]


def estado(autores, lapides=None):
    return {"agentes": [], "lapides": lapides or [], "autores": autores}


def autor(aid=ID, branch="melhoria/x", atras=60):
    return {"id": aid, "desde": time.time() - atras, "escrita": [branch]}


class Autores(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        fora = Path(t.name).resolve()
        self.home = fora / "home"
        self.wt = self.home / ".forge-contrib" / "wt"
        self.wt.mkdir(parents=True)
        base = {k: v for k, v in os.environ.items() if k not in ("SANDBOX_RUNTIME", "GH_TOKEN", "GITHUB_TOKEN")}
        self.env = sem_manutencao({**base, "HOME": str(self.home), "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
                                   "XDG_STATE_HOME": str(fora / "estado")})
        falsos = fora / "falsos"
        falsos.mkdir()
        self.gh_rodou = fora / "gh-rodou"
        (falsos / "gh").write_text(f'#!/bin/sh\ntouch "{self.gh_rodou}"\nexit 1\n')  # o --entregues não roda o gh
        (falsos / "gh").chmod(0o755)
        self.env["PATH"] = f"{falsos}:{self.env['PATH']}"
        semente = fora / "semente"
        self.git(fora, "init", "-q", "-b", "develop", str(semente))
        self.git(semente, *QUEM, "commit", "-q", "--allow-empty", "-m", "i")
        remoto = fora / "remoto.git"
        self.git(fora, "clone", "-q", "--bare", str(semente), str(remoto))
        remoto_sem_manutencao(remoto)
        self.principal = fora / "principal"  # fora da pasta das cópias e do allowWrite (A5b)
        self.git(fora, "clone", "-q", str(remoto), str(self.principal))

    def git(self, cwd, *a):
        return subprocess.run(["git", *a], cwd=cwd, env=self.env, capture_output=True, text=True, check=True)

    def copia(self, *a):
        """O forge-copia com o protocolo file a mais, só neste teste (A5): o origin daqui é um remoto nu local."""
        carga = ("import sys\nfrom importlib.machinery import SourceFileLoader\n"
                 f"m = SourceFileLoader('forge_copia', {str(BIN)!r}).load_module()\n"
                 "m.PROTOCOLOS += ':file'\nsys.exit(m.main(sys.argv[1:]))")
        return subprocess.run([sys.executable, "-I", "-c", carga, *a], cwd=self.principal, env=self.env,
                              capture_output=True, text=True)

    def entregue(self, nome="c1", branch="melhoria/x"):
        """Uma cópia com um commit enviado à branch dela no origin e a linha dela na fila .soltar.jsonl."""
        d = self.wt / nome
        r = self.copia("clone", str(d), "--branch", branch, "--origem", str(self.principal))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.git(d, *QUEM, "commit", "-q", "--allow-empty", "-m", nome)
        self.git(d, "push", "-q", "origin", f"HEAD:refs/heads/{branch}")
        st = os.lstat(d)
        linha = {"v": 1, "quando": datetime.datetime.now(datetime.timezone.utc).isoformat(), "nome": nome, "etapa": "E1.1",
                 "head": self.git(d, "rev-parse", "HEAD").stdout.strip(), "dev": st.st_dev, "ino": st.st_ino}
        with open(self.wt / ".soltar.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(linha) + "\n")
        return d

    def gravar(self, dados):
        run = self.principal / ".forge" / "run"
        run.mkdir(parents=True, exist_ok=True)
        (run / "agentes.json").write_text(dados if isinstance(dados, str) else json.dumps(dados))

    def soltar(self):
        r = self.copia(*ENTREGUES)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertFalse(self.gh_rodou.exists(), "o --entregues rodou o gh")
        return r.stdout

    def assertFica(self, d):
        self.assertIn(f"fica {d.name!r}: agente vigente", self.soltar())
        self.assertTrue(d.exists())

    def assertSai(self, d):
        self.assertIn(f"apagada {d.name!r}: entregue", self.soltar())
        self.assertFalse(d.exists())

    def test_a_autor_no_prazo_sem_lapide_segura(self):
        d = self.entregue()
        self.gravar(estado([autor()]))
        self.assertFica(d)

    def test_b_autor_com_lapide_sai(self):
        d = self.entregue()
        self.gravar(estado([autor()], lapides=[{"id": ID, "desde": time.time(), "branches": ["melhoria/x"]}]))
        self.assertSai(d)

    def test_c_autor_fora_do_prazo_sai(self):
        d = self.entregue()
        self.gravar(estado([autor(atras=FORA_DO_PRAZO)]))
        self.assertSai(d)

    def test_d_autores_fora_da_forma_segura(self):
        d = self.entregue()
        casos = {"ilegível": "{", "objeto no lugar da lista": estado({"id": ID}), "objeto vazio": estado({}),
                 "lista no lugar do objeto": estado([[ID, time.time(), ["melhoria/x"]]]),
                 "id inválido": estado([autor(aid="x1", atras=FORA_DO_PRAZO)]),
                 "desde não numérico": estado([{**autor(), "desde": "agora"}]),
                 "escrita que não é lista": estado([{**autor(), "escrita": "melhoria/x"}])}
        for caso, dados in casos.items():
            with self.subTest(caso=caso):
                self.gravar(dados)
                self.assertFica(d)

    def test_e_autor_de_outra_branch_nao_segura(self):
        d = self.entregue()
        self.gravar(estado([autor(OUTRO, "melhoria/outra")]))
        self.assertSai(d)

    def test_sem_autores_sai(self):
        d = self.entregue()
        self.gravar({"agentes": []})
        self.assertSai(d)

    def no_processo(self, argv, **trocas):
        """Roda o forge-copia no processo, com o ambiente do teste só (AR-4) e as funções de `trocas` no lugar; (rc, saída)."""
        mod = SourceFileLoader("forge_copia_autores", str(BIN)).load_module()
        mod.PROTOCOLOS += ":file"
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.principal)
        saida = []
        with mock.patch.dict(os.environ, self.env, clear=True), \
                mock.patch("builtins.print", lambda *a, **_: saida.append(" ".join(map(str, a)))), \
                mock.patch.multiple(mod, travar=lambda: 0, **trocas):
            rc = mod.main(argv)
        return rc, "\n".join(saida)

    def test_autor_gravado_depois_da_primeira_leitura_segura(self):
        """A9: a releitura do agentes.json antes do rename também lê `autores`."""
        d = self.entregue()
        self.gravar(estado([autor()]))
        original = SourceFileLoader("forge_copia_autores_real", str(BIN)).load_module().branches_vigentes
        leituras = []

        def vigentes(topo, autores=False):
            leituras.append(autores)
            return set() if len(leituras) == 1 else original(topo, autores=autores)
        rc, saida = self.no_processo(ENTREGUES, branches_vigentes=vigentes)
        self.assertEqual(rc, 0)
        self.assertIn("fica 'c1': agente vigente", saida)
        self.assertTrue(d.exists())

    def vistas(self, argv, **trocas):
        """As branches que seguram, como o varrer as passa a cada entrada (sem conferir nem apagar nada)."""
        vistas = []

        def conferir(_caminho, dados, *_a, **_k):
            vistas.append(dados[4])
            return "só a leitura", None
        rc, _ = self.no_processo(argv, conferir_entrada=conferir, **trocas)
        self.assertEqual(rc, 0)
        return vistas

    def test_f_varrer_sem_entregues_nao_le_autores(self):
        """O varrer do fechar (--seco, --apagar, --enviadas) decide pelas branches dos agentes, sem as de `autores`."""
        self.entregue()
        self.gravar(estado([autor()]))
        self.assertEqual(self.vistas(["varrer", "--seco"]), [set(), set()])  # a cópia e a fila .soltar.jsonl
        self.assertEqual(self.vistas(ENTREGUES, fora_do_sandbox=lambda *_: None, ramos_vivos=lambda *_: {"x"}), [{"melhoria/x"}])
        self.gravar(estado("ilegível"))  # nem a forma de `autores` segura o fechar
        self.assertEqual(self.vistas(["varrer", "--seco"]), [set(), set()])


if __name__ == "__main__":
    unittest.main()
