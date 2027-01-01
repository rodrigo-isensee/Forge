"""bin/forge-copia varrer --seco (COPIA-VARRER-SECO, v049 E1.800): lista cada entrada de wt/ com `sairia` ou `fica` e o motivo,
sem apagar nem renomear nada; barra A3, A4, A7, A8 e A10 do desenho docs/arquitetura/limpeza-clones-velhos.md antes de rodar
qualquer git que leia a árvore ou o remoto da cópia. O gh é o falso de test_forge_copia (sem rede, R-CUSTO)."""
import contextlib
import datetime
import fcntl
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from contextlib import ExitStack, redirect_stderr, redirect_stdout
from unittest import mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import apoio_forge_copia_rapido as rapido  # noqa: E402
import proc_legivel  # noqa: E402
import test_forge_copia  # noqa: E402
from ambiente_git import remoto_sem_manutencao, sem_manutencao  # noqa: E402
from apoio_carregar import carregar  # noqa: E402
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

    def copia(self, *a, cwd=None):
        """O `Base.copia` sem recompilar o forge-copia a cada chamada (tests/apoio_forge_copia_rapido.py)."""
        return subprocess.run([*rapido.programa(BIN, proc_legivel.CARGA), *a], cwd=cwd or self.origem, env=self.env,
                              capture_output=True, text=True)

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
        achadas = {n: [lin for lin in linhas if lin.startswith((f"fica {n!r}: ", f"sairia {n!r}: "))] for n in os.listdir(self.wt)
                   if n != ".lixo"}  # o .lixo que o limpar criou não é cópia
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

    def test_hookspath_githooks_exato_sairia(self):
        """COPIA-HOOK (v049 E1.1408, PR 1a): o clone com core.hooksPath=.githooks (o que o PR 1b grava) segue apagável."""
        self.git(self.novo("ligado"), "config", "core.hooksPath", ".githooks")
        linhas = self.varrer()
        self.assertEqual(linhas["ligado"], "sairia 'ligado': o item de 'melhoria/x' acabou; limpa e com tudo na origem")

    def test_hookspath_fora_do_valor_exato_fica(self):
        """Ataques 302 A7: outro valor, prefixo, maiúscula, espaço, barra e dois valores (1a-M2, 1a-M3, 1a-M4) fazem a cópia ficar."""
        valores = {"outro": ["/tmp/outro"], "subir": [".githooks/../x"], "prefixo": [".githooks-x"], "ponto": ["./.githooks"],
                   "barra": [".githooks/"], "maiuscula": [".GITHOOKS"], "espaco": [" .githooks"],
                   "dois": [".githooks", "/tmp/outro"], "dois_iguais": [".githooks", ".githooks"]}
        for nome, vs in valores.items():
            d = self.novo(nome)
            for v in vs:
                self.git(d, "config", "--add", "core.hooksPath", v)
        linhas = self.varrer()
        for nome in valores:
            self.assertFica(linhas, nome, "fora da lista permitida: 'core.hookspath'")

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

    def no_processo(self, antes=None, argv=("varrer", "--apagar"), **trocas):
        """Roda o `varrer --apagar` no processo, com as funções de `trocas` (nome: side_effect) no lugar e, para cada nome de `antes`,
        a ação chamada com os mesmos argumentos logo antes da função original (a que falta no módulo não é trocada); devolve
        (rc, saída, módulo)."""
        mod = carregar("forge_copia_apagar", BIN)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.origem)
        saida = io.StringIO()
        with mock.patch.dict(os.environ, self.env, clear=True), redirect_stdout(saida), ExitStack() as pilha:  # só o self.env (AR-4)
            for n, acao in (antes or {}).items():
                if hasattr(mod, n):
                    original = getattr(mod, n)
                    pilha.enter_context(mock.patch.object(mod, n, side_effect=lambda *a, _o=original, _f=acao: (_f(*a), _o(*a))[1]))
            for n, f in trocas.items():
                pilha.enter_context(mock.patch.object(mod, n, side_effect=f))
            travas, travar = [], mod.travar
            pilha.enter_context(mock.patch.object(mod, "travar", side_effect=lambda: travas.append(travar()) or travas[-1]))
            pilha.callback(lambda: [os.close(fd) for fd in travas if fd is not None])  # a trava sai com a varredura, como no processo
            rc = mod.main(list(argv))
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
            if os.path.basename(src) == d.name:  # o rename para .lixo (pelo caminho ou pelo fd): um agente escreve na cópia logo antes
                (d / "escrito-no-meio").write_text("x\n")
            return original(src, dst, **kw)
        with mock.patch.object(os, "rename", side_effect=rename):
            rc, saida, _ = self.no_processo()
        self.assertEqual(rc, 0, saida)
        self.assertIn("fica 'c1': ", saida)
        self.assertIn("voltou ao nome", saida)
        self.assertTrue((d / "escrito-no-meio").is_file())
        self.assertEqual(self.lixo(), [])

    def test_a9_lixo_antigo_e_terminado_e_nao_conta_como_copia(self):
        sobra = self.wt / ".lixo" / "c9-123-ok"
        (sobra / "sub").mkdir(parents=True)
        (sobra / "sub" / "a").write_text("x\n")
        (self.wt / ".lixo" / "link-ok").symlink_to(self.fora)
        (self.fora / "dado").write_text("x\n")
        seco = self.copia("varrer", "--seco")
        self.assertNotIn(".lixo", seco.stdout)
        self.assertTrue(sobra.is_dir())
        r = self.apagar(rc=1)  # o link no .lixo não é seguido: fica, e a varredura diz que falhou
        self.assertIn("terminei .lixo/'c9-123-ok'", r.stdout)
        self.assertNotIn("fica '.lixo'", r.stdout)
        self.assertEqual(self.lixo(), ["link-ok"])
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

    # A7 sem janela (adendo docs/arquitetura/limpeza-a7-sem-janela.md, V1): o agente grava na cópia entre a conferência e o git.
    def arquivo_na_base(self):
        """Um arquivo rastreado na base: o filtro só roda no status de arquivo rastreado e tocado."""
        if (self.origem / "a").exists():
            return
        (self.origem / "a").write_text("x\n")
        self.git(self.origem, "add", "a")
        self.git(self.origem, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "a")
        self.git(self.origem, "update-ref", "refs/remotes/origin/develop", "HEAD")

    def hostil(self, d, config="", atributos="* filter=x\n", git=None):
        """O que o agente grava na janela: `config` no fim da config, os atributos no info/ e o arquivo rastreado tocado."""
        git = git or d / ".git"
        with open(git / "config", "a", encoding="utf-8") as f:
            f.write(config)
        (git / "info").mkdir(exist_ok=True)
        (git / "info" / "attributes").write_text(atributos)
        if (d / "a").exists():
            os.utime(d / "a", None)

    def filtro(self, tipo="clean"):
        comando = f"touch {self.marca} && cat" if tipo == "clean" else f"touch {self.marca}"
        return f'[filter "x"]\n\t{tipo} = "{comando}"\n'

    def janelas(self, grava, nomes=("c1", "c2"), worktree=False, env=None):
        """`grava(d)` na primeira cópia durante o gh (fim_do_item, a S1) e na segunda logo depois da releitura da lista, antes do git
        da sombra; roda o --apagar e confere que as duas janelas abriram e que nada da config hostil rodou. Devolve a saída."""
        self.arquivo_na_base()
        if worktree:
            for n in nomes:
                self.copia("worktree", str(self.wt / n), "--branch", f"melhoria/{n}")
        copias = [self.envelhecer(self.wt / n) if worktree else self.novo(n) for n in nomes]
        self.env.update(env or {})  # depois de criar as cópias: o ambiente vale só para o --apagar
        feito = []

        def na(alvo):
            def acao(caminho, *_):
                if os.path.realpath(caminho) == str(alvo) and alvo not in feito:
                    feito.append(alvo)
                    grava(alvo)
            return acao
        rc, saida, _ = self.no_processo(antes={"fim_do_item": na(copias[0]), "sombra": na(copias[1])})
        self.assertFalse(self.marca.exists(), saida)
        self.assertEqual(feito, copias, saida)
        self.assertEqual(rc, 0, saida)
        return saida

    def test_s1_j1_filtro_na_janela(self):
        """S1 da segurança (c3f0ab2) · espera: marca ausente e c1 fica: `filter.x.clean = "touch <marca> && cat"` na .git/config,
        `* filter=x` no .git/info/attributes e o arquivo rastreado tocado, gravados pelo fim_do_item falso; o mesmo depois da
        releitura (c2), onde só a sombra barra, e com `process` no lugar de `clean`."""
        for tipo in ("clean", "process"):
            with self.subTest(tipo):
                saida = self.janelas(lambda d, t=tipo: self.hostil(d, self.filtro(t)), nomes=(f"{tipo}1", f"{tipo}2"))
                self.assertIn(f"fica '{tipo}1': ", saida)
                self.assertIn("config local fora da lista permitida: 'filter.x.", saida)
                self.assertIn(f"mudou no rename e voltou ao nome '{tipo}2'", saida)  # a sombra deixou passar; a releitura, não

    def test_j3_include_e_includeif_na_janela(self):
        inc = self.fora / "inc"
        inc.write_text(self.filtro())
        for chave in ("[include]", f'[includeIf "gitdir:{self.wt}/"]'):
            with self.subTest(chave):
                n = "i" if chave == "[include]" else "f"
                saida = self.janelas(lambda d, c=chave: self.hostil(d, f"{c}\n\tpath = {inc}\n"), nomes=(f"{n}1", f"{n}2"))
                self.assertIn(f"fica '{n}1': ", saida)
                self.assertIn(f"mudou no rename e voltou ao nome '{n}2'", saida)

    def test_j5_diff_externo_regressao(self):
        cfg = f'[diff]\n\texternal = touch {self.marca}\n[diff "d"]\n\tcommand = touch {self.marca}\n\ttextconv = touch {self.marca}\n'
        saida = self.janelas(lambda d: self.hostil(d, cfg, "* diff=d\n"))
        self.assertIn("fica 'c1': ", saida)
        self.assertIn("mudou no rename e voltou ao nome 'c2'", saida)

    def test_ambiente_herdado_nao_chega_ao_git_da_sombra(self):
        """AR-3: o GIT_CONFIG_* do shell que roda o --apagar define o filtro; da janela vem só o `.gitattributes` da árvore, que
        o git lê sempre (o info/attributes da cópia a sombra não lê)."""
        env = {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "filter.x.clean", "GIT_CONFIG_VALUE_0": f"touch {self.marca} && cat"}

        def grava(d):
            (d / ".gitattributes").write_text("* filter=x\n")
            os.utime(d / "a", None)
        saida = self.janelas(grava, env=env)
        self.assertIn("fica 'c1': ", saida)
        self.assertIn("fica 'c2': ", saida)
        self.assertIn("mudança ou arquivo novo", saida)

    def test_j11_commondir_da_worktree_na_janela(self):
        """O commondir de <principal>/.git/worktrees/<id> (gravável pelo sandbox) apontado para um comum com filtro: a sombra nunca
        o lê, e a releitura da lista no .lixo vê o filtro e a worktree volta ao nome (WORKTREE-REMOVE-SEGUE-LINK: sem git worktree remove)."""
        hostil = self.fora / "hostil"

        def grava(w):
            if not hostil.exists():
                shutil.copytree(self.origem / ".git", hostil)
                self.hostil(w, self.filtro(), git=hostil)
            gitdir = Path((w / ".git").read_text().split("gitdir: ", 1)[1].strip())
            (gitdir / "commondir").write_text(f"{hostil}\n")
            os.utime(w / "a", None)
        saida = self.janelas(grava, nomes=("w1", "w2"), worktree=True)
        self.assertIn("fica 'w1': ", saida)
        self.assertIn("mudou no rename e voltou ao nome 'w2'", saida)

    def submodulo(self, d):
        """S2 da segurança (34fa493): `sub/` com .git próprio e filtro na config dele, `* filter=x` no .gitattributes dele, o
        gitlink 160000 no índice da cópia (gravável pelo agente) e o arquivo do submódulo tocado."""
        sub = d / "sub"
        subprocess.run(["git", "init", "-q", str(sub)], check=True, env=sem_manutencao(self.env))
        (sub / "f").write_text("y\n")
        self.git(sub, "add", "f")
        self.git(sub, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "s")
        with open(sub / ".git" / "config", "a", encoding="utf-8") as f:
            f.write(self.filtro())
        (sub / ".gitattributes").write_text("* filter=x\n")
        self.git(d, "update-index", "--add", "--cacheinfo", f"160000,{self.git(sub, 'rev-parse', 'HEAD').stdout.strip()},sub")
        os.utime(sub / "f", (time.time() + 60,) * 2)

    def test_s2_submodulo_na_janela_fica(self):
        """S2 · espera: marca ausente: o submódulo populado gravado na janela do gh (1) e antes da sombra (2), no clone e na
        worktree; o git da sombra nunca desce nele e a cópia com gitlink no índice fica."""
        for n, worktree in (("c", False), ("w", True)):
            with self.subTest(n):
                saida = self.janelas(self.submodulo, nomes=(f"{n}1", f"{n}2"), worktree=worktree)
                for i in (1, 2):
                    self.assertIn(f"fica '{n}{i}': a cópia ", saida)
                self.assertEqual(saida.count("submódulo (gitlink 160000) no índice"), 2, saida)

    def test_s2_submodulo_depois_da_leitura_do_indice(self):
        """O gitlink gravado entre a leitura do índice e o status da sombra: o status não desce (--ignore-submodules=all) e a
        varredura do .git aninhado (COPIA-GIT-ANINHADO) segura a cópia antes do rename."""
        self.arquivo_na_base()
        d = self.novo("c1")
        feito = []

        def grava(g, real, worktree, branch, rede=None, _pr_mesclado=True, _sombra=False):
            if rede and real == str(d) and not feito:
                feito.append(real)
                self.submodulo(d)
        rc, saida, _ = self.no_processo(antes={"sujeira": grava})
        self.assertFalse(self.marca.exists(), saida)
        self.assertEqual(feito, [str(d)], saida)
        self.assertRegex(saida, "fica 'c1': .* tem repositório aninhado em .*mudou durante a conferência")
        self.assertTrue((d / "sub" / "f").is_file())

    def test_worktree_com_git_para_fora_do_principal_fica(self):
        """O .git da worktree trocado na janela por um que aponta para fora do principal (w1) ou por uma pasta (w2)."""
        self.arquivo_na_base()
        for n in ("w1", "w2"):
            self.copia("worktree", str(self.wt / n), "--branch", f"melhoria/{n}")
            self.envelhecer(self.wt / n)

        def troca(real, *_):
            git = Path(real) / ".git"
            if Path(real).name == "w1":
                git.write_text(f"gitdir: {self.fora}/x\n")
            else:
                git.unlink()
                git.mkdir()
        rc, saida, _ = self.no_processo(antes={"sombra": troca})
        self.assertEqual(rc, 0, saida)
        for n in ("w1", "w2"):
            self.assertIn(f"fica {n!r}: o .git da worktree", saida)
            self.assertTrue((self.wt / n / "a").is_file(), n)
        self.assertIn("não aponta para o principal", saida)

    def mesclada_com_rede_hostil(self):
        """A cópia mesclada com squash e a branch remota apagada (o ls-remote roda) e, na janela, o origin trocado por ssh com
        o sshCommand que cria a marca."""
        d = self.novo("c1")
        test_forge_copia.Limpar.mesclado(self, d)
        self.envelhecer(d)
        for n in ("GIT_SSH_COMMAND", "GIT_SSH"):  # o do shell venceria o core.sshCommand da cópia (AR-4)
            self.env.pop(n, None)
        return d, lambda *_: self.hostil(d, f'[url "ssh://h/r"]\n\tinsteadOf = {self.origem}\n[core]\n\tsshCommand = touch {self.marca}\n', "")

    def test_j6_rede_na_janela_do_gh(self):
        d, grava = self.mesclada_com_rede_hostil()
        rc, saida, _ = self.no_processo(antes={"fim_do_item": grava})
        self.assertFalse(self.marca.exists(), saida)
        self.assertIn("fica 'c1': ", saida)

    def test_j6_rede_depois_da_releitura_roda_no_principal(self):
        d, grava = self.mesclada_com_rede_hostil()
        rc, saida, _ = self.no_processo(antes={"sombra": lambda real, *_: grava() if Path(real) == d else None})
        self.assertFalse(self.marca.exists(), saida)
        self.assertIn("mudou no rename e voltou ao nome 'c1'", saida)  # passou a 1.ª conferência: o PR pelo principal e pela sombra

    def na_avaliacao(self, grava):
        """`grava(d)` entre a lista positiva da conferir_entrada e o git do avaliar (a janela da PR-3, que a 4b fecha): aqui vale
        só o BLINDADO."""
        self.arquivo_na_base()
        d = self.novo("c1")
        rc, saida, _ = self.no_processo(antes={"sujeira": lambda *_: grava(d)})
        self.assertFalse(self.marca.exists(), saida)
        self.assertIn("fica 'c1': ", saida)
        return d

    def test_j4_fsmonitor_regressao(self):
        self.na_avaliacao(lambda d: self.hostil(d, f"[core]\n\tfsmonitor = touch {self.marca}\n", ""))

    def test_j5_assinatura_no_stash(self):
        """O `stash list` é um `log -g`: com log.showSignature=true ele roda o gpg.program da cópia no stash assinado."""
        gpg = self.fora / "gpg"
        gpg.write_text(f"#!/bin/sh\ntouch '{self.marca}'\n")
        gpg.chmod(0o755)

        def grava(d):
            arvore, pai = (self.git(d, "rev-parse", r).stdout.strip() for r in ("HEAD^{tree}", "HEAD"))
            obj = (f"tree {arvore}\nparent {pai}\nauthor t <t@t> 1 +0000\ncommitter t <t@t> 1 +0000\n"
                   "gpgsig -----BEGIN PGP SIGNATURE-----\n \n x\n -----END PGP SIGNATURE-----\n\ns\n")
            sha = subprocess.run(["git", "hash-object", "-t", "commit", "-w", "--stdin"], cwd=d, env=sem_manutencao(self.env), input=obj,
                                 capture_output=True, text=True, check=True).stdout.strip()
            self.git(d, "update-ref", "--create-reflog", "-m", "s", "refs/stash", sha)
            self.hostil(d, f"[log]\n\tshowSignature = true\n[gpg]\n\tprogram = {gpg}\n", "")
        self.na_avaliacao(grava)

    def test_j9_sobra_suja_nao_some_na_varredura_seguinte(self):
        """A3 da segurança: a cópia que sujou no rename e não voltou ao nome (o nome e o nome com a época recriados) fica no .lixo
        como `fica-*`; a varredura seguinte a lista e não a apaga."""
        d = self.novo("c1")
        original = os.rename

        def rename(src, dst, **kw):
            r = original(src, dst, **kw)
            if os.path.basename(src) == d.name:  # a cópia acabou de ir para o .lixo (pelo caminho ou pelo fd)
                (self.wt / ".lixo" / dst / "escrito-no-meio").write_text("x\n")
                for n in (d.name, dst):
                    (self.wt / n).mkdir()
                    (self.wt / n / "outro").write_text("x\n")
            return r
        with mock.patch.object(os, "rename", side_effect=rename):
            rc, saida, _ = self.no_processo()
        self.assertEqual(rc, 0, saida)
        self.assertIn("não voltou ao nome", saida)
        sobra = [n for n in self.lixo() if n.startswith("fica-c1-")]
        self.assertEqual(len(sobra), 1, self.lixo())
        r = self.apagar()
        self.assertIn(f"fica .lixo/{sobra[0]!r}: sujou", r.stdout)
        self.assertTrue((self.wt / ".lixo" / sobra[0] / "escrito-no-meio").is_file())

    def test_j10_principal_com_worktreeconfig_nao_remove_worktree(self):
        self.git(self.origem, "config", "core.repositoryformatversion", "1")
        self.git(self.origem, "config", "extensions.worktreeConfig", "true")
        w = self.wt / "w1"
        self.copia("worktree", str(w), "--branch", "melhoria/w")
        self.envelhecer(w)
        r = self.apagar()
        self.assertIn("fica 'w1': config do principal com include ou worktreeConfig", r.stdout)
        self.assertTrue(w.is_dir())

    def test_worktreeconfig_vale_como_o_git_le(self):
        """I2312-0781: todo valor que o git lê como verdadeiro, e o que ele não entende, tira a confiança; um só entre vários basta."""
        mod = carregar("forge_copia_config", BIN)
        com = "[extensions]\n\tworktreeConfig"
        casos = {**{f"{com} = {v}\n": False for v in ("true", "TRUE", "yes", "on", "1", "2", "talvez")},
                 f"{com}\n": False, f"{com} = yes\n\tworktreeConfig = false\n": False,
                 "[include]\n\tpath = x\n": False, '[includeIf "gitdir:/x/"]\n\tpath = x\n': False,
                 **{f"{com} = {v}\n": True for v in ("false", "no", "off", "0", "")}, "[core]\n\tbare = false\n": True}
        for texto, confia in casos.items():
            with self.subTest(config=texto):
                (self.fora / "config").write_text(texto)
                self.assertIs(mod.principal_confiavel(str(self.fora)), confia)
        self.assertFalse(mod.principal_confiavel(str(self.fora / "sem-config")))

    FORJADO = "c1\nforge-copia: --seco: a cópia 'x' sairia\t\x1b[2K\x85\u2028\u202e\u2066"  # PR1290-A1-REPR-NO-MOTIVO: o nome que forja linha
    ESCAPADO = r"c1\nforge-copia: --seco: a cópia 'x' sairia\t\x1b[2K\x85\u2028\u202e\u2066"

    def so_uma_linha(self, texto):
        self.assertIn(f"{self.wt}/{self.ESCAPADO}", texto)
        self.assertEqual(len(texto.splitlines()), 1, texto)  # o splitlines também parte no \x85 e no \u2028
        self.assertNotRegex(texto, "[\x1b\u202e]")

    def test_nome_da_pasta_nao_forja_linha_na_recusa(self):
        d = self.novo(self.FORJADO)
        (d / "novo").write_text("x\n")
        r = self.copia("limpar", "--seco", str(d))
        self.assertEqual((r.returncode, r.stdout), (2, ""))
        self.so_uma_linha(r.stderr)
        self.assertFica(self.varrer(), self.FORJADO, f"{self.wt}/{self.ESCAPADO} tem mudança")

    def test_nome_da_pasta_nao_forja_linha_no_limpar(self):
        d = self.novo(self.FORJADO)
        for rc, trocas in ((1, {"pelo_lixo": lambda *_: "motivo"}), (1, {"pelo_lixo": OSError(13, "negado")}), (0, {})):
            with self.subTest(rc=rc, trocas=trocas):
                erro = io.StringIO()
                with redirect_stderr(erro):
                    saiu, saida, _ = self.no_processo(argv=("limpar", str(d)), **trocas)
                self.assertEqual(saiu, rc, erro.getvalue())
                self.so_uma_linha(saida + erro.getvalue())
        self.assertFalse(d.exists())

    def test_caminho_comum_sai_como_e_na_recusa(self):
        d = self.novo("cópia de 'ação' \\n")
        (d / "novo").write_text("x\n")
        r = self.copia("limpar", "--seco", str(d))
        self.assertEqual(r.stderr, f"forge-copia: recusado: a cópia {d} tem mudança ou arquivo novo (ou ignorado); ela fica\n")

    def test_principal_com_worktreeconfig_yes_nao_remove_worktree(self):
        self.git(self.origem, "config", "core.repositoryformatversion", "1")
        self.git(self.origem, "config", "extensions.worktreeConfig", "yes")
        w = self.wt / "w1"
        self.copia("worktree", str(w), "--branch", "melhoria/w")
        self.envelhecer(w)
        r = self.apagar()
        self.assertIn("fica 'w1': config do principal com include ou worktreeConfig", r.stdout)
        self.assertTrue(w.is_dir())


