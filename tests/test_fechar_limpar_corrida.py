"""bin/forge-fechar --limpar: o que alguém escreve na cópia entre a conferência e a remoção não se perde (LIMPAR-CORRIDA, v052 E900.752).
Só cópias fictícias, no HOME temporário de `test_fechar.Fechar`; o git, o find e o gh são os falsos dos testes vizinhos."""
import shlex
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import proc_legivel  # noqa: E402
import test_fechar_limpar_clone as vizinho  # noqa: E402  (pelo módulo: a classe importada pelo nome rodaria aqui de novo)
import test_forge_fechar as ff  # noqa: E402

COBRE = ("bin/forge-fechar", "bin/forge-copia")
COPIA = Path(__file__).resolve().parent.parent / "bin" / "forge-copia"
# a leitura da conferência em que a janela abre, como padrão do bash: a última do clone e a do tempo de mudança da solta
CLONE, SOLTA = ("git", r"-C\ {}\ rev-list\ --reflog\ "), ("find", r"\ {}\ -mmin\ ")


class FecharLimparCorrida(unittest.TestCase):
    A = ff.LimparAntigos
    setUp, tearDown, git, fechar, resumo, clone = A.setUp, A.tearDown, A.git, A.fechar, A.resumo, A.clone
    mesclado, limpar, wt, velho, embrulhar = A.mesclado, A.limpar, A.wt, A.velho, vizinho.LimparCloneNaoListado.embrulhar

    def na_janela(self, leitura, *acoes):
        """O --limpar com cada `(cópia, bash)` rodado uma vez, logo depois dessa leitura na cópia (caminho ou padrão)."""
        self.embrulhar(leitura[0], "\n".join(
            f'if [[ " $* " == *{leitura[1].format(d)}* ]] && mkdir "$ESTADO/janela{i}" 2>/dev/null; then\n'
            f'PATH="${{PATH#*:}}"; {leitura[0]} "$@"; rc=$?; ( {acao} ) >/dev/null 2>&1; exit "$rc"\nfi' for i, (d, acao) in enumerate(acoes)))
        return self.limpar()

    def soltas(self):  # pasta, log, link relativo e a sobra que não voltou ao nome; nada em wt mudou há 2 dias
        for pasta in ("sonda", ".lixo"):
            self.wt(pasta).mkdir(parents=True)
        for arquivo in ("sonda/f", "a.log", ".lixo/fica-x"):
            self.wt(arquivo).write_text("x\n")
        self.wt("atalho").symlink_to("c4")
        ff.envelhecer(self.wt(""))
        return self.wt("sonda"), self.wt("a.log")

    def test_clone_mudado_na_janela_fica_e_o_intocado_sai(self):
        arquivo, commit, branch, origin, _ = [self.clone(f"c{i}") for i in range(5)]
        antigo, _ = [self.velho(nome, "melhoria/y", nova=True) for nome in ("v0", "v1")]
        self.soltas()
        r = self.na_janela(CLONE, (arquivo, f"echo aqui > {arquivo}/escrito"), (antigo, f"echo aqui > {antigo}/escrito"),
                           (commit, f"git -C {commit} -c user.name=t -c user.email=t@t commit --allow-empty -m na-janela"),
                           (branch, f"git -C {branch} switch -c outra"), (origin, f"git -C {origin} remote set-url origin /outro"))
        self.assertEqual(sorted(p.name for p in self.wt("").iterdir()), [".lixo", "c0", "c1", "c2", "c3", "v0"], r.stderr)
        self.assertEqual([(d / "escrito").read_text() for d in (arquivo, antigo)], ["aqui\n"] * 2)
        self.assertEqual(self.git("log", "-1", "--format=%s", cwd=commit), "na-janela")
        self.assertEqual((r.returncode, self.resumo(r)[0].split()[-1]), (3, "clone=pendente"), r.stdout)
        self.assertIn(f"-C {arquivo} status", r.stdout)
        self.assertIn("apaguei 2 soltas e 1 clones", r.stdout)  # o atalho, para o clone c4, sai com ele
        for d in (arquivo, commit, branch, origin, antigo):
            self.assertIn(f"aviso: {d} mudou entre a conferência e a remoção, ou não se conferiu fora do nome; está em {d}\n", r.stderr)
        self.assertNotIn(".lixo", r.stdout + r.stderr)  # o que se manda conferir está no nome de volta
        self.assertEqual([p.name for p in self.wt(".lixo").iterdir()], ["fica-x"])

    def test_solta_mudada_na_janela_fica_e_o_nome_tomado_nao_e_sobrescrito(self):
        pasta, log = self.soltas()
        r = self.na_janela(SOLTA, (pasta, f"echo aqui > {pasta}/escrito"), (log, f"echo aqui >> {log}"),
                           (self.wt(".lixo/a.log-*"), f"echo outro > {log}"))
        self.assertTrue((pasta / "escrito").is_file(), r.stderr)
        self.assertEqual({p.read_text() for p in self.wt("").glob("a.log*")}, {"x\naqui\n", "outro\n"}, r.stderr)

    def comando_do_varrer(self):
        self.env["XDG_STATE_HOME"] = str(self.tmp / "estado-forge")  # a trava do --apagar nunca é a da máquina
        return [sys.executable, *proc_legivel.programa(COPIA), "varrer", "--apagar"]

    def test_varrer_ao_mesmo_tempo_devolve_a_copia_e_o_aviso_diz_onde(self):  # E900.757
        d, varrer = self.clone(), shlex.join(self.comando_do_varrer())
        r = self.na_janela(CLONE, (self.wt(".lixo/c1-*"), f"cd {self.wt('.lixo')}/c1-* && echo aqui > escrito; cd {self.proj}; {varrer}"))
        self.assertEqual((d / "escrito").read_text(), "aqui\n", r.stderr)
        self.assertIn(f"não se conferiu fora do nome; está em {d}\n", r.stderr)
        self.assertIn(f"-C {d} status", r.stdout)
        self.assertNotIn(".lixo", r.stdout + r.stderr)

    def test_morta_no_lixo_o_varrer_devolve_a_nao_conferida_e_termina_a_conferida(self):  # E900.757
        for conferida in (False, True):
            with self.subTest(conferida=conferida):
                self.git("branch", "-f", "melhoria/x", "origin/melhoria/x")
                d, bin2 = self.clone(), self.tmp / "bin2"
                self.embrulhar("mv", f'para="${{@: -1}}"\nif [[ "$para" == */.lixo/c1-* && "$para" {"==" if conferida else "!="} *-ok ]]; then\n'
                               '/bin/mv "$@"; echo aqui > "$para/escrito"; kill -KILL "$PPID"; exit 0\nfi')
                self.assertEqual((self.limpar().returncode, d.exists()), (-9, False))
                shutil.rmtree(bin2)
                r = subprocess.run(self.comando_do_varrer(), cwd=self.proj, env=self.env, capture_output=True, text=True, timeout=120)
                self.assertEqual((r.returncode, d.exists(), list(self.wt(".lixo").iterdir())), (0, not conferida, []), r.stdout + r.stderr)
                self.assertEqual((d / "escrito").is_file(), not conferida)
                shutil.rmtree(d, ignore_errors=True)

    def test_faxina_nao_toma_o_lixo_velho_por_solta(self):
        self.wt(".lixo").mkdir(parents=True)
        self.wt(".lixo/fica-x").write_text("x\n")
        ff.envelhecer(self.wt(""))
        r = self.limpar()
        self.assertEqual((r.returncode, self.wt(".lixo/fica-x").is_file()), (0, True), r.stderr)
        self.assertNotIn(".lixo", r.stdout + r.stderr)  # sem a guarda, ela tenta levá-lo para dentro dele mesmo e avisa

    def test_leitura_da_origin_que_falha_depois_de_imprimir_nao_solta(self):
        d = self.clone()
        vizinho.LimparCloneNaoListado.tag_com_ref_velha(self, d)
        self.embrulhar("sort", 'if [ "$*" = -u ]; then PATH="${PATH#*:}" sort -u; exit 1; fi')
        r = self.limpar()
        self.assertEqual((r.returncode, d.is_dir()), (3, True), r.stderr)

    def test_lixo_que_e_link_nada_sai(self):
        d = self.clone()
        self.wt(".lixo").symlink_to(self.estado)
        r = self.limpar()
        self.assertEqual((r.returncode, d.is_dir()), (3, True), r.stderr)
        self.assertIn(f"aviso: não levei {d} ao .lixo", r.stderr)
