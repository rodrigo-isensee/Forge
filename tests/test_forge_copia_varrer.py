"""bin/forge-copia varrer --seco (COPIA-VARRER-SECO, v049 E1.800): lista cada entrada de wt/ com `sairia` ou `fica` e o motivo,
sem apagar nem renomear nada; barra A3, A4, A7, A8 e A10 do desenho docs/arquitetura/limpeza-clones-velhos.md antes de rodar
qualquer git que leia a árvore ou o remoto da cópia. O gh é o falso de test_forge_copia (sem rede, R-CUSTO)."""
import fcntl
import io
import json
import os
import sys
import time
import unittest
from contextlib import ExitStack, redirect_stdout
from importlib.machinery import SourceFileLoader
from unittest import mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_forge_copia  # noqa: E402
from test_forge_copia import BIN, GH_ESTADOS, Base  # noqa: E402


class BaseVarrer(Base):
    def setUp(self):
        super().setUp()
        fal = self.home.parent / "falsos"
        fal.mkdir()
        (fal / "gh").write_text(GH_ESTADOS)
        (fal / "gh").chmod(0o755)
        (self.home.parent / "estados").write_text("CLOSED false\n")
        self.env.update(PATH=f"{fal}:{os.environ['PATH']}", GH_ESTADOS=str(self.home.parent / "estados"),
                        GH_FALHA=str(self.home.parent / "gh-falha"), GH_MESCLADOS=str(self.home.parent / "mesclados"),
                        XDG_STATE_HOME=str(self.home.parent / "estado"))  # a trava do --apagar nunca é a da máquina (AR-4)
        self.wt = self.pasta / "wt"
        self.marca = self.home.parent / "pwned"  # o comando da config hostil a criaria se rodasse
        self.estados, self.mesclados = self.home.parent / "estados", self.home.parent / "mesclados"  # os do Limpar.mesclado

    def novo(self, nome, branch="melhoria/x"):
        d = self.wt / nome
        self.assertEqual(self.copia("clone", str(d), "--branch", branch, "--origem", str(self.origem)).returncode, 0)
        return self.envelhecer(d)

    def envelhecer(self, d, segundos=7200):
        """COPIA-VARRER-APAGAR (A5): o último uso da cópia (HEAD, index, logs/HEAD, ORIG_HEAD e .forge/run) vai `segundos` atrás."""
        git = Path(self.git(d, "rev-parse", "--absolute-git-dir").stdout.strip())
        run = d / ".forge" / "run"
        for c in [git / "HEAD", git / "index", git / "logs" / "HEAD", git / "ORIG_HEAD", *(run.iterdir() if run.is_dir() else ())]:
            if c.exists():
                os.utime(c, (time.time() - segundos,) * 2)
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


class Varrer(BaseVarrer):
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
        self.envelhecer(self.wt / "solta")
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
        return self.envelhecer(d)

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
        for args, motivo in ((("varrer",), "roda com --seco ou --apagar"), (("varrer", "--seco", str(self.wt / "c1")), "não leva destino"),
                             (("limpar",), "os outros modos pedem"), (("varrer", "--seco", "--apagar"), "sem --seco"),
                             (("limpar", str(self.wt / "c1"), "--apagar"), "só do varrer")):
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
        self.envelhecer(d)
        r = self.copia("varrer", "--seco", cwd=proj)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("sairia 'i1': o item de 'melhoria/p' acabou", r.stdout)
        self.assertIn("fica '.gitignore': ", r.stdout)
        self.assertTrue(d.is_dir())