GH_ENVIADAS = ('#!/bin/sh\n[ -f "$GH_FALHA" ] && exit 1\n'
               'case "$*" in "pr list --state open --limit 1000 --json headRefName,headRefOid --jq "*) cat "$GH_ABERTOS"; exit 0 ;; esac\n'
               + GH_ESTADOS.split("\n", 2)[2])  # o argv exato do forge-copia (item 12); linhas "<branch> <sha>" dos PRs abertos


class MarcaNoIndice(BaseVarrer):
    """COPIA-MARCA-NO-INDICE (v052 E900.107; casos C1 a C6, C10 e C16 dos ataques): o `git status` não compara a entrada
    assume-unchanged ou skip-worktree, e a cópia com ela fica, no limpar e no varrer --apagar, com clone e worktree."""
    MOTIVO = "tem marca no índice que esconde mudança do `git status`"

    def setUp(self):
        super().setUp()
        self.na_origem(f="f\n", g="g\n")

    def na_origem(self, **arquivos):
        for nome, texto in arquivos.items():
            (self.origem / nome).write_text(texto)
        self.git(self.origem, "add", "-A")
        self.git(self.origem, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "arquivos")
        self.git(self.origem, "update-ref", "refs/remotes/origin/develop", "HEAD")

    def preparadas(self, preparar):
        """O clone c1 e a worktree w1, com `preparar` rodado em cada uma e o uso envelhecido depois (senão ficam por uso recente)."""
        self.novo("c1")
        self.assertEqual(self.copia("worktree", str(self.wt / "w1"), "--branch", "melhoria/w").returncode, 0)
        for d in (self.wt / "c1", self.wt / "w1"):
            preparar(d)
            self.assertEqual(self.git(d, "status", "--porcelain").stdout, "")  # o git status não vê nada: é o defeito
            self.envelhecer(d)

    def marcar(self, *opcoes, texto="só aqui\n"):
        """O bit antes da edição, como o agente faz; `texto` None apaga o arquivo."""
        def preparar(d):
            for opcao in opcoes:
                self.git(d, "update-index", opcao, *(() if opcao == "--split-index" else ("f",)))
            if texto is None:
                (d / "f").unlink()
            else:
                (d / "f").write_text(texto)
        return preparar

    def ficam(self, preparar, texto="só aqui\n"):
        self.preparadas(preparar)
        r = self.copia("varrer", "--apagar")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        for nome in ("c1", "w1"):
            linha = [lin for lin in r.stdout.splitlines() if lin.startswith((f"fica {nome!r}: ", f"apagada {nome!r}: "))][0]
            self.assertTrue(linha.startswith("fica "), linha)
            self.assertIn(self.MOTIVO, linha)
            self.limpar_fica(self.wt / nome)
            self.assertEqual((self.wt / nome / "f").read_text() if texto else None, texto)

    def limpar_fica(self, d, arquivo="f"):
        r = self.copia("limpar", str(d))
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn(f"{self.MOTIVO}: {arquivo!r}", r.stderr)
        self.assertIn("git update-index --no-assume-unchanged", r.stderr)  # a recusa diz como desfazer
        self.assertTrue((d / ".git").exists())

    def test_c1_assume_unchanged_editado_fica(self):
        self.ficam(self.marcar("--assume-unchanged"))

    def test_c2_skip_worktree_editado_fica(self):
        self.ficam(self.marcar("--skip-worktree"))

    def test_c3_os_dois_bits_ficam(self):
        self.ficam(self.marcar("--assume-unchanged", "--skip-worktree"))

    def test_c4_assume_unchanged_apagado_fica(self):
        self.ficam(self.marcar("--assume-unchanged", texto=None), texto=None)

    def test_c5_indice_dividido_depois_do_bit_fica(self):
        self.ficam(self.marcar("--assume-unchanged", "--split-index"))

    def test_c5_indice_dividido_antes_do_bit_fica(self):
        self.ficam(self.marcar("--split-index", "--skip-worktree"))

    def recortadas(self):
        """(nome, clone) com `g` fora do recorte e editado, com a config que deixa o `git status` sem vê-lo."""
        feitos = []
        for nome, config in (("s1", ("sparse.expectFilesOutsideOfPatterns", "true")), ("s2", ("core.sparseCheckout", "false"))):
            with self.subTest(nome):
                d = self.novo(nome)
                self.git(d, "sparse-checkout", "set", "--no-cone", "/f")
                self.assertFalse((d / "g").exists())
                self.git(d, "config", "--worktree", *config)
                (d / "g").write_text("só aqui\n")
                self.assertEqual(self.git(d, "status", "--porcelain").stdout, "")
                feitos.append((nome, d))
        return feitos

    def test_c6_sparse_com_arquivo_fora_do_recorte_editado_fica(self):
        for nome, d in self.recortadas():
            with self.subTest(nome):
                (d / ".git" / "config.worktree").unlink()  # a config do recorte, fora da lista, seguraria antes; a marca fica no índice
                self.assertEqual(self.git(d, "status", "--porcelain").stdout, "")
                self.limpar_fica(d, "g")
                self.assertEqual((d / "g").read_text(), "só aqui\n")

    def test_c6_sparse_com_a_config_do_recorte_fica(self):
        for nome, d in self.recortadas():
            with self.subTest(nome):
                r = self.copia("limpar", str(d))
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertIn("config local fora da lista permitida: 'core.sparsecheckout'", r.stderr)
                self.assertEqual((d / "g").read_text(), "só aqui\n")
                self.assertTrue((d / ".git").exists())

    def test_c10_bit_no_submodulo_editado_fica(self):
        fonte = self.fora / "fonte"
        self.git(self.fora, "init", "-q", "-b", "develop", str(fonte))
        (fonte / "a").write_text("a\n")
        self.git(fonte, "add", "a")
        self.git(fonte, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "s")
        sha = self.git(fonte, "rev-parse", "HEAD").stdout.strip()
        self.git(self.origem, "update-index", "--add", "--cacheinfo", f"160000,{sha},sub")
        self.git(self.origem, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "gitlink")
        self.git(self.origem, "update-ref", "refs/remotes/origin/develop", "HEAD")
        d = self.novo("c1")
        self.git(self.fora, "clone", "-q", str(fonte), str(d / "sub"))
        self.git(d, "update-index", "--assume-unchanged", "sub")
        (d / "sub" / "a").write_text("só aqui\n")
        self.assertEqual(self.git(d, "status", "--porcelain").stdout, "")
        self.limpar_fica(d, "sub")
        self.assertEqual((d / "sub" / "a").read_text(), "só aqui\n")

    def test_c16_nome_com_quebra_de_linha_que_imita_a_marca_sai(self):
        """Sem o -z, a segunda linha do nome (`h y`) passaria por entrada marcada."""
        self.na_origem(**{"x\nh y\nS z": "x\n"})
        self.preparadas(lambda d: self.assertTrue((d / "x\nh y\nS z").is_file()))
        r = self.copia("limpar", str(self.wt / "c1"))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.novo("c2")
        r = self.copia("varrer", "--apagar")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        for nome in ("c1", "c2", "w1"):
            self.assertFalse((self.wt / nome).exists(), r.stdout)


