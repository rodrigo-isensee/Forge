"""bin/forge-copia: parar a ferramenta para os processos dela, e o ensaio da limpeza não grava nada (COPIA-SIGTERM-LS-REMOTE e
COPIA-SECO-NAO-GRAVA, v052 E900.980).

O sinal vai a um forge-copia de verdade, com o git preso num servidor local que aceita a conexão e nunca responde. O ensaio é comparado
com a rodada real na mesma cópia. Só cópias fictícias, em pasta temporária; o gh e o origin são falsos."""
import os
import shutil
import signal
import socket
import subprocess
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import proc_legivel  # noqa: E402
import test_forge_copia as copia  # noqa: E402  (pelo módulo: a classe importada pelo nome rodaria aqui de novo)
import test_forge_copia_varrer as varrer  # noqa: E402
from ambiente_git import remoto_sem_manutencao  # noqa: E402
from apoio_carregar import carregar  # noqa: E402

COBRE = ("bin/forge-copia",)
QUEM = ("-c", "user.name=t", "-c", "user.email=t@t")
MOD = carregar("forge_copia_ensaio_e_sinal", varrer.BIN)


def ate(condicao, prazo=30):
    """Espera `condicao()` valer; devolve o último valor dela."""
    fim = time.monotonic() + prazo
    while not (valor := condicao()) and time.monotonic() < fim:
        time.sleep(0.05)
    return valor


def tabela():
    """{pid: linha de comando} dos processos vivos, pelo número que o kill deste processo entende (no sandbox, o /proc dá o de fora)."""
    def campo(pid, nome):
        return next(l.split()[1:] for l in Path(f"/proc/{pid}/status").read_text(errors="replace").splitlines() if l.startswith(nome + ":"))
    nivel, achados = len(campo("self", "NSpid")) - 1, {}
    for pid in filter(str.isdigit, os.listdir("/proc")):
        try:
            if campo(pid, "State")[0] not in "ZX":
                achados[int(campo(pid, "NSpid")[nivel])] = Path(f"/proc/{pid}/cmdline").read_bytes().decode("utf-8", "replace")
        except (OSError, IndexError, StopIteration):  # sumiu no meio, ou é de fora do espaço deste processo
            continue
    return achados


def vivo(pid):
    return pid in tabela()


