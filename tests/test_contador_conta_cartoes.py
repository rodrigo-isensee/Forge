"""CONTADOR-CONTA-CARTOES (v052 E900.1117, ordem do dono de 30/12): com --quadro, o N do bin/forge-contador é o número de cartões
da coluna Pronto fechados depois da marca da versão em vigor na develop, e não o de PRs."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_manutencao  # noqa: E402

BIN = Path(__file__).resolve().parent.parent / "bin" / "forge-contador"
COBRE = ("bin/forge-contador",)
PLUGIN = ".claude-plugin/plugin.json"
CABECALHO = "| ID | Cartão | Entrou | Na coluna desde | Obs. |\n|---|---|---|---|---|\n"


def quadro(*datas, fechados=(), cabecalho=CABECALHO):
    def linhas(prefixo, ds):
        return "".join(f"| {prefixo}{i} | c | 2026-01-01 | {d} | o |\n" for i, d in enumerate(ds))
    return (f"# Quadro\n\n## Entrada\n{CABECALHO}{linhas('E', ['2026-12-30T12:00:00-03:00'])}\n## Pronto\n{cabecalho}"
            f"{linhas('P', datas)}\n## Fechado sem entrega\n{CABECALHO}{linhas('F', fechados)}")


class ContaCartoes(unittest.TestCase):
    MARCA = "2026-12-30T09:20:23-03:00"

    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.dir = Path(t.name).resolve()
        self.raiz = self.dir / "repo"
        self.env = sem_manutencao({k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "PYTHON"))}
                                  | {"HOME": str(self.dir), "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
                                     "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                                     "GIT_COMMITTER_EMAIL": "t@t"})
        self.git("init", "-q", "-b", "develop", str(self.raiz), cwd=self.dir)

    def git(self, *a, cwd=None, quando=None):
        env = sem_manutencao(self.env | ({"GIT_COMMITTER_DATE": quando, "GIT_AUTHOR_DATE": quando} if quando else {}))
        return subprocess.run(["git", *a], cwd=cwd or self.raiz, env=env, capture_output=True, text=True, check=True)

    def commit(self, quando, **arquivos):
        for nome, texto in arquivos.items():
            p = self.raiz / {"plugin": PLUGIN, "fragmento": "changelog.d/a.md"}.get(nome, nome)
            p.parent.mkdir(exist_ok=True)
            p.write_text(texto, encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "c", quando=quando)

    def versoes(self):
        """0.1.0 e a marca da 0.1.1 em MARCA; depois dela, um item que mexe no plugin.json sem mudar a versão."""
        self.commit("2026-12-01T10:00:00-03:00", plugin=json.dumps({"version": "0.1.0"}))
        self.commit(self.MARCA, plugin=json.dumps({"version": "0.1.1"}))
        self.commit("2026-12-30T11:00:00-03:00", plugin=json.dumps({"version": "0.1.1", "description": "d"}, indent=2),
                    fragmento="a")

    def contar(self, texto):
        q = self.dir / "KANBAN.md"
        q.write_text(texto, encoding="utf-8")
        return subprocess.run([sys.executable, "-I", str(BIN), "--raiz", str(self.raiz), "--ref", "develop", "--quadro", str(q)],
                              cwd=self.dir, env=self.env, capture_output=True, text=True)

    def confere(self, r, linha, fora=0):
        self.assertEqual((r.returncode, r.stdout.splitlines()[:1]), (0, [linha]), r.stderr)
        self.assertEqual([x.split(" cartão")[0] for x in r.stderr.splitlines() if "sem data legível" in x],
                         [f"forge-contador: aviso: {fora}"] if fora else [])

    def test_conta_so_os_cartoes_fechados_depois_da_marca(self):
        self.versoes()
        r = self.contar(quadro("2026-12-30T09:20:24-03:00", "2026-12-30T10:00-0300", self.MARCA, "2026-12-30T07:52:18-03:00",
                               fechados=["2026-12-30T10:00:00-03:00"] * 3))
        self.confere(r, "0.1.2: 2 de 20")

    def test_prs_sem_cartao_fechado_dao_zero(self):  # o defeito: 1 fragmento na develop dava 1 de 20
        self.versoes()
        self.confere(self.contar(quadro("2026-12-30T07:52:18-03:00")), "0.1.2: 0 de 20")

    def test_compara_o_instante_e_nao_o_texto_da_hora(self):
        self.versoes()
        self.confere(self.contar(quadro("2026-12-30T12:20:24+00:00", "2026-12-30T12:20:22+00:00")), "0.1.2: 1 de 20")

    def test_sem_data_legivel_fica_fora_e_o_stderr_diz_quantos(self):
        self.versoes()
        self.confere(self.contar(quadro("—", "", "ontem", "2026-12-31T10:00:00-03:00")), "0.1.2: 1 de 20", fora=3)

    def test_data_so_com_o_dia_vale_fora_do_dia_da_marca(self):
        self.versoes()
        self.confere(self.contar(quadro("2026-12-29", "2026-12-31", "2026-12-30", "2026-12-30 23:00")), "0.1.2: 1 de 20", fora=2)

    def test_linha_com_celula_a_mais_nao_le_a_data_da_posicao_errada(self):
        self.versoes()
        r = self.contar(quadro("2026-12-31T10:00:00-03:00 | x", "2026-12-31T10:00:00-03:00 | a \\| b").replace("| a \\| b | o |", "| a \\| b |"))
        self.confere(r, "0.1.2: 1 de 20", fora=1)

    def test_quadro_sem_a_coluna_da_data_diz_que_nao_contou(self):
        self.versoes()
        r = self.contar(quadro("2026-12-31T10:00:00-03:00", cabecalho=CABECALHO.replace("Na coluna desde", "Quando")))
        self.confere(r, "0.1.2: 0 de 20", fora=1)

    def test_marca_que_entra_por_merge_vale_pela_hora_do_merge(self):
        self.commit("2026-12-01T10:00:00-03:00", plugin=json.dumps({"version": "0.1.0"}))
        self.git("switch", "-q", "-c", "marca")
        self.commit("2026-12-30T08:00:00-03:00", plugin=json.dumps({"version": "0.1.1"}))
        self.git("switch", "-q", "develop")
        self.git("merge", "-q", "--no-ff", "-m", "Merge pull request #1 from x/marca", "marca", quando=self.MARCA)
        self.confere(self.contar(quadro("2026-12-30T09:00:00-03:00", "2026-12-30T10:00:00-03:00")), "0.1.2: 1 de 20")

    def test_tag_que_sai_depois_da_marca_nao_muda_a_conta(self):
        self.versoes()
        self.git("tag", "v0.1.1")  # no commit das 11:00, depois da marca
        self.confere(self.contar(quadro("2026-12-30T10:00:00-03:00")), "0.1.2: 1 de 20")

    def test_projeto_sem_plugin_json_conta_desde_a_ultima_tag(self):
        self.commit(self.MARCA, a="a")
        self.git("tag", "v1.2.0")
        self.commit("2026-12-30T11:00:00-03:00", b="b")
        self.confere(self.contar(quadro("2026-12-30T09:00:00-03:00", "2026-12-30T10:00:00-03:00")), "1.2.1: 1 de 20")

    def test_projeto_sem_plugin_json_nem_tag_conta_todos_os_datados(self):
        self.commit(self.MARCA, a="a")
        self.confere(self.contar(quadro("2026-01-01", "2026-12-30T10:00:00-03:00", "—")), "0.0.1: 2 de 20", fora=1)

    def test_texto_solto_na_coluna_pronto_nao_e_cartao(self):
        self.versoes()
        texto = quadro("2026-12-30T10:00:00-03:00").replace("\n## Fechado", "nota: a | b | c\n|\n|  | x | x | x | x |\n\n## Fechado")
        self.confere(self.contar(texto), "0.1.2: 1 de 20")

    def test_data_ilegivel_do_commit_da_marca_e_erro(self):
        self.versoes()
        falso = self.dir / "falso"
        falso.mkdir()
        real = subprocess.run(["sh", "-c", "command -v git"], capture_output=True, text=True, check=True).stdout.strip()
        (falso / "git").write_text(f'#!/bin/sh\nfor a; do [ "$a" = log ] && echo ontem && exit 0; done\nexec {real} "$@"\n',
                                   encoding="utf-8")
        (falso / "git").chmod(0o755)
        self.env["PATH"] = f"{falso}{os.pathsep}{self.env.get('PATH', '')}"
        r = self.contar(quadro("2026-12-30T10:00:00-03:00"))
        self.assertEqual((r.returncode, r.stdout), (2, ""))
        self.assertIn("data ilegível no commit da marca: 'ontem'", r.stderr)

    def test_versao_que_a_busca_nao_acha_e_erro_e_nao_conta_todos(self):
        self.commit(self.MARCA, plugin='{"version": "0.1.\\u0031"}')  # o json lê 0.1.1; o texto do arquivo não o traz
        r = self.contar(quadro("2026-12-30T10:00:00-03:00"))
        self.assertEqual((r.returncode, r.stdout), (2, ""))
        self.assertIn("não achei na develop o commit que trouxe a versão em vigor", r.stderr)


class TextosContamCartoes(unittest.TestCase):
    """v052 E900.1180: o texto que diz quando a versão fecha usa a unidade do contador, cartões entregues, e não itens."""
    RAIZ = BIN.parent.parent
    ONDE = ("agents/jarvis.md", "agents/tech-lead.md", "templates/projeto/CLAUDE.md", "docs/fechamento-integrador.md",
            "skills/falar-com-o-dono/nao-trava.md", "skills/fluxo-do-pedido/SKILL.md",
            "skills/trabalho-em-paralelo/ritmo-e-corte.md")

    @staticmethod
    def da_versao(arquivo, trecho):
        return [x for x in arquivo.read_text(encoding="utf-8").splitlines() if trecho in x and "vers" in x.lower()]

    def test_cada_texto_do_fechamento_diz_20_cartoes_entregues(self):
        for rel in self.ONDE:
            with self.subTest(rel):
                self.assertTrue(self.da_versao(self.RAIZ / rel, "20 cartões entregues"))

    def test_nenhum_texto_do_time_fecha_a_versao_por_itens(self):
        arquivos = [a for p in ("agents", "skills", "templates", "docs/regras") for a in (self.RAIZ / p).rglob("*.md")]
        self.assertGreater(len(arquivos), 50)
        arquivos.append(self.RAIZ / "docs/fechamento-integrador.md")
        self.assertEqual([f"{a.relative_to(self.RAIZ)}: {x[:80]}" for a in arquivos for x in self.da_versao(a, "20 itens")], [])


if __name__ == "__main__":
    unittest.main()