class Submodulo(BaseVarrer):
    """COPIA-SUBMODULO-NO-INDICE (v052 E900.179; casos C11 a C13 dos ataques): o trabalho dentro do submódulo não aparece no
    `git status` do projeto, e a cópia com gitlink no índice fica, no limpar e no varrer, com clone e worktree."""
    MOTIVO = "tem submódulo (gitlink 160000) no índice, e o trabalho dentro dele não é conferido"
    QUEM = ("-c", "user.name=t", "-c", "user.email=t@t")

    def com_gitlink(self, gitmodules=""):
        """A origem com o gitlink `sub` commitado na develop; devolve o repositório que popula o `sub/` de cada cópia."""
        fonte = self.fora / "fonte"
        self.git(self.fora, "init", "-q", "-b", "develop", str(fonte))
        (fonte / "a").write_text("a\n")
        self.git(fonte, "add", "a")
        self.git(fonte, *self.QUEM, "commit", "-q", "-m", "s")
        if gitmodules:
            (self.origem / ".gitmodules").write_text(gitmodules)
            self.git(self.origem, "add", ".gitmodules")
        sha = self.git(fonte, "rev-parse", "HEAD").stdout.strip()
        self.git(self.origem, "update-index", "--add", "--cacheinfo", f"160000,{sha},sub")
        self.git(self.origem, *self.QUEM, "commit", "-q", "-m", "gitlink")
        self.git(self.origem, "update-ref", "refs/remotes/origin/develop", "HEAD")
        return fonte

    def ficam(self, fonte, trabalhar, conferir):
        """O clone c1 e a worktree w1 com o `sub/` populado e o trabalho só dentro dele: o `git status` não vê nada, o varrer
        --seco diz que ficam, o --apagar e o limpar não apagam e `conferir` acha o trabalho."""
        self.novo("c1")
        self.assertEqual(self.copia("worktree", str(self.wt / "w1"), "--branch", "melhoria/w").returncode, 0)
        for d in (self.wt / "c1", self.wt / "w1"):
            self.git(self.fora, "clone", "-q", str(fonte), str(d / "sub"))
            trabalhar(d)
            self.assertEqual(self.git(d, "status", "--porcelain").stdout, "")  # o git status não vê nada: é o defeito
            self.envelhecer(d)
        linhas = self.varrer()
        for nome in ("c1", "w1"):
            self.assertFica(linhas, nome, self.MOTIVO)
        r = self.copia("varrer", "--apagar")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        for nome in ("c1", "w1"):
            r = self.copia("limpar", str(self.wt / nome))
            self.assertEqual(r.returncode, 2, r.stderr + r.stdout)
            self.assertIn(self.MOTIVO, r.stderr)
            conferir(self.wt / nome)

    def editar(self, d):
        (d / "sub" / "a").write_text("só aqui\n")

    def editado(self, d):
        self.assertEqual((d / "sub" / "a").read_text(), "só aqui\n")

    def test_c11_bit_dentro_do_submodulo_fica(self):
        def trabalhar(d):
            self.git(d / "sub", "update-index", "--assume-unchanged", "a")
            self.editar(d)
        self.ficam(self.com_gitlink(), trabalhar, self.editado)

    def test_c12_submodulo_com_ignore_all_fica(self):
        fonte = self.com_gitlink('[submodule "sub"]\n\tpath = sub\n\turl = ./sub\n\tignore = all\n')
        self.ficam(fonte, self.editar, self.editado)

    def test_c13_commit_so_local_no_submodulo_fica(self):
        shas = {}

        def trabalhar(d):
            sub = d / "sub"
            fixado = self.git(sub, "rev-parse", "HEAD").stdout.strip()
            self.editar(d)
            self.git(sub, *self.QUEM, "commit", "-q", "-a", "-m", "só aqui")
            shas[d] = self.git(sub, "rev-parse", "HEAD").stdout.strip()
            self.git(sub, "checkout", "-q", fixado)

        def conferir(d):
            self.assertEqual(self.git(d / "sub", "cat-file", "-t", shas[d]).stdout.strip(), "commit")
        self.ficam(self.com_gitlink(), trabalhar, conferir)

    def test_sem_submodulo_o_nome_que_imita_o_gitlink_sai(self):
        """A cópia sem gitlink segue saindo; sem o -z, a segunda linha do nome passaria por entrada 160000."""
        nome = "x\n160000 y"
        (self.origem / nome).write_text("x\n")
        self.git(self.origem, "add", "-A")
        self.git(self.origem, *self.QUEM, "commit", "-q", "-m", "arquivo")
        self.git(self.origem, "update-ref", "refs/remotes/origin/develop", "HEAD")
        self.novo("c1")
        self.assertEqual(self.copia("worktree", str(self.wt / "w1"), "--branch", "melhoria/w").returncode, 0)
        self.envelhecer(self.wt / "w1")
        linhas = self.varrer()
        for n in ("c1", "w1"):
            self.assertTrue(linhas[n].startswith("sairia "), linhas[n])
            r = self.copia("limpar", str(self.wt / n))
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertFalse((self.wt / n).exists())

    def test_ls_files_stage_que_falha_fica(self):
        """O erro do `ls-files --stage` segura a cópia; não achei estado real em que ele falhe e o `ls-files -v` passe."""
        d = self.novo("c1")
        mod = carregar("forge_copia_stage", BIN)
        original, falhas, erro = mod.ler, [], io.StringIO()

        def ler(cmd, cwd=None):
            if "ls-files" in cmd and "--stage" in cmd:
                falhas.append(cmd)
                return 128, ""
            return original(cmd, cwd)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.origem)
        with mock.patch.dict(os.environ, self.env, clear=True), mock.patch.object(mod, "ler", side_effect=ler), \
                redirect_stdout(io.StringIO()), redirect_stderr(erro):
            rc = mod.main(["limpar", str(d)])
        self.assertEqual(len(falhas), 1, erro.getvalue())
        self.assertEqual(rc, 2, erro.getvalue())
        self.assertIn("tem índice que não abre (git ls-files --stage falhou); ela fica", erro.getvalue())
        self.assertTrue(d.exists())


def sobra_de_submodulo(t, d, trabalho=None):
    """A cópia `d` teve o submódulo `sub` e a branch não o tem mais: `trabalho(sub)` roda dentro dele, e depois o deinit e o rm
    deixam o `git status` vazio, com a pasta `modules` no git da cópia."""
    fonte = t.fora / "fonte-sub"
    if not fonte.exists():
        t.git(t.fora, "init", "-q", "-b", "develop", str(fonte))
        (fonte / "a").write_text("a\n")
        t.git(fonte, "add", "a")
        t.git(fonte, *QUEM, "commit", "-q", "-m", "s")
    t.git(d, "-c", "protocol.file.allow=always", "submodule", "add", "-q", str(fonte), "sub")
    if trabalho:
        trabalho(d / "sub")
    t.git(d, "submodule", "deinit", "-q", "-f", "sub")
    t.git(d, "rm", "-q", "-f", "sub", ".gitmodules")
    t.assertEqual(t.git(d, "status", "--porcelain").stdout, "")
    modulos = Path(t.git(d, "rev-parse", "--absolute-git-dir").stdout.strip()) / "modules"
    t.assertTrue((modulos / "sub" / "HEAD").is_file())
    return modulos