class Apagar(BaseVarrer):
    """COPIA-VARRER-APAGAR (v049 E1.828): `varrer --apagar` tira as cópias que o --seco diz que sairiam; cada teste é um ataque do
    desenho (A1, A4, A5, A9) e cai sem a guarda dele."""
    def apagar(self, rc=0):
        r = self.copia("varrer", "--apagar")
        self.assertEqual(r.returncode, rc, r.stderr + r.stdout)
        return r

    def lixo(self):
        return sorted(os.listdir(self.wt / ".lixo")) if (self.wt / ".lixo").is_dir() else []

    def no_processo(self, **trocas):
        """Roda o `varrer --apagar` no processo, com as funções de `trocas` (nome: side_effect) no lugar; devolve (rc, saída)."""
        mod = SourceFileLoader("forge_copia_apagar", str(BIN)).load_module()
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.origem)
        saida = io.StringIO()
        with mock.patch.dict(os.environ, self.env), redirect_stdout(saida), ExitStack() as pilha:
            for n, f in trocas.items():
                pilha.enter_context(mock.patch.object(mod, n, side_effect=f))
            rc = mod.main(["varrer", "--apagar"])
        return rc, saida.getvalue(), mod

    def test_a1_apaga_a_limpa_e_deixa_cada_tipo_de_trabalho(self):
        quem = ("-c", "user.name=t", "-c", "user.email=t@t")
        self.novo("c1")
        (self.novo("c2") / "novo").write_text("x\n")
        c3 = self.novo("c3")
        self.git(c3, *quem, "commit", "-q", "--allow-empty", "-m", "só aqui")
        c4 = self.novo("c4")
        (c4 / "s").write_text("x\n")
        self.git(c4, "add", "s")
        self.git(c4, *quem, "stash", "-q")
        self.copia("worktree", str(self.wt / "w1"), "--branch", "melhoria/w")
        for d in (c3, c4, self.wt / "w1"):
            self.envelhecer(d)
        r = self.apagar()
        for nome in ("c1", "w1"):
            self.assertIn(f"apagada {nome!r}: ", r.stdout)
            self.assertFalse((self.wt / nome).exists())
        self.assertNotIn(str(self.wt / "w1"), self.git(self.origem, "worktree", "list").stdout)
        for nome, motivo in (("c2", "mudança ou arquivo novo"), ("c3", "commit fora da origem"), ("c4", "stash")):
            self.assertTrue((self.wt / nome / ".git").is_dir(), nome)
            self.assertIn(motivo, [lin for lin in r.stdout.splitlines() if lin.startswith(f"fica {nome!r}: ")][0])
        self.assertEqual(self.lixo(), [])
        self.assertIn("2 apagadas e 3 ficam", r.stdout)

    def test_a1_escrita_durante_a_consulta_ao_gh_fica(self):
        """No clone e na worktree; nesta, o commit feito durante o gh, que o `git worktree remove` sozinho deixaria sair."""
        d, w = self.novo("c1"), self.wt / "w1"
        self.copia("worktree", str(w), "--branch", "melhoria/w")
        self.envelhecer(w)

        def fim(*_):
            (d / "escrito-durante-o-gh").write_text("x\n")
            self.git(w, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "durante o gh")
        rc, saida, _ = self.no_processo(fim_do_item=fim)
        self.assertEqual(rc, 0, saida)
        self.assertIn("fica 'c1': ", saida)
        self.assertIn("fica 'w1': ", saida)
        self.assertIn("mudou durante a conferência", saida)
        self.assertTrue((d / "escrito-durante-o-gh").is_file())
        self.assertTrue(w.is_dir())

    def test_a4_lixo_que_e_link_recusa_e_nada_muda(self):
        self.novo("c1")
        alvo = self.fora / "importante"
        alvo.mkdir()
        (alvo / "dado").write_text("x\n")
        (self.wt / ".lixo").symlink_to(alvo)
        antes = self.retrato()
        r = self.apagar(rc=2)
        self.assertIn(".lixo", r.stderr)
        self.assertEqual(self.retrato(), antes)
        self.assertTrue((alvo / "dado").is_file())

    def test_a4_link_para_uma_copia_de_fora_nunca_e_apagado(self):
        alvo = self.fora / "importante"
        self.assertEqual(self.copia("clone", str(self.pasta / "fonte"), "--branch", "melhoria/x", "--origem", str(self.origem)).returncode, 0)
        os.rename(self.pasta / "fonte", alvo)
        self.envelhecer(alvo)
        self.wt.mkdir()
        (self.wt / "x").symlink_to(alvo)
        r = self.apagar()
        self.assertIn("fica 'x': é link simbólico", r.stdout)
        self.assertTrue((self.wt / "x").is_symlink())
        self.assertTrue((alvo / ".git").is_dir())

    def test_a5_agente_vigente_e_uso_recente_ficam(self):
        self.novo("vig", "melhoria/vig")
        self.novo("expirado", "melhoria/exp")
        self.envelhecer(self.novo("recente", "melhoria/r"), segundos=60)
        run = self.novo("run", "melhoria/run")
        (run / ".forge" / "run").mkdir(parents=True)
        (run / ".forge" / "run" / "testes.log").write_text("x\n")
        (self.origem / ".forge" / "run").mkdir(parents=True)
        agentes = [{"id": "a" + "1" * 16, "desde": time.time(), "branches": ["melhoria/vig"]},
                   {"id": "a" + "2" * 16, "desde": time.time() - 30 * 86400, "branches": ["melhoria/exp"]},  # fora do prazo
                   {"id": "a" + "3" * 16, "desde": time.time()}]  # vigente sem branch: não segura nada
        (self.origem / ".forge" / "run" / "agentes.json").write_text(json.dumps({"agentes": agentes}))
        r = self.apagar()
        self.assertIn("fica 'vig': agente vigente", r.stdout)
        self.assertIn("fica 'recente': uso recente", r.stdout)
        self.assertIn("fica 'run': uso recente", r.stdout)
        self.assertIn("apagada 'expirado': ", r.stdout)
        for nome in ("vig", "recente", "run"):
            self.assertTrue((self.wt / nome / ".git").is_dir(), nome)

    def test_a5_agentes_ilegivel_segura_toda_copia(self):
        self.novo("c1")
        (self.origem / ".forge" / "run").mkdir(parents=True)
        (self.origem / ".forge" / "run" / "agentes.json").write_text("{")
        r = self.apagar()
        self.assertIn("fica 'c1': agente vigente (ou não li o agentes.json)", r.stdout)
        self.assertTrue((self.wt / "c1").is_dir())

    def test_a5_escrita_entre_a_conferencia_e_o_rename_volta_ao_nome(self):
        d = self.novo("c1")
        original = os.rename

        def rename(src, dst, **kw):
            if kw.get("dst_dir_fd") is not None:  # o rename para .lixo: um agente escreve na cópia logo antes
                (d / "escrito-no-meio").write_text("x\n")
            return original(src, dst, **kw)
        with mock.patch.object(os, "rename", side_effect=rename):
            rc, saida, _ = self.no_processo()
        self.assertEqual(rc, 0, saida)
        self.assertIn("fica 'c1': ", saida)
        self.assertIn("voltou ao nome", saida)
        self.assertTrue((d / "escrito-no-meio").is_file())
        self.assertEqual(self.lixo(), [])

    def test_nunca_force_no_worktree_remove(self):
        """A worktree suja que a conferência deixasse passar: o `git worktree remove` sem --force recusa e ela fica."""
        w = self.wt / "w1"
        self.copia("worktree", str(w), "--branch", "melhoria/w")
        (w / "nao-enviado").write_text("x\n")
        self.envelhecer(w)
        rc, saida, _ = self.no_processo(sujeira=lambda *_: None)
        self.assertEqual(rc, 0, saida)
        self.assertIn("fica 'w1': git worktree remove recusou", saida)
        self.assertTrue((w / "nao-enviado").is_file())

    def test_a9_lixo_antigo_e_terminado_e_nao_conta_como_copia(self):
        sobra = self.wt / ".lixo" / "c9-123"
        (sobra / "sub").mkdir(parents=True)
        (sobra / "sub" / "a").write_text("x\n")
        (self.wt / ".lixo" / "link").symlink_to(self.fora)
        (self.fora / "dado").write_text("x\n")
        seco = self.copia("varrer", "--seco")
        self.assertNotIn(".lixo", seco.stdout)
        self.assertTrue(sobra.is_dir())
        r = self.apagar(rc=1)  # o link no .lixo não é seguido: fica, e a varredura diz que falhou
        self.assertIn("terminei .lixo/'c9-123'", r.stdout)
        self.assertNotIn("fica '.lixo'", r.stdout)
        self.assertEqual(self.lixo(), ["link"])
        self.assertTrue((self.fora / "dado").is_file())

    def test_trava_segura_outra_varredura(self):
        self.novo("c1")
        estado = self.home.parent / "estado" / "forge"
        estado.mkdir(parents=True)
        with open(estado / "limpeza.trava", "w") as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            antes = self.retrato()
            r = self.apagar(rc=2)
            self.assertIn("outra limpeza em curso", r.stderr)
            self.assertEqual(self.retrato(), antes)


if __name__ == "__main__":
    unittest.main()