class Sinal(varrer.BaseVarrer):
    def setUp(self):
        super().setUp()
        self.env.update(NO_PROXY="*", no_proxy="*")
        self.pids = self.home.parent / "pids"

    def presos(self, texto):
        """Os pids vivos com `texto` na linha de comando."""
        return [pid for pid, linha in tabela().items() if texto in linha]

    def servidor_mudo(self):
        """O endereço de um origin que aceita a conexão e nunca responde: o ls-remote fica preso com os processos dele."""
        s = socket.create_server(("127.0.0.1", 0))
        self.addCleanup(s.close)
        return f"https://127.0.0.1:{s.getsockname()[1]}/a/b.git"

    def com_commit_local(self, url=None):
        """A cópia com commit fora da origem: o limpar vai perguntar ao origin."""
        d = self.novo("c1")
        self.git(d, *QUEM, "commit", "-q", "--allow-empty", "-m", "local")
        for repo in (d, self.origem) if url else ():
            self.git(repo, "remote", "set-url", "origin", url)
        return d

    def git_que_prende(self, corpo):
        """Um `git` no PATH que roda `corpo` no ls-remote e, no resto, é o de verdade."""
        falso = self.home.parent / "falsos" / "git"
        falso.write_text(f'#!/bin/sh\ncase " $* " in *" ls-remote "*)\n{corpo}\n;; esac\nexec {shutil.which("git")} "$@"\n')
        falso.chmod(0o755)

    def abrir(self, *args, cwd=None, **mais):
        p = subprocess.Popen(["python3", *proc_legivel.programa(varrer.BIN), *args], cwd=cwd or self.origem, env=self.env,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True, **mais)
        self.addCleanup(p.wait)
        self.addCleanup(p.kill)
        return p

    def matar_depois(self, pids):
        """O que o teste deixou preso (só no vermelho) sai no fim."""
        for pid in pids:
            self.addCleanup(lambda pid=pid: vivo(pid) and os.kill(pid, signal.SIGKILL))

    def test_parar_encerra_o_git_preso_e_so_ele(self):
        url = self.servidor_mudo()
        d = self.com_commit_local(url)
        vizinho = subprocess.Popen(["/bin/sh", "-c", "sleep 300; :", url], start_new_session=True)  # de outro dono, com o mesmo texto
        self.addCleanup(vizinho.wait)
        self.addCleanup(lambda: os.killpg(vizinho.pid, signal.SIGKILL))
        for sinal in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
            with self.subTest(sinal=sinal):
                p = self.abrir("limpar", str(d))
                nossos = ate(lambda: [x for x in self.presos(url) if x != vizinho.pid])
                self.assertTrue(nossos, "a sonda armada: o git preso no servidor mudo")
                self.matar_depois(nossos)
                p.send_signal(sinal)
                self.assertEqual(p.wait(30), -sinal, "o motivo da saída é o sinal recebido")
                self.assertEqual([x for x in self.presos(url) if x != vizinho.pid], [])
                self.assertTrue(vivo(vizinho.pid))
                self.assertTrue(d.is_dir())

    def test_o_git_em_sessao_propria_do_entregues_tambem_para(self):
        url, principal = self.servidor_mudo(), self.home.parent / "principal"  # o --entregues recusa o principal na pasta das cópias
        self.git(self.home, "clone", "-q", str(self.origem), str(principal))
        self.git(principal, "remote", "set-url", "origin", url)
        self.env.pop("SANDBOX_RUNTIME", None)  # só aqui, em pasta descartável
        p = self.abrir("varrer", "--apagar", "--entregues", cwd=principal)
        nossos = ate(lambda: self.presos(url) or p.poll() is not None)
        self.assertIsNot(nossos, True, "o --entregues recusou antes do ls-remote")
        self.matar_depois(nossos)
        p.send_signal(signal.SIGTERM)
        self.assertEqual(p.wait(30), -signal.SIGTERM)
        self.assertEqual(self.presos(url), [])

    def preso_no_falso(self, corpo):
        """O limpar preso no `git` falso, que grava o pid a vigiar; devolve (processo, pid)."""
        d = self.com_commit_local()
        self.git_que_prende(corpo)
        p = self.abrir("limpar", str(d))
        self.assertTrue(ate(lambda: self.pids.exists() and self.pids.read_text().endswith("\n")), "a sonda armada")
        pid = int(self.pids.read_text())
        self.matar_depois([pid])
        return p, pid

    def test_quem_ignora_o_pedido_morre_no_prazo(self):
        p, pid = self.preso_no_falso(f"trap '' TERM; echo $$ > {self.pids}; while :; do sleep 1; done")
        inicio = time.monotonic()
        p.send_signal(signal.SIGTERM)
        self.assertEqual(p.wait(30), -signal.SIGTERM)
        self.assertFalse(vivo(pid))
        self.assertGreaterEqual(time.monotonic() - inicio, MOD.PRAZO_PARAR_S)

    def test_o_pedido_vem_antes_da_forca_e_uma_vez_so(self):
        """O git que recebe o TERM apaga o arquivo temporário dele: quem trata o pedido termina a própria limpeza."""
        feito = self.home.parent / "feito"
        p, pid = self.preso_no_falso(f"trap 'echo t >> {feito}; sleep 1; echo fim >> {feito}; exit 1' TERM; echo $$ > {self.pids}\n"
                                     "while :; do sleep 0.1; done")
        p.send_signal(signal.SIGTERM)
        self.assertEqual(p.wait(30), -signal.SIGTERM)
        self.assertEqual(feito.read_text(), "t\nfim\n")
        self.assertFalse(vivo(pid))

    def test_o_neto_que_perdeu_o_pai_tambem_para(self):
        p, pid = self.preso_no_falso(f"sh -c 'sleep 300 & echo $! > {self.pids}'; exec sleep 300")
        p.send_signal(signal.SIGTERM)
        self.assertEqual(p.wait(30), -signal.SIGTERM)
        self.assertFalse(vivo(pid))

    def test_sinal_ignorado_por_quem_chamou_segue_ignorado(self):
        p, pid = self.preso_no_falso(f"echo $$ > {self.pids}; exec sleep 300")
        p.send_signal(signal.SIGTERM)
        p.wait(30)
        self.pids.unlink()
        p = self.abrir("limpar", str(self.wt / "c1"), preexec_fn=lambda: signal.signal(signal.SIGHUP, signal.SIG_IGN))  # o nohup
        self.assertTrue(ate(lambda: self.pids.exists() and self.pids.read_text().endswith("\n")), "a sonda armada")
        self.matar_depois([int(self.pids.read_text())])
        p.send_signal(signal.SIGHUP)
        time.sleep(1)
        self.assertIsNone(p.poll())
        p.send_signal(signal.SIGTERM)
        self.assertEqual(p.wait(30), -signal.SIGTERM)

    def test_so_o_filho_vivo_conta_e_sem_proc_ninguem(self):
        filho, morto = subprocess.Popen(["sleep", "300"]), subprocess.Popen(["true"])
        self.addCleanup(morto.wait)
        self.addCleanup(filho.wait)
        self.addCleanup(filho.kill)
        self.assertTrue(ate(lambda: morto.pid not in tabela()))
        achados = MOD.abertos()
        self.assertIn(filho.pid, achados)
        self.assertNotIn(morto.pid, achados, "o morto que ninguém recolheu não segura o prazo")
        self.assertNotIn(os.getpid(), achados)
        with mock.patch.object(MOD.os, "readlink", side_effect=FileNotFoundError):
            self.assertEqual(MOD.abertos(), [])

    def test_o_numero_do_proc_de_fora_vira_o_daqui(self):
        """No sandbox o /proc numera pelo espaço de fora: vale a coluna do NSpid deste processo, também para quem está num mais fundo."""
        fichas = {"self": "State:\tS\nPPid:\t1\nNSpid:\t70\t4\n", "70": "State:\tS\nPPid:\t1\nNSpid:\t70\t4\n",
                  "71": "State:\tS\nPPid:\t70\nNSpid:\t71\t5\n", "72": "State:\tS\nPPid:\t71\nNSpid:\t72\t6\t1\n",
                  "73": "State:\tZ\nPPid:\t70\nNSpid:\t73\t7\n", "74": "State:\tS\nPPid:\t1\nNSpid:\t74\n", "75": "lixo\n"}
        with mock.patch.object(MOD.os, "readlink", return_value="70"), mock.patch.object(MOD.os, "listdir", return_value=[*fichas, "76"]), \
                mock.patch.object(MOD.Path, "read_text", autospec=True, side_effect=lambda c, **_: fichas[c.parent.name] if
                                  c.parent.name in fichas else (_ for _ in ()).throw(FileNotFoundError())):
            self.assertEqual(sorted(MOD.abertos()), [5, 6])

    def parar_sem_matar(self, *rodadas):
        """O `parar` no processo, com `rodadas` como o que o `abertos` acha em cada volta (a última se repete); devolve os sinais dados.
        O processo que já saiu (o kill falha) não interrompe."""
        dados, fila = [], list(rodadas)

        def kill(pid, sinal):
            dados.append((pid, sinal))
            raise ProcessLookupError
        with mock.patch.object(MOD, "abertos", side_effect=lambda: fila.pop(0) if len(fila) > 1 else fila[0]), \
                mock.patch.object(MOD.os, "kill", side_effect=kill), mock.patch.object(MOD, "PRAZO_PARAR_S", 0.3), \
                self.assertRaises(KeyboardInterrupt):
            MOD.parar(signal.SIGINT)
        return dados

    def test_um_pedido_por_processo_e_a_forca_tem_fim(self):
        dados = self.parar_sem_matar([11], [11, 12])
        self.assertEqual([d for d in dados if d[1] == signal.SIGTERM], [(11, signal.SIGTERM), (12, signal.SIGTERM)])
        self.assertEqual(dados[-1], (12, signal.SIGKILL))

    def test_sem_processo_aberto_a_saida_nao_espera(self):
        with mock.patch.object(MOD.time, "sleep") as dormiu:
            self.assertEqual(self.parar_sem_matar([]), [])
        dormiu.assert_not_called()

    def test_sem_prctl_os_sinais_ainda_sao_tratados(self):
        with mock.patch.object(MOD.ctypes, "CDLL", side_effect=OSError), mock.patch.object(MOD.signal, "signal") as ligou, \
                mock.patch.object(MOD.signal, "getsignal", return_value=signal.SIG_DFL):
            MOD.ligar_parada()
        self.assertEqual([c.args for c in ligou.call_args_list],
                         [(s, MOD.parar) for s in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT)])

    def test_o_com_teto_da_base_segue_dono_do_sinal_e_devolve_o_tratador(self):
        roteiro = f"""import os, signal, sys
sys.path.insert(0, {str(Path(__file__).resolve().parent)!r})
from apoio_carregar import carregar
m = carregar("forge_copia_com_teto", {str(varrer.BIN)!r})
m.ligar_parada()
try:
    m.com_teto(["/bin/sh", "-c", f"kill -TERM {{os.getpid()}}; exec sleep 300"], 60)
finally:
    print(signal.getsignal(signal.SIGTERM) is m.parar, flush=True)
"""
        r = subprocess.run([sys.executable, "-B", "-I", "-c", roteiro], env=self.env, capture_output=True, text=True, timeout=60)
        self.assertEqual((r.returncode, r.stdout), (128 + signal.SIGTERM, "True\n"), r.stderr)