class SobraDeSubmodulo(BaseVarrer):
    """COPIA-SOBRA-DE-SUBMODULO (v052 E900.248): a cópia com a pasta `modules` do git dela não vazia, link ou ilegível fica, no
    limpar e no varrer, com clone e worktree; vazia ou ausente, sai."""
    MOTIVO = "tem sobra de submódulo em "

    def as_duas(self):
        self.novo("c1")
        self.assertEqual(self.copia("worktree", str(self.wt / "w1"), "--branch", "melhoria/w").returncode, 0)
        return self.wt / "c1", self.wt / "w1"

    def ficam(self, preparar):
        """`preparar(d)` no clone e na worktree; o varrer --seco diz que ficam, o --apagar e o limpar não apagam."""
        pastas = {}
        for d in self.as_duas():
            pastas[d] = preparar(d)
            self.envelhecer(d)
        linhas = self.varrer()
        for d in pastas:
            self.assertFica(linhas, d.name, self.MOTIVO)
        r = self.copia("varrer", "--apagar")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        for d, modulos in pastas.items():
            r = self.copia("limpar", str(d))
            self.assertEqual(r.returncode, 2, r.stderr + r.stdout)
            self.assertIn(f"{self.MOTIVO}{str(modulos)!r}", r.stderr)
            self.assertIn("confira commit local e stash", r.stderr)
            self.assertTrue(os.path.lexists(modulos))

    def commit_local(self, sub):
        self.git(sub, *QUEM, "commit", "-q", "--allow-empty", "-m", "só aqui")

    def stash(self, sub):
        (sub / "a").write_text("só aqui\n")
        self.git(sub, *QUEM, "stash", "-q")

    def test_r1_commit_local_na_sobra_fica(self):
        self.ficam(lambda d: sobra_de_submodulo(self, d, self.commit_local))

    def test_r5_stash_na_sobra_fica(self):
        self.ficam(lambda d: sobra_de_submodulo(self, d, self.stash))

    def test_r10_pasta_que_e_link_fica(self):
        alvo = self.fora / "vazia"
        alvo.mkdir()

        def preparar(d):
            modulos = Path(self.git(d, "rev-parse", "--absolute-git-dir").stdout.strip()) / "modules"
            modulos.symlink_to(alvo)
            return modulos
        self.ficam(preparar)

    def test_r8_r9_pasta_vazia_ou_ausente_sai(self):
        c1, w1 = self.as_duas()
        Path(self.git(w1, "rev-parse", "--absolute-git-dir").stdout.strip(), "modules").mkdir()
        self.envelhecer(w1)
        self.assertFalse((c1 / ".git" / "modules").exists())
        linhas = self.varrer()
        for d in (c1, w1):
            self.assertTrue(linhas[d.name].startswith("sairia "), linhas[d.name])
            r = self.copia("limpar", str(d))
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertFalse(d.exists())

    def test_o1_a_conferencia_nao_entra_no_submodulo(self):
        """Com submódulo no índice, a cópia fica sem que o git do limpar e do varrer entre nele (o trace2 não registra o filho)."""
        c1, w1 = self.as_duas()
        rastro = self.home.parent / "rastro"
        for d in (c1, w1):
            sub = d / "sub"
            self.git(self.fora, "init", "-q", str(sub))
            (sub / "a").write_text("a\n")
            self.git(sub, "add", "a")
            self.git(sub, *QUEM, "commit", "-q", "-m", "a")
            self.git(d, "add", "sub")
            self.git(d, *QUEM, "commit", "-q", "-m", "gitlink")
            self.envelhecer(d)
        self.env["GIT_TRACE2_EVENT"] = str(rastro)
        self.varrer()
        for d in (c1, w1):
            self.assertEqual(self.copia("limpar", str(d)).returncode, 2)
            self.assertTrue(d.exists())
        eventos = [json.loads(x) for x in rastro.read_text().splitlines()]
        self.assertTrue([e for e in eventos if e["event"] == "start" and "status" in e["argv"]])  # o trace2 registrou
        self.assertEqual([e["argv"] for e in eventos if e["event"] == "child_start" and "status" in e["argv"]], [])

    def limpar_com(self, alvo, nome, efeito):
        """O limpar do clone c1 no processo, com `efeito(original, *a)` no lugar de `alvo(mod).nome`; devolve (rc, erro, cópia)."""
        d = self.novo("c1")
        mod = carregar("forge_copia_sobra", BIN)
        dono, erro = alvo(mod), io.StringIO()
        original = getattr(dono, nome)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.origem)
        with mock.patch.dict(os.environ, self.env, clear=True), redirect_stdout(io.StringIO()), redirect_stderr(erro), \
                mock.patch.object(dono, nome, side_effect=lambda *a, **k: efeito(original, *a, **k)):
            rc = mod.main(["limpar", str(d)])
        return rc, erro.getvalue(), d

    def test_pasta_ilegivel_fica(self):
        """Falha simulada: como root, o chmod não impede a leitura."""
        def listdir(original, *a, **k):
            if a and str(a[0]).endswith("modules"):
                raise PermissionError(13, "sem leitura")
            return original(*a, **k)
        rc, erro, d = self.limpar_com(lambda m: m.os, "listdir", listdir)
        self.assertEqual(rc, 2, erro)
        self.assertIn(self.MOTIVO, erro)
        self.assertTrue(d.exists())

    def test_git_que_nao_diz_a_pasta_dele_fica(self):
        def ler(original, cmd, cwd=None):
            return (128, "") if "--absolute-git-dir" in cmd else original(cmd, cwd)
        rc, erro, d = self.limpar_com(lambda m: m, "ler", ler)
        self.assertEqual(rc, 2, erro)
        self.assertIn("não diz a pasta do git dela", erro)
        self.assertTrue(d.exists())


class ConfigDaCopia(BaseVarrer):
    """COPIA-LIMPAR-CONFIG (v052 E900.277): o limpar e o varrer não rodam programa que a config da cópia ou a do submódulo dela
    define. O origin é um remoto nu separado do principal, e a config de fora da lista cria a marca se o git a usar."""

    def setUp(self):
        super().setUp()
        for n in ("GIT_SSH_COMMAND", "GIT_SSH"):  # o do shell venceria o core.sshCommand (AR-4)
            self.env.pop(n, None)
        self.remoto, self.gancho = self.home.parent / "remoto.git", self.home.parent / "gancho"
        (self.home.parent / "falsos" / "gh").write_text(  # o gancho roda na consulta do fim do item, entre a conferência e o apagar
            GH_ESTADOS.replace("\n", f'\ncase "$*" in *"--state all"*) [ -f "{self.gancho}" ] && . "{self.gancho}" ;; '
                               f'*"--state merged"*) [ -f "{self.gancho}-busca" ] && . "{self.gancho}-busca" ;; esac\n', 1))

    def publicar(self, arquivos=()):
        for nome, texto in dict(arquivos).items():
            (self.origem / nome).write_text(texto)
        self.git(self.origem, "add", "-A")
        self.git(self.origem, *QUEM, "commit", "-q", "--allow-empty", "-m", "base")
        self.git(self.origem, "update-ref", "refs/remotes/origin/develop", "HEAD")

    def remotar(self):
        self.git(self.home.parent, "clone", "-q", "--bare", str(self.origem), str(self.remoto))
        remoto_sem_manutencao(self.remoto)
        self.git(self.origem, "remote", "set-url", "origin", str(self.remoto))

    def criar(self, tipo):
        d = self.wt / "c1"
        origem = ("--origem", str(self.origem)) if tipo == "clone" else ()  # o clone leva o origin do principal
        r = self.copia(tipo, str(d), "--branch", "melhoria/x", *origem)
        self.assertEqual(r.returncode, 0, r.stderr)
        return d

    def configurar(self, d, tipo, chave, valor):
        if tipo == "worktree":  # só com a extensão já ligada no principal a worktree tem config própria
            self.git(self.origem, "config", "extensions.worktreeConfig", "true")
        self.git(d, "config", *(("--worktree",) if tipo == "worktree" else ()), chave, valor)

    def filtrada(self, tipo):
        """A cópia cujo `a` o `git status` relê (data à frente), com o atributo de filtro versionado."""
        self.publicar({"a": "a\n", ".gitattributes": "a filter=f\n"})
        self.remotar()
        d = self.criar(tipo)
        os.utime(d / "a", (time.time() + 60,) * 2)
        return d

    def filtro(self):
        return f"touch '{self.marca}' && cat"

    def mesclada(self, d, sub=None):
        """O commit da cópia enviado, o PR mesclado (refs/pull/7/head um commit além, só no remoto; com `sub`, ele põe o gitlink
        nesse sha) e a branch remota apagada."""
        (d / "so-na-branch").write_text("x\n")
        self.git(d, "add", "so-na-branch")
        self.git(d, *QUEM, "commit", "-q", "-m", "b")
        self.git(d, "push", "-q", "origin", "HEAD:refs/heads/melhoria/x")
        head = self.git(d, "rev-parse", "HEAD").stdout.strip()
        arvore = f"{head}^{{tree}}"
        if sub:
            linhas = [x for x in self.git(self.remoto, "ls-tree", head).stdout.splitlines() if not x.endswith("\tsub")]
            arvore = subprocess.run(["git", "mktree", "--missing"], cwd=self.remoto, env=sem_manutencao(self.env), capture_output=True, text=True,
                                    check=True, input="".join(x + "\n" for x in [*linhas, f"160000 commit {sub}\tsub"])).stdout.strip()
        alem = self.git(self.remoto, *QUEM, "commit-tree", arvore, "-p", head, "-m", "pr").stdout.strip()
        self.git(self.remoto, "update-ref", "refs/pull/7/head", alem)
        self.git(self.remoto, "update-ref", "-d", "refs/heads/melhoria/x")
        self.git(d, "fetch", "-q", "--prune", "--no-recurse-submodules", "origin")
        self.estados.write_text("MERGED false\n")
        self.mesclados.write_text("7 false\n")

    def limpar_fica(self, d, *no_motivo):
        r = self.copia("limpar", str(d))
        self.assertFalse(self.marca.exists(), r.stdout + r.stderr)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        for texto in no_motivo:
            self.assertIn(texto, r.stderr)
        self.assertTrue((d / ".git").exists())

    def nada_roda(self, d, *no_motivo):
        """O limpar --seco, o limpar e o varrer --seco e --apagar: a cópia fica e nada da config roda."""
        self.envelhecer(d)
        r = self.copia("limpar", str(d), "--seco")
        self.assertFalse(self.marca.exists(), r.stdout + r.stderr)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.limpar_fica(d, *no_motivo)
        self.envelhecer(d)
        for modo in ("--seco", "--apagar"):
            r = self.copia("varrer", modo)
            self.assertFalse(self.marca.exists(), r.stdout + r.stderr)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("fica 'c1': ", r.stdout)
        self.assertTrue((d / ".git").exists())

    def g1(self, tipo, por_include=False):
        d = self.filtrada(tipo)
        if por_include:
            incluido = self.fora / "incluido"
            incluido.write_text(f'[filter "f"]\n\tclean = {self.filtro()}\n')
            self.configurar(d, tipo, "include.path", str(incluido))
        else:
            self.configurar(d, tipo, "filter.f.clean", self.filtro())
        self.nada_roda(d, "config local fora da lista permitida: " + ("'include.path'" if por_include else "'filter.f.clean'"))

    def test_g1_filtro_na_config_do_clone(self):
        self.g1("clone")

    def test_g1_filtro_na_config_da_worktree(self):
        self.g1("worktree")

    def test_g1_filtro_por_include_no_clone(self):
        self.g1("clone", por_include=True)

    def test_g1_filtro_por_include_na_worktree(self):
        self.g1("worktree", por_include=True)

    def g2(self, tipo):
        self.publicar()
        self.remotar()
        d = self.criar(tipo)
        self.mesclada(d)
        programa = self.home.parent / "upload"
        programa.write_text(f"#!/bin/sh\ntouch '{self.marca}'\nexec git-upload-pack \"$@\"\n")
        programa.chmod(0o755)
        self.configurar(d, tipo, "remote.origin.uploadpack", str(programa))
        self.nada_roda(d, "'remote.origin.uploadpack'")

    def test_g2_programa_do_remoto_no_clone(self):
        self.g2("clone")

    def test_g2_programa_do_remoto_na_worktree(self):
        self.g2("worktree")

    def g4(self, tipo):
        d = self.filtrada(tipo)
        escopo = ""
        if tipo == "worktree":
            self.git(self.origem, "config", "extensions.worktreeConfig", "true")
            escopo = "--worktree "
        self.gancho.write_text(f"git -C '{d}' config {escopo}filter.f.clean \"{self.filtro()}\"\n")
        self.limpar_fica(d, "'filter.f.clean'", "mudou durante a consulta ao gh")

    def test_g4_config_posta_durante_o_gh_no_clone(self):
        self.g4("clone")

    def test_g4_config_posta_durante_o_gh_na_worktree(self):
        self.g4("worktree")

    def antes_da_busca(self, tipo):
        """A config entra entre a consulta do PR mesclado ao gh e a busca na rede feita na cópia."""
        self.publicar()
        self.remotar()
        d = self.criar(tipo)
        self.mesclada(d)
        programa = self.home.parent / "upload"
        programa.write_text(f"#!/bin/sh\ntouch '{self.marca}'\nexec git-upload-pack \"$@\"\n")
        programa.chmod(0o755)
        escopo = ""
        if tipo == "worktree":
            self.git(self.origem, "config", "extensions.worktreeConfig", "true")
            escopo = "--worktree "
        Path(f"{self.gancho}-busca").write_text(f"git -C '{d}' config {escopo}remote.origin.uploadpack '{programa}'\n")
        self.limpar_fica(d, "commit fora da origem")

    def test_config_posta_antes_da_busca_no_clone(self):
        self.antes_da_busca("clone")

    def test_config_posta_antes_da_busca_na_worktree(self):
        self.antes_da_busca("worktree")

    def g5(self, tipo):
        """O `.git` da cópia vira um arquivo que aponta para outro clone, com o filtro na config dele."""
        d = self.filtrada(tipo)
        outro = self.fora / "outro"
        self.git(self.fora, "clone", "-q", str(self.remoto), str(outro))
        self.git(outro, "config", "filter.f.clean", self.filtro())
        if tipo == "clone":
            shutil.rmtree(d / ".git")
        (d / ".git").write_text(f"gitdir: {outro / '.git'}\n")
        self.limpar_fica(d, "'filter.f.clean'")
        r = self.copia("varrer", "--apagar")
        self.assertFalse(self.marca.exists(), r.stdout + r.stderr)
        self.assertTrue(d.exists())

    def test_g5_git_que_aponta_para_outro_clone(self):
        self.g5("clone")

    def test_g5_git_da_worktree_que_aponta_para_outro_clone(self):
        self.g5("worktree")

    GITMODULES = '[submodule "sub"]\n\tpath = sub\n\turl = ./sub\n'

    def submodulo(self, tipo, gitmodules="", muda=True):
        """A develop com o gitlink `sub`; a cópia mesclada com um `sub/` posto à mão, cuja config tem o programa de rede."""
        self.publicar({".gitmodules": self.GITMODULES + gitmodules})
        fonte = self.fora / "fonte"
        self.git(self.fora, "init", "-q", "-b", "develop", str(fonte))
        self.git(fonte, *QUEM, "commit", "-q", "--allow-empty", "-m", "s")
        sha = self.git(fonte, "rev-parse", "HEAD").stdout.strip()
        self.git(self.origem, "update-index", "--add", "--cacheinfo", f"160000,{sha},sub")
        self.git(self.origem, *QUEM, "commit", "-q", "-m", "gitlink")
        self.git(self.origem, "update-ref", "refs/remotes/origin/develop", "HEAD")
        self.remotar()
        d = self.criar(tipo)
        self.mesclada(d, sub="1" * 40 if muda else None)  # o sha novo não existe em sub/: a busca desceria atrás dele
        self.git(self.fora, "clone", "-q", str(fonte), str(d / "sub"))
        self.git(d / "sub", "config", "remote.origin.url", "ssh://h/r")
        self.git(d / "sub", "config", "core.sshCommand", f"touch '{self.marca}'")
        return d

    def test_s2_busca_do_pr_nao_desce_no_submodulo_do_clone(self):
        self.nada_roda(self.submodulo("clone"), "tem submódulo")

    def test_s2_busca_do_pr_nao_desce_no_submodulo_da_worktree(self):
        self.nada_roda(self.submodulo("worktree"), "tem submódulo")

    def test_s3_busca_nao_desce_nem_com_o_gitmodules_pedindo_no_clone(self):
        self.nada_roda(self.submodulo("clone", "\tfetchRecurseSubmodules = true\n", muda=False), "tem submódulo")

    def test_s3_busca_nao_desce_nem_com_o_gitmodules_pedindo_na_worktree(self):
        self.nada_roda(self.submodulo("worktree", "\tfetchRecurseSubmodules = true\n", muda=False), "tem submódulo")

    def test_s5_submodulo_do_principal_no_clone(self):
        """O clone limpo e o submódulo com programa de rede no `modules/` do principal: a busca não desce nele e o clone sai.
        A worktree do mesmo principal fica antes disso, pela config dele (`submodule.sub.url`)."""
        self.publicar()
        self.remotar()
        d = self.criar("clone")
        (d / ".gitmodules").write_text(self.GITMODULES)
        self.git(d, "add", ".gitmodules")
        self.mesclada(d, sub="1" * 40)
        modulo = self.origem / ".git" / "modules" / "sub"
        self.git(self.fora, "init", "-q", "--bare", str(modulo))
        remoto_sem_manutencao(modulo)
        self.git(modulo, "config", "remote.origin.url", "ssh://h/r")
        self.git(modulo, "config", "core.sshCommand", f"touch '{self.marca}'")
        self.git(self.origem, "config", "submodule.sub.url", "ssh://h/r")
        self.envelhecer(d)
        r = self.copia("varrer", "--apagar")
        self.assertFalse(self.marca.exists(), r.stdout + r.stderr)
        self.assertIn("apagada 'c1': ", r.stdout, r.stderr)
        self.assertFalse(d.exists())

    def test_o_motivo_diz_a_chave_e_nunca_o_valor(self):
        self.publicar()
        self.remotar()
        d = self.criar("clone")
        self.git(d, "config", "core.hookspath", "valor-que-nao-sai")
        self.motivo_sem(d, "'core.hookspath'", "valor-que-nao-sai")

    def test_o_motivo_esconde_o_endereco_no_nome_da_chave(self):
        self.publicar()
        self.remotar()
        d = self.criar("clone")
        for chave in ("url.https://u:SENHA-FALSA@h.invalid/.insteadOf", "url.SENHA-FALSA@h.invalid:.insteadOf"):
            with self.subTest(chave):
                self.git(d, "config", chave, "https://h.invalid/")
                self.motivo_sem(d, "'url.***.insteadof'", "SENHA-FALSA")
                self.git(d, "config", "--unset", chave)

    def motivo_sem(self, d, mostrada, oculto):
        """O limpar e o varrer --seco dizem a chave e não repetem `oculto`; o limpar diz ainda que nada se perdeu."""
        self.envelhecer(d)
        r = self.copia("limpar", str(d))
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn(mostrada, r.stderr)
        self.assertIn("Nada se perdeu", r.stderr)
        self.assertNotIn(oculto, r.stdout + r.stderr)
        self.envelhecer(d)
        r = self.copia("varrer", "--seco")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(mostrada, r.stdout)
        self.assertNotIn(oculto, r.stdout + r.stderr)


