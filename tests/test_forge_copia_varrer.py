"""bin/forge-copia varrer --seco (COPIA-VARRER-SECO, v049 E1.800): lista cada entrada de wt/ com `sairia` ou `fica` e o motivo,
sem apagar nem renomear nada; barra A3, A4, A7, A8 e A10 do desenho docs/arquitetura/limpeza-clones-velhos.md antes de rodar
qualquer git que leia a árvore ou o remoto da cópia. O gh é o falso de test_forge_copia (sem rede, R-CUSTO)."""
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_forge_copia  # noqa: E402
from test_forge_copia import GH_ESTADOS, Base  # noqa: E402


class Varrer(Base):
    def setUp(self):
        super().setUp()
        fal = self.home.parent / "falsos"
        fal.mkdir()
        (fal / "gh").write_text(GH_ESTADOS)
        (fal / "gh").chmod(0o755)
        (self.home.parent / "estados").write_text("CLOSED false\n")
        self.env.update(PATH=f"{fal}:{os.environ['PATH']}", GH_ESTADOS=str(self.home.parent / "estados"),
                        GH_FALHA=str(self.home.parent / "gh-falha"), GH_MESCLADOS=str(self.home.parent / "mesclados"))
        self.wt = self.pasta / "wt"
        self.marca = self.home.parent / "pwned"  # o comando da config hostil a criaria se rodasse
        self.estados, self.mesclados = self.home.parent / "estados", self.home.parent / "mesclados"  # os do Limpar.mesclado

    def novo(self, nome, branch="melhoria/x"):
        d = self.wt / nome
        self.assertEqual(self.copia("clone", str(d), "--branch", branch, "--origem", str(self.origem)).returncode, 0)
        return d

    def retrato(self):
        """Cada caminho de wt/, da pasta de fora e do .git da origem com inode, tamanho e mtime: apagar, renomear ou reescrever muda."""
        r = set()
        for topo in (self.wt, self.fora, self.origem / ".git"):
            for pasta, subs, arqs in os.walk(topo):
                for n in subs + arqs:
                    st = os.lstat(os.path.join(pasta, n))
                    r.add((os.path.join(pasta, n), st.st_ino, st.st_size, st.st_mtime_ns))
        self.assertGreater(len(r), 10)
        return r

    def varrer(self):
        """Roda o varrer --seco e devolve {nome: linha}; a árvore fica igual e nada da config hostil roda."""
        antes = self.retrato()
        r = self.copia("varrer", "--seco")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.retrato(), antes)
        self.assertFalse(self.marca.exists())
        self.assertIn("nada apagado", r.stdout)
        linhas = r.stdout.splitlines()
        achadas = {n: [lin for lin in linhas if lin.startswith((f"fica {n!r}: ", f"sairia {n!r}: "))] for n in os.listdir(self.wt)}
        self.assertEqual([n for n, ls in achadas.items() if len(ls) != 1], [])  # uma linha, e só uma, por entrada de wt/
        self.assertEqual(len(linhas), len(achadas) + 1)
        return {n: ls[0] for n, ls in achadas.items()}

    def assertFica(self, linhas, nome, motivo):
        self.assertTrue(linhas[nome].startswith("fica "), linhas[nome])
        self.assertIn(motivo, linhas[nome])

    def test_lista_sairia_e_fica_e_nada_muda(self):
        self.novo("c1")
        (self.novo("c2") / "novo").write_text("x\n")
        linhas = self.varrer()
        self.assertEqual(linhas["c1"], "sairia 'c1': o item de 'melhoria/x' acabou; limpa e com tudo na origem")
        self.assertFica(linhas, "c2", "mudança ou arquivo novo")

    def test_a3_outro_repositorio_fica_sem_rodar_o_gh(self):
        self.git(self.novo("alheio"), "remote", "set-url", "origin", str(self.fora / "outro.git"))
        outro = self.fora / "outro"
        self.git(self.fora, "init", "-q", "-b", "develop", str(outro))
        self.git(outro, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "o")
        self.git(outro, "remote", "add", "origin", str(self.origem))  # o mesmo origin: só o commondir a separa
        self.git(outro, "worktree", "add", "-q", "-b", "melhoria/o", str(self.wt / "w-outro"))
        (self.home.parent / "gh-falha").write_text("")  # com o gh falhando, só a condição 2 diz "outro repositório"
        linhas = self.varrer()
        self.assertFica(linhas, "alheio", "outro repositório")
        self.assertFica(linhas, "w-outro", "commondir de outro projeto")

    def test_a4_link_nunca_e_seguido(self):
        alvo = self.fora / "importante"
        self.assertEqual(self.copia("clone", str(self.pasta / "fonte"), "--branch", "melhoria/x", "--origem", str(self.origem)).returncode, 0)
        os.rename(self.pasta / "fonte", alvo)
        self.wt.mkdir()
        (self.wt / "x").symlink_to(alvo)
        g = self.wt / "y"
        g.mkdir()
        (g / ".git").symlink_to(alvo / ".git")
        (self.wt / "solto").write_text("x\n")
        linhas = self.varrer()
        for nome in ("x", "y"):
            self.assertFica(linhas, nome, "link simbólico")
        self.assertFica(linhas, "solto", "sem .git")

    def test_a7_config_fora_da_lista_fica_antes_de_qualquer_git(self):
        hostis = {"core.fsmonitor": f"touch {self.marca}", "filter.f.clean": f"touch {self.marca}", "core.sshCommand": "x",
                  "url.ext::sh.insteadOf": "x", "include.path": "../x", "credential.helper": f"!touch {self.marca}",
                  "uploadpack.packObjectsHook": "x", "core.hooksPath": "/tmp",
                  "gc.autoDetach": "false"}  # prefixo de chave permitida (gc.auto) não basta: a lista é casada inteira
        for chave, valor in hostis.items():
            self.git(self.novo(chave.replace(".", "_")), "config", chave, valor)
        self.git(self.novo("ext"), "config", "remote.origin.url", f"ext::sh -c touch% {self.marca}")
        linhas = self.varrer()
        for chave in hostis:
            self.assertFica(linhas, chave.replace(".", "_"), f"fora da lista permitida: {chave.lower()!r}")
        self.assertFica(linhas, "ext", "outro repositório")

    def test_a8_nomes_protegidos_e_worktree_travada_ficam(self):
        for nome in ("base", "dono-1", "dono-x"):
            self.novo(nome)
        self.copia("worktree", str(self.wt / "trava"), "--branch", "melhoria/t")
        self.git(self.origem, "worktree", "lock", str(self.wt / "trava"))
        self.copia("worktree", str(self.wt / "solta"), "--branch", "melhoria/s")
        linhas = self.varrer()
        for nome in ("base", "dono-1", "dono-x"):
            self.assertFica(linhas, nome, "nome protegido")
        self.assertFica(linhas, "trava", "worktree travada")
        self.assertTrue(linhas["solta"].startswith("sairia "), linhas["solta"])

    def test_a10_nome_hostil_sem_shell_e_com_repr(self):
        branch = "melhoria/$(touch${IFS}pwned)"
        self.novo("a $(touch pwned) b", branch)
        self.novo("-x", "melhoria/y")
        linhas = self.varrer()
        self.assertEqual(linhas["a $(touch pwned) b"], f"sairia 'a $(touch pwned) b': o item de {branch!r} acabou; limpa e com tudo na origem")
        self.assertFica(linhas, "-x", "começa com `-`")
        self.assertEqual(list(self.home.parent.rglob("pwned")) + list(Path.cwd().glob("pwned")), [])

    def com_hooks(self, nomes=("reference-transaction",), refspec=False):
        """A cópia c1 mesclada com squash e a branch remota apagada (o fetch do refs/pull roda nela, BLINDADO do A7) e hooks
        executáveis no .git dela, que criariam a marca; a config fica na lista permitida."""
        d = self.novo("c1")
        test_forge_copia.Limpar.mesclado(self, d)  # gh com `7 false`
        if refspec:
            self.git(d, "config", "--add", "remote.origin.fetch", "+refs/pull/*/head:refs/remotes/origin/pr/*")
        for nome in nomes:
            h = d / ".git" / "hooks" / nome
            h.write_text(f"#!/bin/sh\ntouch '{self.marca}'\n")
            h.chmod(0o755)
        return d

    def sairia_sem_hook(self, d):
        r = self.copia("varrer", "--seco")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("sairia 'c1': o item de 'melhoria/x' acabou", r.stdout)  # chegou ao fetch do PR mesclado
        self.assertFalse(self.marca.exists())
        self.assertTrue(d.is_dir())

    def test_a7_hook_da_copia_nunca_roda_no_varrer(self):
        """As sondas S1 da segurança e S1 do review (e294eb9) · espera: marca ausente:
        cópia mesclada com squash (branch remota apagada, gh com `7 false`) e só o arquivo executável `.git/hooks/reference-transaction` que faz `touch <marca>`; `forge-copia varrer --seco`
        clone wt/c1 com PR mesclado e branch remota apagada, hook reference-transaction que cria uma marca, e varrer --seco"""
        self.sairia_sem_hook(self.com_hooks())

    def test_a7_hook_da_copia_nunca_roda_no_varrer_com_refspec_do_pr(self):
        """S2 da segurança (e294eb9) · espera: marca ausente:
        o mesmo, mais `remote.origin.fetch=+refs/pull/*/head:refs/remotes/origin/pr/*` (chave da lista permitida)"""
        self.sairia_sem_hook(self.com_hooks(("reference-transaction", "pre-auto-gc", "post-checkout"), refspec=True))

    def test_a7_hook_da_copia_nunca_roda_no_limpar(self):
        d = self.com_hooks(("reference-transaction", "pre-auto-gc", "post-checkout"), refspec=True)
        r = self.copia("limpar", str(d))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(d.exists())
        self.assertFalse(self.marca.exists())

    def test_varrer_sem_seco_ou_com_destino_e_recusado_e_nada_muda(self):
        self.novo("c1")
        antes = self.retrato()
        for args, motivo in ((("varrer",), "só roda com --seco"), (("varrer", "--seco", str(self.wt / "c1")), "não leva destino"),
                             (("limpar",), "os outros modos pedem")):
            r = self.copia(*args)
            self.assertEqual(r.returncode, 2, r.stderr)
            self.assertIn(motivo, r.stderr)
        self.assertEqual(self.retrato(), antes)

    def test_a8_o_principal_dentro_de_wt_fica(self):
        d = self.novo("c1")
        r = self.copia("varrer", "--seco", cwd=d)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("fica 'c1': é o repositório principal", r.stdout)
        self.assertTrue(d.is_dir())

    def test_config_ilegivel_fica(self):
        (self.novo("z") / ".git" / "config").write_text("[quebrada\n")
        self.assertFica(self.varrer(), "z", "a config da cópia é ilegível")

    def test_fora_de_repositorio_com_origin_e_recusado(self):
        self.git(self.origem, "remote", "remove", "origin")
        r = self.copia("varrer", "--seco")
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("rode no repositório principal", r.stderr)

    def test_no_projeto_varre_a_pasta_forge_wt(self):
        proj = self.fora / "proj"
        self.git(self.fora, "init", "-q", "-b", "develop", str(proj))
        (proj / ".forge").mkdir()
        (proj / ".forge" / "config.json").write_text("{}\n")
        self.git(proj, "add", "-A")
        self.git(proj, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "i")
        self.git(proj, "remote", "add", "origin", str(proj))
        self.git(proj, "update-ref", "refs/remotes/origin/develop", "HEAD")
        d = proj / ".forge" / "wt" / "i1"
        self.assertEqual(self.copia("clone", str(d), "--branch", "melhoria/p", "--origem", str(proj), cwd=proj).returncode, 0)
        r = self.copia("varrer", "--seco", cwd=proj)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("sairia 'i1': o item de 'melhoria/p' acabou", r.stdout)
        self.assertIn("fica '.gitignore': ", r.stdout)
        self.assertTrue(d.is_dir())


if __name__ == "__main__":
    unittest.main()
