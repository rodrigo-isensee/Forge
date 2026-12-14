"""VEL-MUTACAO-NO-CI (v049 E1.1907): o job de mutação das specs do diff e o agregador que o exige. O passo que lista as specs roda de verdade."""
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import sem_manutencao  # noqa: E402

CI = (Path(__file__).resolve().parent.parent / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")


def job(nome):
    m = re.search(r"^  %s:\n(.*?)(?=^  [a-z0-9-]+:\n|\Z)" % re.escape(nome), CI, re.S | re.M)
    assert m, nome
    return m.group(1)


def lista(evento, base_ref, arquivos):
    script = re.search(r"- id: lista\n.*?run: \|\n(.*?)(?=\n\n)", job("mutacao-lista"), re.S).group(1)
    script = "\n".join(l[10:] for l in script.splitlines())
    with tempfile.TemporaryDirectory() as d:
        env = sem_manutencao()
        g = lambda *a: subprocess.run(["git", "-C", d, "-c", "user.email=a@b", "-c", "user.name=a", *a], check=True, capture_output=True, env=env)
        g("init", "-q")
        (Path(d) / "x").write_text("x")
        g("add", "x")
        g("commit", "-qm", "base")
        for a in arquivos:
            (Path(d) / a).parent.mkdir(parents=True, exist_ok=True)
            (Path(d) / a).write_text("{}")
            g("add", a)
        g("commit", "-qm", "pr", "--allow-empty")
        saida = Path(d) / "out"
        env = dict(env, EVENTO=evento, BASE_REF=base_ref, GITHUB_OUTPUT=str(saida))
        subprocess.run(["bash", "-ec", script], cwd=d, env=env, check=True, capture_output=True)
        return saida.read_text().strip() if saida.exists() else ""  # script que sai sem escrever: a asserção reprova, em vez do erro de arquivo


class MutacaoNoCi(unittest.TestCase):
    def test_sem_spec_matriz_vazia_que_passa(self):  # ataque 1
        self.assertEqual(lista("pull_request", "develop", ["a.txt"]), 'matriz={"spec":[""]}')
        self.assertIn('if [ -z "$SPEC" ]; then echo "sem spec de mutação no diff: nada a provar"; exit 0; fi', job("mutacao"))  # a perna vazia passa por dentro do passo; nunca é pulada

    def test_uma_parte_por_spec_e_so_nome_valido(self):
        out = lista("pull_request", "develop", ["tests/mutantes/v1.json", "tests/mutantes/v2-2.json"])
        self.assertEqual(out, 'matriz={"spec": ["tests/mutantes/v1.json", "tests/mutantes/v2-2.json"]}')
        self.assertEqual(lista("pull_request", "homolog", ["tests/mutantes/v1.json"]), 'matriz={"spec":[""]}')

    def test_nome_descartado_reprova_em_vez_de_sumir(self):  # A3 da segurança do #1447: a perna vazia não pode esconder a spec
        for arquivo in ("tests/mutantes/b/x.json", "tests/mutantes/a b.json", "tests/mutantes/v$1.json"):
            with self.subTest(arquivo):
                with self.assertRaises(subprocess.CalledProcessError) as c:
                    lista("pull_request", "develop", ["tests/mutantes/v1.json", arquivo])
                self.assertIn(arquivo.encode(), c.exception.stdout)

    def test_os_dois_jobs_de_mutacao_so_nao_rodam_no_push_da_develop(self):
        regra = "if: github.event_name != 'push' || github.ref != 'refs/heads/develop'"
        # a lista escreve os operandos na ordem inversa (mesmo valor): o texto distinto deixa a isenta da spec v046 achar so esta guarda
        self.assertEqual(re.findall(r"(?m)^    if: (.*)$", job("mutacao-lista")), ["github.ref != 'refs/heads/develop' || github.event_name != 'push'"])
        self.assertIn("    needs: [mutacao-lista]\n    " + regra + "\n", job("mutacao"))

    def test_agregador_le_o_resultado_dos_dois_jobs(self):
        a = job("agregador")
        self.assertIn("MUTACAO_LISTA: ${{ needs.mutacao-lista.result }}", a)
        self.assertIn("MUTACAO: ${{ needs.mutacao.result }}", a)
        nome = re.search(r"(?m)^    name: (.*)$", a).group(1)
        self.assertIn("needs.mutacao-lista.result == 'success' && needs.mutacao.result == 'success')", nome)

    def test_sobrevivente_reprova_o_job_e_o_agregador(self):  # ataque 2
        j = job("mutacao")
        self.assertRegex(j, r'(?m)^          python3 bin/forge-mutante "\$SPEC" --base')
        self.assertNotIn("continue-on-error", j)
        self.assertNotRegex(j, r"\|\| *true")
        self.assertIn('[ "$MUTACAO" = success ]', job("agregador"))

    def test_cancelado_ou_pulado_nao_e_verde(self):  # ataque 3
        a = job("agregador")
        self.assertIn("mutacao-lista, mutacao]", a)
        self.assertIn("if: always()", a)
        self.assertNotRegex(a, r'MUTACAO"? = skipped')
        self.assertNotIn("always()", job("mutacao"))

    def test_sem_segredo_nem_cache(self):  # ataque 4
        for n in ("mutacao-lista", "mutacao"):
            j = job(n)
            self.assertNotIn("secrets.", j)
            self.assertNotRegex(j, r"actions/cache|cache:|upload-artifact")
            self.assertIn("permissions:\n      contents: read", j)
            self.assertIn("persist-credentials: false", j)
        self.assertNotIn("${{ matrix.spec }}", re.sub(r"env:\n\s+SPEC: \$\{\{ matrix.spec \}\}", "", job("mutacao").split("run:")[-1]))

    def test_agregador_nao_afrouxa(self):  # ataque 5
        a = job("agregador")
        for n in ("bateria", "pareceres", "verificacoes", "partes-doze", "pulados-doze"):
            self.assertIn(n, a.split("needs:")[1].split("\n")[0])
        for v in ("PASSOS", "VERIFICACOES", "PARTES", "PULADOS", "MUTACAO_LISTA"):
            self.assertIn('[ "$%s" = success ]' % v, a)
        self.assertEqual(a.count('= skipped'), 1)  # só o do parecer, que já existia

    def test_rapida_do_push_na_develop_nao_le_a_mutacao(self):  # os jobs de mutação são pulados nesse evento e não estão no env do rapida
        r = job("rapida")
        self.assertNotIn("MUTACAO", r)
        self.assertNotIn("mutacao", r)
        self.assertNotIn("matrix.spec", r)
        self.assertEqual(re.findall(r"if: (.*)", job("mutacao"))[0], "github.event_name != 'push' || github.ref != 'refs/heads/develop'")


if __name__ == "__main__":
    unittest.main()