class Enviadas(BaseVarrer):
    """COPIA-VARRER-ENVIADAS (v049 E1.2247, COPIA-LEVE-DISCO C10): `varrer --enviadas --seco|--apagar` solta a cópia limpa com o HEAD,
    as branches e o reflog num ramo vivo do origin (ls-remote de agora) e sem PR aberto, com todas as travas do --apagar; o gh e o
    origin são falsos (pasta local), sem GH_TOKEN herdado e com XDG_STATE_HOME temporário (AR-4)."""
    quem = ("-c", "user.name=t", "-c", "user.email=t@t")
    no_processo, lixo = Apagar.no_processo, Apagar.lixo  # sem herdar os testes do Apagar

    def setUp(self):
        super().setUp()
        for n in ("GH_TOKEN", "GITHUB_TOKEN", "GH_HOST", "GH_REPO"):
            self.env.pop(n, None)
        (self.home.parent / "falsos" / "gh").write_text(GH_ENVIADAS)
        self.abertos = self.home.parent / "abertos"
        self.abertos.write_text("")
        self.env["GH_ABERTOS"] = str(self.abertos)
        self.registro = self.home.parent / "estado" / "forge" / "limpeza.jsonl"

    def enviadas(self, modo="--apagar", rc=0):
        r = self.copia("varrer", "--enviadas", modo)
        self.assertEqual(r.returncode, rc, r.stderr + r.stdout)
        return r

    def linha(self, r, nome):
        return [lin for lin in r.stdout.splitlines() if lin.startswith((f"fica {nome!r}: ", f"sairia {nome!r}: ", f"apagada {nome!r}: "))][0]

    def em_ramo_apagado(self, d, reset=False):
        """Commit da cópia enviado a um ramo do origin que depois sai (a ref remota da cópia fica velha, sem prune); `reset` o deixa só
        no reflog. O --apagar sem --enviadas o daria como na origem (--not --remotes)."""
        self.git(d, *self.quem, "commit", "-q", "--allow-empty", "-m", "velho")
        self.git(d, "push", "-q", "origin", "HEAD:refs/heads/velho")
        self.git(self.origem, "branch", "-q", "-D", "velho")
        if reset:
            self.git(d, "reset", "-q", "--hard", "HEAD~")
        return self.envelhecer(d)

    def test_seco_lista_sem_apagar_e_sem_registro(self):
        self.novo("c1")
        self.git(self.novo("solta"), "switch", "-q", "--detach")  # em --detach com branch de item: não é o clone do fechamento
        self.envelhecer(self.wt / "solta")
        self.estados.write_text("OPEN false\n")  # o item não acabou: o --enviadas não pede o fim do item
        antes = self.retrato()
        r = self.enviadas("--seco")
        for nome in ("c1", "solta"):
            self.assertEqual(self.linha(r, nome), f"sairia {nome!r}: enviada: limpa, sem PR aberto e com tudo num ramo vivo do origin")
        self.assertEqual(self.retrato(), antes)
        self.assertFalse(self.registro.exists())

    def test_apagar_solta_e_registra_motivo_caminho_e_head(self):
        d, w = self.novo("c1"), self.wt / "w1"
        head = self.git(d, "rev-parse", "HEAD").stdout.strip()
        self.copia("worktree", str(w), "--branch", "melhoria/w")
        self.envelhecer(w)
        r = self.enviadas()
        self.assertIn("2 apagadas e 0 ficam", r.stdout)
        self.assertFalse(d.exists() or w.exists())
        linhas = [json.loads(lin) for lin in self.registro.read_text().splitlines()]
        self.assertEqual([(x["motivo"], x["caminho"], x["head"]) for x in linhas],
                         [("enviadas", str(d), head), ("enviadas", str(w), head)])

    def test_ramo_remoto_velho_e_commit_so_no_reflog_ficam(self):
        """E1.2177: só o ls-remote de agora decide; a ref remota velha da cópia e os objetos que ela guarda não contam."""
        self.em_ramo_apagado(self.novo("no-head"))
        self.em_ramo_apagado(self.novo("no-reflog"), reset=True)
        self.git(self.novo("na-branch"), "branch", "-q", "outra", "develop")
        self.em_ramo_apagado(self.wt / "na-branch")
        self.git(self.wt / "na-branch", "switch", "-q", "outra")
        self.git(self.wt / "na-branch", "reflog", "expire", "--expire=all", "--all")  # sai do reflog: fica só na branch local
        self.envelhecer(self.wt / "na-branch")
        r = self.enviadas()
        for nome in ("no-head", "no-reflog", "na-branch"):
            self.assertIn("commit fora dos ramos vivos do origin", self.linha(r, nome))
            self.assertTrue((self.wt / nome / ".git").is_dir())
        self.assertFalse(self.registro.exists())

    def test_commit_so_em_tag_ou_nota_local_fica(self):
        """S1 (segurança, c4fbe56 A1): o commit guardado só por tag local ou nota, com a ref remota velha (o sujeira o dá como na
        origem), segura o clone; a nota guarda o commit dela, enviado ao ramo velho junto."""
        for nome, guardar, ref in (("c-tag", ("tag", "guardado"), "refs/tags/guardado"),
                                   ("c-nota", ("notes", "add", "-m", "n"), "refs/notes/commits")):
            d = self.novo(nome)
            arvore = self.git(d, "rev-parse", "HEAD^{tree}").stdout.strip()
            solto = self.git(d, *self.quem, "commit-tree", arvore, "-p", "HEAD", "-m", "só na ref local").stdout.strip()
            self.git(d, *self.quem, *guardar, solto)
            self.git(d, "push", "-q", "origin", f"{solto}:refs/heads/velho", f"{ref}^{{commit}}:refs/heads/velho-ref")
            self.git(d, "fetch", "-q", "origin")
            self.git(self.origem, "branch", "-q", "-D", "velho", "velho-ref")
            self.envelhecer(d)
        r = self.enviadas("--seco")
        for nome in ("c-tag", "c-nota"):
            self.assertEqual(self.linha(r, nome), f"fica {nome!r}: commit fora dos ramos vivos do origin (ls-remote de agora)")

    def test_pr_aberto_pela_branch_pelo_head_ou_pelo_nome_fica(self):
        """Cada cópia casa com um PR aberto por um sinal só: a branch, o HEAD (enviado a um ramo vivo) ou o nome; o nome curto não segura."""
        self.novo("c-b1", "melhoria/pela-branch")
        h = self.novo("c-h1", "melhoria/h1")
        self.git(h, *self.quem, "commit", "-q", "--allow-empty", "-m", "no pr")
        self.git(h, "push", "-q", "origin", "HEAD:refs/heads/outra-h")
        self.envelhecer(h)
        head = self.git(h, "rev-parse", "HEAD").stdout.strip()
        self.novo("c-slug-comprido", "melhoria/q2")
        self.novo("c-curto", "melhoria/q3")
        self.abertos.write_text(f"melhoria/pela-branch 0000\noutra/x {head}\nmelhoria/slug-comprido 0000\nm/curto 0000\n")
        r = self.enviadas("--seco")
        for nome in ("c-b1", "c-h1", "c-slug-comprido"):  # o motivo de sair também diz "sem PR aberto": confere o começo
            self.assertTrue(self.linha(r, nome).startswith(f"fica {nome!r}: PR aberto ("), r.stdout)
        self.assertTrue(self.linha(r, "c-curto").startswith("sairia "), r.stdout)  # o nome de PR com menos de 8 não segura
        self.abertos.write_text("")
        self.assertTrue(self.linha(self.enviadas("--seco"), "c-h1").startswith("sairia "))  # sem o PR, o HEAD num ramo vivo sai

    def test_travas_do_apagar_valem(self):
        (self.novo("suja") / "novo").write_text("x\n")
        g = self.novo("guardada")
        (g / "s").write_text("x\n")
        self.git(g, "add", "s")
        self.git(g, *self.quem, "stash", "-q")
        self.envelhecer(g)
        recente = self.novo("recente")
        self.git(recente, "status")
        os.utime(recente / ".git" / "HEAD", None)
        dona = self.novo("dona")
        self.git(dona, "worktree", "add", "-q", "-b", "melhoria/filha", str(self.fora / "filha"))
        self.envelhecer(dona)
        for nome in ("promocao-1", "dono-1"):
            self.novo(nome)
        self.novo("c-promo", "promocao/0.1")
        r = self.enviadas()
        for nome, motivo in (("suja", "mudança ou arquivo novo"), ("guardada", "stash"), ("recente", "uso recente"),
                             ("dona", "worktree ligada"), ("promocao-1", "cópia de promoção"), ("dono-1", "nome protegido"),
                             ("c-promo", "cópia de promoção")):
            self.assertIn(motivo, self.linha(r, nome))
            self.assertTrue((self.wt / nome).is_dir())
        self.assertIn("0 apagadas", r.stdout)

    def test_gh_ou_ls_remote_falhando_aborta_tudo_sem_apagar(self):
        self.novo("c1")
        (self.wt / ".lixo").mkdir()
        (self.wt / ".lixo" / "sobra").mkdir()  # nem a sobra de uma varredura interrompida sai
        antes = self.retrato()
        (self.home.parent / "gh-falha").write_text("")
        r = self.enviadas(rc=2)
        self.assertIn("nada apagado", r.stderr)
        os.unlink(self.home.parent / "gh-falha")
        self.git(self.origem, "remote", "set-url", "origin", str(self.fora / "sem-credencial.git"))
        r = self.enviadas(rc=2)
        self.assertIn("ls-remote", r.stderr)
        self.git(self.origem, "remote", "set-url", "origin", str(self.origem))
        self.abertos.write_text("linha-sem-sha\n")  # saída do gh fora do formato também aborta
        self.enviadas(rc=2)
        na_wt = lambda r: {x for x in r if x[0].startswith(str(self.wt))}  # noqa: E731 - o set-url muda só a config da origem
        self.assertEqual(na_wt(self.retrato()), na_wt(antes))
        self.assertFalse(self.registro.exists())

    def test_sem_gravar_o_registro_nada_sai(self):
        d, w = self.novo("c1"), self.wt / "w1"
        self.copia("worktree", str(w), "--branch", "melhoria/w")
        self.envelhecer(w)
        self.registro.parent.mkdir(parents=True)
        self.registro.mkdir()  # o registro que não se abre para escrever
        r = self.enviadas()
        self.assertIn("não gravei o limpeza.jsonl", self.linha(r, "c1"))
        self.assertIn("não gravei o limpeza.jsonl", self.linha(r, "w1"))
        self.assertTrue((d / ".git").is_dir() and w.is_dir())
        self.assertEqual(self.lixo(), [])
        self.registro.rmdir()
        alvo = self.fora / "alheio.jsonl"
        alvo.write_text("")
        self.registro.symlink_to(alvo)  # o registro trocado por link não é seguido
        self.assertIn("não gravei o limpeza.jsonl", self.linha(self.enviadas(), "c1"))
        self.assertEqual(alvo.read_text(), "")
        self.assertTrue((d / ".git").is_dir())

    def test_git_que_decide_falhando_segura(self):
        """O reflog ou o rev-list do critério que falha: a cópia fica (a saída vazia de um git falho não solta nada)."""
        self.novo("c1")
        ler = carregar("forge_copia_ler", BIN).ler
        for sinal in ("-g", "--ignore-missing"):
            rc, saida, _ = self.no_processo(ler=lambda cmd, cwd=None, _s=sinal: (128, "") if _s in cmd else ler(cmd, cwd),
                                            argv=("varrer", "--enviadas", "--seco"))
            self.assertEqual(rc, 0, saida)
            self.assertIn("fica 'c1': commit fora dos ramos vivos do origin", saida)

    def test_commit_na_janela_que_sai_do_origin_fica(self):
        """Entre a 1.ª conferência e a remoção, o commit enviado a um ramo que sai: a conferência de novo, pela sombra, o pega."""
        d = self.novo("c1")
        rc, saida, _ = self.no_processo(antes={"remover": lambda *_: self.em_ramo_apagado(d)}, argv=("varrer", "--enviadas", "--apagar"))
        self.assertEqual(rc, 0, saida)
        self.assertIn("fica 'c1': ", saida)
        self.assertIn("commit fora dos ramos vivos do origin", saida)
        self.assertTrue((d / ".git").is_dir())

    def test_escrita_na_janela_fica_e_sem_registro(self):
        """A escrita depois da 1.ª conferência (c1) e entre ela e o rename (c2): a sujeira vence o critério e nada vai ao registro."""
        c1, c2 = self.novo("c1"), self.novo("c2")
        original = os.rename

        def rename(src, dst, **kw):
            if os.path.basename(src) == c2.name:
                (c2 / "escrito-no-meio").write_text("x\n")
            return original(src, dst, **kw)
        with mock.patch.object(os, "rename", side_effect=rename):
            rc, saida, _ = self.no_processo(antes={"remover": lambda _c, _l, nome, *_: (c1 / "x").write_text("x\n") if nome == "c1" else None},
                                            argv=("varrer", "--enviadas", "--apagar"))
        self.assertEqual(rc, 0, saida)
        self.assertIn("fica 'c1': a cópia", saida)
        self.assertIn("voltou ao nome 'c2'", saida)
        self.assertTrue((c1 / "x").is_file() and (c2 / "escrito-no-meio").is_file())
        self.assertFalse(self.registro.exists())

    def test_sem_enviadas_o_varrer_segue_igual_e_sem_registro(self):
        d, w = self.novo("c1"), self.wt / "w1"
        self.copia("worktree", str(w), "--branch", "melhoria/w")
        self.envelhecer(w)
        r = self.copia("varrer", "--seco")
        self.assertEqual(self.linha(r, "c1"), "sairia 'c1': o item de 'melhoria/x' acabou; limpa e com tudo na origem")
        r = self.copia("varrer", "--apagar")
        self.assertIn("2 apagadas e 0 ficam", r.stdout)
        self.assertFalse(d.exists() or w.exists() or self.registro.exists())

    def test_worktree_nao_responde_pelas_branches_do_principal(self):
        """A branch local do principal fora do origin segura o clone que a tem, nunca a worktree (ela não sai com a worktree)."""
        remoto = self.fora / "remoto.git"
        self.git(self.fora, "clone", "-q", "--bare", str(self.origem), str(remoto))
        remoto_sem_manutencao(remoto)
        self.git(self.origem, "remote", "set-url", "origin", str(remoto))
        sha = self.git(self.origem, *self.quem, "commit-tree", "HEAD^{tree}", "-p", "HEAD", "-m", "só no principal").stdout.strip()
        self.git(self.origem, "update-ref", "refs/heads/solta", sha)
        w = self.wt / "w1"
        self.assertEqual(self.copia("worktree", str(w), "--branch", "melhoria/w").returncode, 0)
        self.envelhecer(w)
        r = self.enviadas("--seco")
        self.assertTrue(self.linha(r, "w1").startswith("sairia 'w1': enviada"), r.stdout)

    def test_enviadas_fora_do_varrer_e_recusado(self):
        d = self.novo("c1")
        for argv in (("limpar", str(d), "--enviadas"), ("clone", str(self.wt / "c2"), "--enviadas", "--branch", "m/x",
                                                       "--origem", str(self.origem))):
            r = self.copia(*argv)
            self.assertEqual(r.returncode, 2, r.stderr)
            self.assertIn("--enviadas é só do varrer", r.stderr)
        self.assertTrue(d.is_dir())
        self.assertFalse((self.wt / "c2").exists())