class Ensaio(varrer.BaseVarrer):
    mesclado = copia.Limpar.mesclado

    def pr_mesclado(self):
        d = self.novo("c1")
        self.mesclado(d)
        return self.envelhecer(d)

    def lado_a_lado(self, d, sai, motivo=""):
        """O --seco do limpar e o do varrer não mudam nada (nem objeto nem ref), e a rodada real, na mesma cópia, dá o mesmo veredito."""
        refs, antes = self.git(d, "for-each-ref").stdout, self.retrato()
        seco = self.copia("limpar", str(d), "--seco")
        self.assertEqual(self.retrato() - antes, set())
        linha = self.varrer()[d.name]  # confere também o retrato
        self.assertEqual((self.git(d, "for-each-ref").stdout, self.retrato()), (refs, antes))
        real = self.copia("limpar", str(d))
        self.assertEqual((seco.returncode, real.returncode), (0, 0) if sai else (2, 2), seco.stderr + real.stderr)
        self.assertEqual((linha.startswith("sairia "), d.exists()), (sai, not sai), linha)
        if not sai:
            self.assertEqual(seco.stderr, real.stderr)
            self.assertIn(motivo, seco.stderr)
            self.assertIn(motivo, linha)

    def test_pr_mesclado_sai_nos_dois_e_o_ensaio_nao_grava(self):
        self.lado_a_lado(self.pr_mesclado(), True)

    def test_commit_alem_do_pr_fica_nos_dois(self):
        d = self.pr_mesclado()
        self.git(d, *QUEM, "commit", "-q", "--allow-empty", "-m", "depois do merge")
        self.lado_a_lado(self.envelhecer(d), False, "commit fora da origem")

    def test_commit_so_no_reflog_que_o_pr_contem_sai_nos_dois(self):
        """O HEAD voltou um commit: o que só o reflog guarda está no PR, e só os objetos dele dizem isso."""
        d = self.pr_mesclado()
        self.git(d, *QUEM, "commit", "-q", "--allow-empty", "-m", "mais um")
        self.git(d, "push", "-q", "--force", "origin", "HEAD:refs/pull/7/head")
        self.git(d, "reset", "-q", "--hard", "HEAD~1")
        self.lado_a_lado(self.envelhecer(d), True)

    def test_pr_sem_o_ref_no_origin_fica_nos_dois(self):
        d = self.pr_mesclado()
        self.mesclados.write_text("8 false\n")
        self.lado_a_lado(d, False, "commit fora da origem")

    def test_mudanca_nao_salva_fica_nos_dois(self):
        d = self.pr_mesclado()
        (d / "novo").write_text("x\n")
        self.lado_a_lado(d, False, "mudança ou arquivo novo")

    def test_repositorio_aninhado_estragado_da_o_mesmo_motivo_nos_dois(self):
        """O status decide pela pasta de objetos se o `.git` aninhado é um repositório: a do ensaio não pode entrar nessa conta."""
        d = self.pr_mesclado()
        (d / ".git" / "info" / "exclude").write_text("dados\n")
        self.git(d, "init", "-q", "dados")
        self.git(d / "dados", *QUEM, "commit", "-q", "--allow-empty", "-m", "c")
        shutil.rmtree(d / "dados" / ".git" / "objects")
        self.lado_a_lado(d, False, "fica")

    def test_refspec_da_config_nao_cria_ref_no_ensaio(self):
        d = self.pr_mesclado()
        self.git(d, "config", "--add", "remote.origin.fetch", "+refs/pull/*/head:refs/remotes/pr/*")
        self.lado_a_lado(d, True)

    def test_worktree_de_pr_mesclado_nao_grava_no_principal(self):
        """Os objetos da worktree são os do principal; aqui o origin é outro repositório, com o PR um commit além."""
        nu, d = self.fora / "nu.git", self.wt / "w1"
        self.assertEqual(self.copia("worktree", str(d), "--branch", "melhoria/x").returncode, 0)
        self.git(self.origem, "clone", "-q", "--bare", ".", str(nu))
        remoto_sem_manutencao(nu)
        self.git(self.origem, "remote", "set-url", "origin", str(nu))
        self.git(d, *QUEM, "commit", "-q", "--allow-empty", "-m", "da worktree")
        self.git(d, "push", "-q", "origin", "HEAD:refs/pull/7/head")
        alem = self.git(nu, *QUEM, "commit-tree", "refs/pull/7/head^{tree}", "-p", "refs/pull/7/head", "-m", "pr").stdout.strip()
        self.git(nu, "update-ref", "refs/pull/7/head", alem)
        self.git(nu, "update-ref", "-d", "refs/heads/melhoria/x")
        self.estados.write_text("MERGED false\n")
        self.mesclados.write_text("7 false\n")
        self.lado_a_lado(self.envelhecer(d), True)

    def test_a_pasta_do_ensaio_some_no_fim(self):
        d, pasta = self.pr_mesclado(), self.home.parent / "tmp"
        pasta.mkdir()
        self.env["TMPDIR"] = str(pasta)
        self.assertEqual(self.copia("limpar", str(d), "--seco").returncode, 0)
        self.assertEqual(os.listdir(pasta), [])

    def test_a_busca_do_pr_nao_dispara_a_limpeza_do_git(self):
        """A limpeza automática reescreveria a cópia (reflog, refs e pacotes) no meio do ensaio."""
        d, rastro = self.pr_mesclado(), self.home.parent / "rastro"
        self.git(d, "config", "maintenance.auto", "true")
        self.git(d, "config", "gc.auto", "1")
        self.env = {n: v for n, v in self.env.items() if not n.startswith(("GIT_CONFIG_COUNT", "GIT_CONFIG_KEY_", "GIT_CONFIG_VALUE_"))}
        self.env["GIT_TRACE"] = str(rastro)
        self.assertEqual(self.copia("limpar", str(d), "--seco").returncode, 0)
        self.assertIn("--no-write-fetch-head", rastro.read_text())
        self.assertNotIn("maintenance run", rastro.read_text())


if __name__ == "__main__":
    unittest.main()