QUEM = ("-c", "user.name=t", "-c", "user.email=t@t")


class Entregues(Base):
    """bin/forge-copia varrer --apagar --entregues (COPIA-APAGA-AO-ENVIAR, v049 E1.3035, corte A1 de
    docs/arquitetura/copia-apaga-ao-enviar.md): a cópia da fila .soltar.jsonl, limpa e com tudo num ramo vivo do origin, sai com o PR
    ainda aberto e sem o gh (vale com GitLab); a com mudança, commit não enviado, agente vigente, processo nela, outro HEAD ou outro
    inode fica. O origin é um remoto nu local, o principal fica fora da pasta das cópias, o gh é um falso que só marca que rodou, sem
    SANDBOX_RUNTIME herdado e com XDG_STATE_HOME temporário (AR-4)."""
    def setUp(self):
        super().setUp()
        for n in ("SANDBOX_RUNTIME", "GH_TOKEN", "GITHUB_TOKEN"):
            self.env.pop(n, None)
        fora = self.home.parent
        falsos = fora / "falsos"
        falsos.mkdir()
        self.gh_rodou = fora / "gh-rodou"
        (falsos / "gh").write_text(f'#!/bin/sh\ntouch "{self.gh_rodou}"\nexit 1\n')  # o GitLab não tem gh: rodar é defeito
        (falsos / "gh").chmod(0o755)
        self.env.update(PATH=f"{falsos}:{os.environ['PATH']}", XDG_STATE_HOME=str(fora / "estado"))
        self.remoto = fora / "remoto.git"
        self.git(fora, "clone", "-q", "--bare", str(self.origem), str(self.remoto))
        remoto_sem_manutencao(self.remoto)
        self.principal = fora / "principal"  # o do atalho: fora da pasta das cópias e do allowWrite (A5b)
        self.git(fora, "clone", "-q", str(self.remoto), str(self.principal))
        self.wt = self.pasta / "wt"
        self.registro = fora / "estado" / "forge" / "limpeza.jsonl"

    def nova(self, nome, branch="melhoria/x", enviar=True):
        """Uma cópia com um commit novo, enviado à branch dela no origin (o PR seguiria aberto)."""
        d = self.wt / nome
        r = self.copia("clone", str(d), "--branch", branch, "--origem", str(self.principal), cwd=self.principal)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.git(d, *QUEM, "commit", "-q", "--allow-empty", "-m", nome)
        if enviar:
            self.git(d, "push", "-q", "origin", f"HEAD:refs/heads/{branch}")
        return d

    def linha(self, d, nome=None, head=None, ino=None, quando=None, **mais):
        st = os.lstat(d)
        agora = datetime.datetime.now(datetime.timezone.utc)
        return {"v": 1, "quando": (quando or agora).isoformat(), "nome": nome or d.name, "etapa": "E1.1",
                "head": head or self.git(d, "rev-parse", "HEAD").stdout.strip(), "dev": st.st_dev,
                "ino": st.st_ino if ino is None else ino, **mais}

    def na_fila(self, *linhas):
        self.wt.mkdir(parents=True, exist_ok=True)
        with open(self.wt / ".soltar.jsonl", "a", encoding="utf-8") as f:
            f.write("".join((x if isinstance(x, str) else json.dumps(x)) + "\n" for x in linhas))

    def soltar(self, rc=0, *extra, cwd=None):
        r = self.copia("varrer", "--apagar", "--entregues", *extra, cwd=cwd or self.principal)
        self.assertEqual(r.returncode, rc, r.stderr + r.stdout)
        self.assertFalse(self.gh_rodou.exists(), "o --entregues rodou o gh")
        return r

    def test_entregue_limpa_e_enviada_sai_com_pr_aberto_e_registra(self):
        d, fora_da_fila = self.nova("c1"), self.nova("c2", "melhoria/y")
        head = self.git(d, "rev-parse", "HEAD").stdout.strip()
        self.na_fila(self.linha(d))
        r = self.soltar()
        self.assertIn("apagada 'c1': entregue", r.stdout)
        self.assertFalse(d.exists())
        self.assertTrue(fora_da_fila.exists())  # só a fila decide quem é olhado
        self.assertTrue((self.wt / ".soltar.jsonl").exists())  # o consumidor nunca escreve na fila
        linhas = [json.loads(x) for x in self.registro.read_text().splitlines()]
        self.assertEqual([(x["motivo"], x["caminho"], x["head"], x["relido"], x["desfecho"]) for x in linhas],
                         [("entregue", str(d), head, head, "tentativa"), ("entregue", str(d), head, head, "apagada")])

    def test_sobra_de_submodulo_entregue_fica(self):
        """COPIA-SOBRA-DE-SUBMODULO: também pela sombra, no clone e na worktree."""
        d, w = self.nova("c1"), self.wt / "w1"
        self.git(self.principal, "worktree", "add", "-q", "--no-track", "-b", "melhoria/w", str(w), "origin/develop")
        for x in (d, w):
            sobra_de_submodulo(self, x, lambda sub: self.git(sub, *QUEM, "commit", "-q", "--allow-empty", "-m", "só aqui"))
        self.na_fila(self.linha(d), self.linha(w))
        saida = self.soltar().stdout
        for x in (d, w):
            self.assertIn(f"fica {x.name!r}: a cópia {x} tem sobra de submódulo em ", saida)
            self.assertTrue(x.exists())

    def test_worktree_do_principal_entregue_sai(self):
        w = self.wt / "w1"
        self.git(self.principal, "worktree", "add", "-q", "--no-track", "-b", "melhoria/w", str(w), "origin/develop")
        self.na_fila(self.linha(w))
        self.assertIn("apagada 'w1': entregue", self.soltar().stdout)
        self.assertFalse(w.exists())

    def test_mudanca_commit_nao_enviado_e_ignorado_ficam(self):
        mudou, local, ignorado = self.nova("mudou"), self.nova("local", enviar=False), self.nova("ign", "melhoria/i")
        (mudou / "novo").write_text("x\n")
        (ignorado / ".git" / "info" / "exclude").write_text("dep\n")
        (ignorado / "dep").write_text("x\n")
        self.na_fila(*(self.linha(d) for d in (mudou, local, ignorado)))
        r = self.soltar()
        self.assertIn("fica 'mudou': a cópia", r.stdout)
        self.assertIn("fica 'local': a cópia", r.stdout)
        self.assertIn("fica 'ign': a cópia", r.stdout)
        self.assertTrue(mudou.exists() and local.exists() and ignorado.exists())

    def test_agente_vigente_ou_agentes_ilegivel_fica(self):
        d = self.nova("vig", "melhoria/vig")
        self.na_fila(self.linha(d))
        run = self.principal / ".forge" / "run"
        run.mkdir(parents=True)
        (run / "agentes.json").write_text(json.dumps({"agentes": [{"id": "a" + "1" * 16, "desde": time.time(),
                                                                  "branches": ["melhoria/vig"]}]}))
        self.assertIn("fica 'vig': agente vigente", self.soltar().stdout)
        (run / "agentes.json").write_text("{")
        self.assertIn("fica 'vig': agente vigente", self.soltar().stdout)
        self.assertTrue(d.exists())

    def test_vigente_registrado_depois_da_primeira_leitura_fica(self):
        """A9: o agentes.json é relido logo antes do rename, depois do ls-remote."""
        d = self.nova("c1")
        self.na_fila(self.linha(d))
        mod = self.modulo()
        for relida in ({"melhoria/x"}, None):  # vigente registrado no meio, ou o agentes.json que ficou ilegível
            leituras = []

            def vigentes(_topo, autores=False, _relida=relida, _leituras=leituras):
                _leituras.append(1)
                return set() if len(_leituras) == 1 else _relida
            rc, saida = self.no_processo(mod, branches_vigentes=vigentes)
            self.assertEqual(rc, 0)
            self.assertIn("fica 'c1': agente vigente", saida)
            self.assertTrue(d.exists())

    def test_processo_com_cwd_na_copia_fica(self):
        d = self.nova("c1")
        self.na_fila(self.linha(d))
        p = subprocess.Popen(["sleep", "60"], cwd=d / ".git")
        self.addCleanup(p.wait)
        self.addCleanup(p.kill)
        self.assertIn("fica 'c1': processo com cwd", self.soltar().stdout)
        self.assertTrue(d.exists())

    def test_head_ou_inode_diferente_da_linha_fica(self):
        outro, velho = self.nova("outro"), self.nova("velho", "melhoria/v")
        self.na_fila(self.linha(outro, ino=os.lstat(outro).st_ino + 1),
                     self.linha(velho, head=self.git(velho, "rev-parse", "HEAD~").stdout.strip()))
        r = self.soltar()
        self.assertIn("fica 'outro': ausente ou outra pasta", r.stdout)
        self.assertIn("fica 'velho': o HEAD não é o da entrega", r.stdout)
        self.assertTrue(outro.exists() and velho.exists())

    def test_head_trocado_entre_a_conferencia_e_o_rename_volta_ao_nome(self):
        """A3: o HEAD vai a um commit também enviado (limpo e num ramo vivo) depois da primeira conferência; a sombra o relê
        dentro do .lixo/ e a cópia volta ao nome."""
        d = self.nova("c1")
        self.na_fila(self.linha(d))
        mod, leituras = self.modulo(), []

        def vigentes(_topo, autores=False):  # a releitura do agentes.json fica entre a primeira conferência e o rename
            leituras.append(1)
            if len(leituras) == 2:
                self.git(d, "switch", "-q", "--detach", "HEAD~")
            return set()
        rc, saida = self.no_processo(mod, branches_vigentes=vigentes)
        self.assertIn("fica 'c1': o HEAD ou o inode não é o da entrega na fila; mudou no rename e voltou ao nome 'c1'", saida)
        self.assertTrue((d / ".git").is_dir())

    def test_escrita_no_rename_diz_o_motivo_dela(self):
        """A escrita na cópia já dentro do .lixo/ a faz voltar ao nome com o motivo da sujeira, não o do HEAD."""
        d = self.nova("c1")
        self.na_fila(self.linha(d))
        mod = self.modulo()
        original = mod.mesma

        def mesma(caminho, nome, fd):
            Path(caminho, "novo").write_text("x\n")
            return original(caminho, nome, fd)
        rc, saida = self.no_processo(mod, mesma=mesma)
        self.assertIn("fica 'c1': a cópia", saida)
        self.assertIn("tem mudança ou arquivo novo (ou ignorado); ela fica; mudou no rename e voltou ao nome 'c1'", saida)
        self.assertTrue((d / "novo").exists())

    def test_proc_ilegivel_conta_como_em_uso(self):
        mod, ninguem = self.modulo(), self.fora / "ninguem"
        ninguem.mkdir()
        with mock.patch.object(mod.os, "listdir", side_effect=OSError):
            self.assertIn("não sei se está aberto", mod.em_uso(str(ninguem)) or "")
        self.assertIsNone(mod.em_uso(str(ninguem)))

    def test_commit_so_numa_ref_da_worktree_fica(self):
        """A1e: o commit que só refs/worktree/* da worktree guarda (fora do HEAD e do reflog dele) segura a cópia."""
        w = self.wt / "w1"
        self.git(self.principal, "worktree", "add", "-q", "--no-track", "-b", "melhoria/w", str(w), "origin/develop")
        sha = self.git(w, *QUEM, "commit-tree", "HEAD^{tree}", "-p", "HEAD", "-m", "só na ref").stdout.strip()
        self.git(w, "update-ref", "refs/worktree/guarda", sha)
        self.na_fila(self.linha(w))
        self.assertIn("fica 'w1': commit fora dos ramos vivos", self.soltar().stdout)
        self.assertTrue(w.exists())

    def test_linhas_fora_da_forma_nao_soltam_nada(self):
        """Cada linha só tem um defeito; sem a checagem dele, ela soltaria a c1 (T13)."""
        d = self.nova("c1")
        agora = datetime.datetime.now(datetime.timezone.utc)
        self.na_fila("não é json", json.dumps([1]), {**self.linha(d), "extra": 1}, {**self.linha(d), "v": True},
                     {**self.linha(d), "v": 2}, self.linha(d, quando=agora - datetime.timedelta(days=8)),
                     self.linha(d, quando=agora + datetime.timedelta(minutes=5)), self.linha(d, quando=datetime.datetime.now()),
                     self.linha(d, nome="c1/"))
        r = self.soltar()
        self.assertEqual(r.stdout.splitlines(), [f"forge-copia: --apagar: 0 apagadas e 0 ficam em {str(self.wt)!r}"])
        self.assertTrue(d.exists())

    def test_vale_a_linha_mais_nova_de_cada_nome(self):
        d = self.nova("c1")
        antes = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(minutes=1)
        self.na_fila(self.linha(d), self.linha(d, head="0" * 40, quando=antes))  # a velha vem depois no arquivo
        self.assertIn("apagada 'c1': entregue", self.soltar().stdout)

    def test_fila_que_nao_e_arquivo_regular_recusa(self):
        d = self.nova("c1")
        os.mkfifo(self.wt / ".soltar.jsonl")
        self.assertIn("não é arquivo regular", self.soltar(2).stderr)
        self.assertTrue(d.exists())

    def test_ls_remote_com_rc_diferente_de_0_da_none(self):
        mod, sha = self.modulo(), "a" * 40

        class Falso:
            pid, returncode = 0, 1

            def __init__(self, *_a, **_k):
                pass

            def communicate(self, timeout=None):
                return f"{sha}\trefs/heads/develop\n".encode(), None
        with mock.patch.object(mod.subprocess, "Popen", Falso):
            self.assertIsNone(mod.ramos_vivos(str(self.principal)))
            Falso.returncode = 0
            self.assertEqual(mod.ramos_vivos(str(self.principal)), [sha])

    def test_fila_que_e_link_ou_grande_recusa_e_nada_sai(self):
        d = self.nova("c1")
        alvo = self.fora / "fila"
        alvo.write_text(json.dumps(self.linha(d)) + "\n")
        self.wt.joinpath(".soltar.jsonl").symlink_to(alvo)
        self.assertIn("é link", self.soltar(2).stderr)
        self.wt.joinpath(".soltar.jsonl").unlink()
        self.na_fila(self.linha(d), " " * 70000)
        self.assertIn("passa de 65536", self.soltar(2).stderr)
        self.assertTrue(d.exists())

    def test_no_sandbox_recusa_e_nada_sai(self):
        d = self.nova("c1")
        self.na_fila(self.linha(d))
        self.env["SANDBOX_RUNTIME"] = "1"
        self.assertIn("fora do sandbox", self.soltar(2).stderr)
        self.assertTrue(d.exists())

    def test_estado_por_link_ou_no_allowwrite_recusa(self):
        d = self.nova("c1")
        self.na_fila(self.linha(d))
        (self.fora / "estado-real").mkdir()
        (self.fora / "estado-link").symlink_to(self.fora / "estado-real")
        self.env["XDG_STATE_HOME"] = str(self.fora / "estado-link")
        self.assertIn("passa por link", self.soltar(2).stderr)
        self.env["XDG_STATE_HOME"] = str(self.pasta / "estado")  # dentro do ~/.forge-contrib
        self.assertIn("cruza o que o sandbox escreve", self.soltar(2).stderr)
        self.assertTrue(d.exists())

    def test_principal_com_config_onde_o_sandbox_escreve_recusa(self):
        d = self.nova("c1")
        self.na_fila(self.linha(d))
        self.assertIn("config do principal", self.soltar(2, cwd=self.origem).stderr)  # o origem fica no ~/.forge-contrib
        self.assertTrue(d.exists())

    def test_ls_remote_falho_recusa_e_nada_sai(self):
        d = self.nova("c1")
        self.na_fila(self.linha(d))
        self.git(self.principal, "remote", "set-url", "origin", str(self.fora / "nao-existe.git"))
        self.assertIn("ls-remote do origin falhou", self.soltar(2).stderr)
        self.assertTrue(d.exists())

    def test_ls_remote_acima_do_teto_ou_fora_da_forma_da_none(self):
        mod = self.modulo()
        with mock.patch.dict(os.environ, self.env, clear=True):
            self.assertTrue(mod.ramos_vivos(str(self.principal)))
            with mock.patch.object(mod, "TETO_REDE_S", 0.0001):
                self.assertIsNone(mod.ramos_vivos(str(self.principal)))
            with mock.patch.object(mod, "VIVO", mod.re.compile("nada")):
                self.assertIsNone(mod.ramos_vivos(str(self.principal)))

    def test_opcoes_fora_do_varrer_ou_com_enviadas_recusam(self):
        for argv in (("varrer", "--apagar", "--entregues", "--enviadas"), ("varrer", "--seco", "--entregues"),
                     ("limpar", str(self.wt / "x"), "--entregues")):
            r = self.copia(*argv, cwd=self.principal)
            self.assertEqual(r.returncode, 2, r.stderr)
            self.assertIn("--entregues é só do varrer", r.stderr)

    def test_sem_pr_mesclado_nem_gh_na_copia(self):
        """S1 da segurança (A1): a worktree com commit só local, a branch fora do origin, fica sem que o gh rode."""
        w = self.wt / "w2"
        self.git(self.principal, "worktree", "add", "-q", "--no-track", "-b", "melhoria/so-local", str(w), "origin/develop")
        self.git(w, *QUEM, "commit", "-q", "--allow-empty", "-m", "local")
        self.na_fila(self.linha(w))
        self.assertIn("fica 'w2': a cópia", self.soltar().stdout)
        self.assertTrue(w.exists())

    def test_config_trocada_depois_da_conferencia_nao_roda_na_copia(self):
        """S2 da segurança (A1): a config da cópia ganha um uploadpack logo depois do config_da_copia; nenhum git com rede roda nela."""
        d, marca = self.nova("c1", "melhoria/so-local", enviar=False), self.fora / "MARCA"
        script = self.fora / "upload"
        script.write_text(f'#!/bin/sh\ntouch "{marca}"\nexec git-upload-pack "$@"\n')
        script.chmod(0o755)
        self.na_fila(self.linha(d))
        mod = self.modulo()
        original = mod.config_da_copia

        def config_da_copia(g):
            r = original(g)
            self.git(d, "config", "remote.origin.url", str(self.remoto))
            self.git(d, "config", "remote.origin.uploadpack", str(script))
            return r
        rc, saida = self.no_processo(mod, config_da_copia=config_da_copia)
        self.assertIn("fica 'c1': a cópia", saida)
        self.assertFalse(marca.exists(), "um git com rede rodou com a config da cópia")
        self.assertFalse(self.gh_rodou.exists(), "o --entregues rodou o gh")
        self.assertTrue(d.exists())

    def test_commit_durante_a_conferencia_fica_sem_gh(self):
        """A1 da segurança nas duas conferidas do remover: o commit só local feito depois do avaliar (antes da 1.ª, pelo
        config_da_copia, ou antes da troca de nome, pelo agentes.json) segura a cópia sem o gh; a branch dela não está no origin."""
        for gancho in ("config_da_copia", "branches_vigentes"):
            d = self.wt / f"c-{gancho}"
            r = self.copia("clone", str(d), "--branch", f"melhoria/{gancho}", "--origem", str(self.principal), cwd=self.principal)
            self.assertEqual(r.returncode, 0, r.stderr)  # o HEAD é o da develop: limpa e num ramo vivo
            self.na_fila(self.linha(d))
            mod = self.modulo()
            original, chamadas = getattr(mod, gancho), []

            def no_meio(*a, _o=original, _c=chamadas, _d=d, **k):
                _c.append(1)
                if len(_c) == (3 if gancho == "config_da_copia" else 2):  # o 2.º config_da_copia é o do avaliar (A6)
                    self.git(_d, *QUEM, "commit", "-q", "--allow-empty", "-m", "no meio")
                return _o(*a, **k)
            rc, saida = self.no_processo(mod, **{gancho: no_meio})
            self.assertIn(f"fica 'c-{gancho}': a cópia", saida)
            self.assertFalse(self.gh_rodou.exists(), f"o --entregues rodou o gh ({gancho})")
            self.assertTrue(d.exists())

    def test_filtro_posto_depois_da_conferencia_nao_roda(self):
        """S3 da segurança (A6): o filter.x.clean e o info/attributes da cópia, postos logo depois de cada leitura da config,
        com o arq.txt de mtime adiantado; o status roda pela sombra, que não lê nenhum dos dois."""
        d, marca = self.nova("c1"), self.fora / "MARCA"
        (d / "arq.txt").write_text("x\n")
        self.git(d, "add", "arq.txt")
        self.git(d, *QUEM, "commit", "-q", "-m", "arq")
        self.git(d, "push", "-q", "origin", "HEAD:refs/heads/melhoria/x")
        self.na_fila(self.linha(d))
        script = self.fora / "limpo"
        script.write_text(f'#!/bin/sh\ntouch "{marca}"\ncat\n')
        script.chmod(0o755)
        mod = self.modulo()
        original, lida = mod.config_da_copia, []

        def config_da_copia(g):  # a troca logo depois de cada leitura: toda leitura vê a config de antes
            if not lida:
                lida.append(original(g))
                self.git(d, "config", "filter.x.clean", str(script))
                (d / ".git" / "info").mkdir(exist_ok=True)
                (d / ".git" / "info" / "attributes").write_text("* filter=x\n")
                os.utime(d / "arq.txt", (time.time() + 5,) * 2)
            return lida[0]
        self.no_processo(mod, config_da_copia=config_da_copia)
        self.assertEqual(len(lida), 1)
        self.assertFalse(marca.exists(), "o filtro clean da config da cópia rodou fora do sandbox")

    def test_submodulo_com_filtro_fica_sem_rodar_o_filtro(self):
        """S4 da segurança (A6): o submódulo embutido com filter.x.clean na config dele, sem corrida; o gitlink segura a cópia
        antes de qualquer status."""
        d, marca = self.nova("c1"), self.fora / "MARCA"
        sub = d / "sub"
        sub.mkdir()
        self.git(sub, "init", "-q")
        (sub / "a.txt").write_text("a\n")
        self.git(sub, "add", "a.txt")
        self.git(sub, *QUEM, "commit", "-q", "-m", "a")
        self.git(d, "add", "sub")
        self.git(d, *QUEM, "commit", "-q", "-m", "gitlink")
        self.git(d, "push", "-q", "origin", "HEAD:refs/heads/melhoria/x")
        script = self.fora / "limpo"
        script.write_text(f'#!/bin/sh\ntouch "{marca}"\ncat\n')
        script.chmod(0o755)
        self.git(sub, "config", "filter.x.clean", str(script))
        (sub / ".git" / "info").mkdir(exist_ok=True)
        (sub / ".git" / "info" / "attributes").write_text("* filter=x\n")
        os.utime(sub / "a.txt", (time.time() + 5,) * 2)
        self.na_fila(self.linha(d))
        saida = self.soltar().stdout
        self.assertIn("fica 'c1': a cópia", saida)
        self.assertNotIn("mudou durante", saida)  # segura já no avaliar, antes do remover
        self.assertFalse(marca.exists(), "o filtro do submódulo rodou fora do sandbox")
        self.assertTrue(d.exists())

    def test_gitlink_entre_ls_files_e_status_nao_roda_o_filtro(self):
        """S5 da segurança (A6, bug docs/qa/bugs/v049-copia-entregues-gitlink-entre-ls-files-e-status.md): o gitlink do repo
        embutido com filter.x.clean entra no índice logo depois do ls-files --stage do conferida do avaliar (rede=None); o status
        da sombra não desce ao submódulo e a cópia fica pelo gitlink."""
        d, marca = self.nova("c1"), self.fora / "MARCA"
        sub = d / "sub"
        sub.mkdir()
        self.git(sub, "init", "-q")
        (sub / "a.txt").write_text("a\n")
        self.git(sub, "add", "a.txt")
        self.git(sub, *QUEM, "commit", "-q", "-m", "a")
        script = self.fora / "limpo"
        script.write_text(f'#!/bin/sh\ntouch "{marca}"\ncat\n')
        script.chmod(0o755)
        self.git(sub, "config", "filter.x.clean", str(script))
        (sub / ".git" / "info").mkdir(exist_ok=True)
        (sub / ".git" / "info" / "attributes").write_text("* filter=x\n")
        os.utime(sub / "a.txt", (time.time() + 5,) * 2)
        self.na_fila(self.linha(d))
        mod = self.modulo()
        original, posto = mod.ler, []

        def ler(cmd, cwd=None):
            r = original(cmd, cwd)
            if not posto and "ls-files" in cmd and "--stage" in cmd:  # o 1.º é o do conferida do avaliar
                posto.append(1)
                self.git(d, "add", "sub")
            return r
        rc, saida = self.no_processo(mod, ler=ler)
        self.assertEqual(posto, [1])
        self.assertIn("fica 'c1': a cópia", saida)
        self.assertFalse(marca.exists(), "o filtro do submódulo rodou fora do sandbox")
        self.assertTrue(d.exists())

    def test_sombra_sem_o_gitdir_no_avaliar_fica(self):
        """A6: a sombra que não monta (o .git da worktree fora do comum, trocado depois do commondir) segura a cópia no avaliar,
        sem git nenhum nela."""
        w = self.wt / "w1"
        self.git(self.principal, "worktree", "add", "-q", "--no-track", "-b", "melhoria/w", str(w), "origin/develop")
        self.na_fila(self.linha(w))
        mod = self.modulo()

        @contextlib.contextmanager
        def sem_sombra(*_a):
            yield None
        rc, saida = self.no_processo(mod, sombra=sem_sombra)
        self.assertEqual(rc, 0)
        self.assertIn(f"fica 'w1': o .git da worktree {w} não aponta para o principal", saida)
        self.assertTrue(w.exists())

    def test_ls_remote_so_por_https_ou_ssh(self):
        """A5: o código deixa só https e ssh; o remoto nu local (file) dos testes entra pelo copia desta classe."""
        d = self.nova("c1")
        self.na_fila(self.linha(d))
        r = Base.copia(self, "varrer", "--apagar", "--entregues", cwd=self.principal)
        self.assertEqual(r.returncode, 2, r.stderr + r.stdout)
        self.assertIn("ls-remote do origin falhou", r.stderr)
        self.assertTrue(d.exists())

    def test_head_fora_de_sha40_ou_marca_sem_int_nao_solta(self):
        """A4: head sha40 minúsculo e dev e ino inteiros; cada linha só tem esse defeito."""
        d = self.nova("c1")
        base = self.linha(d)
        self.na_fila({**base, "head": base["head"].upper()}, {**base, "dev": float(base["dev"])},
                     {**base, "ino": float(base["ino"])}, {**base, "head": [base["head"]]})
        r = self.soltar()
        self.assertEqual(r.stdout.splitlines(), [f"forge-copia: --apagar: 0 apagadas e 0 ficam em {str(self.wt)!r}"])
        self.assertTrue(d.exists())

    def test_rmtree_falho_grava_o_desfecho_falhou(self):
        """A2 do QA e A4 do review: a tentativa sem a remoção ganha o par `falhou: <motivo>` no limpeza.jsonl."""
        d = self.nova("c1")
        self.na_fila(self.linha(d))
        mod = self.modulo()
        rmtree = mod.shutil.rmtree

        def falha_no_lixo(caminho, **kw):  # só o rmtree da cópia, pelo fd do .lixo; o da sombra segue
            if kw.get("dir_fd") is not None:
                raise PermissionError(13, "sem permissão")
            return rmtree(caminho, **kw)
        with mock.patch.object(mod.shutil, "rmtree", side_effect=falha_no_lixo):
            rc, saida = self.no_processo(mod)
        self.assertEqual(rc, 1)
        self.assertIn("fica 'c1': não consegui apagar", saida)
        desfechos = [json.loads(x)["desfecho"] for x in self.registro.read_text().splitlines()]
        self.assertEqual(desfechos, ["tentativa", "falhou: não consegui apagar (sem permissão)"])

    def copia(self, *a, cwd=None):
        """O forge-copia com o protocolo file a mais, só neste teste (A5): o origin daqui é um remoto nu local."""
        carga = (proc_legivel.CARGA + "from apoio_carregar import carregar\n"
                 f"m = carregar('forge_copia', {str(BIN)!r})\n"
                 "m.PROTOCOLOS += ':file'\nsys.exit(m.main(sys.argv[1:]))")
        return subprocess.run([sys.executable, "-I", "-c", carga, *a], cwd=cwd or self.origem, env=self.env,
                              capture_output=True, text=True)

    def modulo(self):
        mod = carregar("forge_copia_entregues", BIN)
        mod.PROTOCOLOS += ":file"  # A5: o file só no teste
        return mod

    def no_processo(self, mod, **trocas):
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.principal)
        saida = []
        with mock.patch.dict(os.environ, self.env, clear=True), mock.patch("builtins.print", lambda *a, **_: saida.append(" ".join(map(str, a)))):
            travas, travar = [], mod.travar
            with mock.patch.multiple(mod, **trocas, travar=lambda: travas.append(travar()) or travas[-1]):
                rc = mod.main(["varrer", "--apagar", "--entregues"])
            for fd in travas:  # a trava sai com a varredura, como no processo
                if fd is not None:
                    os.close(fd)
        return rc, "\n".join(saida)


ID, OUTRO = "a" + "1" * 16, "a" + "2" * 16
FORA_DO_PRAZO = 200 * 3600  # passa do expiracao_horas padrão (2 h)
ENTREGUES = ["varrer", "--apagar", "--entregues"]


def estado(autores, lapides=None):
    return {"agentes": [], "lapides": lapides or [], "autores": autores}


def autor(aid=ID, branch="melhoria/x", atras=60):
    return {"id": aid, "desde": time.time() - atras, "escrita": [branch]}


class Autores(unittest.TestCase):
    """COPIA-APAGA-AO-ENVIAR, M14 do A14 (corte P5a, v049 E1.3217): no `varrer --apagar --entregues`, a branch de um autor de
    `autores` do agentes.json (H2-AUTOR-FICA-ATE-O-MERGE) dentro do prazo e sem lápide segura a cópia; `autores` fora da forma
    segura; com lápide ou fora do prazo, a cópia sai. O varrer do fechar (sem --entregues) não lê `autores`. O origin é um remoto
    nu local, o principal fica fora da pasta das cópias, o gh é um falso que não pode rodar, sem SANDBOX_RUNTIME nem token herdado
    e com HOME e XDG_STATE_HOME temporários (AR-4)."""
    def setUp(self):
        proc_legivel.ligar(self)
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
        carga = (proc_legivel.CARGA + "from apoio_carregar import carregar\n"
                 f"m = carregar('forge_copia', {str(BIN)!r})\n"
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
                 "escrita que não é lista": estado([{**autor(), "escrita": "melhoria/x"}]),
                 # o json do Python aceita NaN e -Infinity; sem o isfinite, `agora - desde < prazo` é falso e a cópia sairia
                 "desde NaN": estado([{**autor(), "desde": float("nan")}]),
                 "desde -inf": estado([{**autor(), "desde": float("-inf")}]),
                 # a parte boa aponta outra branch: sem a guarda sobre cada item, o registro valeria e a cópia sairia
                 "escrita com item não string": estado([{**autor(), "escrita": ["melhoria/outra", 1]}])}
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
        mod = carregar("forge_copia_autores", BIN)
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
        original = carregar("forge_copia_autores_real", BIN).branches_vigentes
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
