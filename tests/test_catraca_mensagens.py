"""CATRACA-UNICODE-COMO-FALHA e CATRACA-MSG-ID-NAO-DECLARADO (v052 E900.918): a recusa da catraca diz a causa e o que corrigir.

Só a mensagem muda: cada caso confere também o código de saída, que é o de antes. A saída nunca traz o conteúdo do arquivo
nem o título do PR."""
import ast
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import sem_manutencao  # noqa: E402

SCRIPT = Path(__file__).resolve().parent / "catraca.py"
_spec = importlib.util.spec_from_file_location("catraca_mensagens", SCRIPT)
catraca = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(catraca)

CONFIG = {"dono": "dona", "limite_linhas": {"agente": 10}, "neutralidade_nucleo": {"termos": ["termo-da-base"]}, "custo_permitido": {}}
FORMATO = r"^R-[A-Z]+: .+\. Por quê: .+\. Corrigir: .+ \(.+\)$"
ROTULO_DA_DONA = [{"event": "labeled", "label": {"name": catraca.ROTULO}, "actor": {"login": "dona"}, "created_at": "2026-01-02T10:00:00Z"}]


class Caso(unittest.TestCase):
    """Repositório descartável com a tag `base`; a catraca roda como no CI, em outro processo e com o ambiente limpo."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        self.env = sem_manutencao({k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "GITHUB_", "PR_", "HEAD_", "BASE"))})
        self.env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_AUTHOR_NAME="T", GIT_AUTHOR_EMAIL="t@exemplo.test",
                        GIT_COMMITTER_NAME="T", GIT_COMMITTER_EMAIL="t@exemplo.test")
        self.git("init", "-q", "-b", "pr")
        self.escreve("tests/config.json", json.dumps(CONFIG))
        self.escreve("tests/catraca.py", "x = 1\n")
        self.escreve("docs/regras/R-X.md", "regra\n")
        self.escreve("hooks/x.py", "x = 1\n")
        self.commit()
        self.git("tag", "base")

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.repo), *args], env=self.env, capture_output=True, check=True, timeout=60)

    def escreve(self, rel, conteudo):
        p = self.repo / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(conteudo if isinstance(conteudo, bytes) else conteudo.encode())

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "c")

    def roda(self, titulo="", eventos=None):
        """(código de saída, linhas do stdout, stderr, resumo do job)."""
        self.commit()
        argv = [sys.executable, "-I", str(SCRIPT), "--raiz", str(self.repo), "--base", "base"]
        if eventos is not None:
            (self.tmp / "eventos.json").write_text(json.dumps(eventos), encoding="utf-8")
            argv += ["--eventos", str(self.tmp / "eventos.json"), "--ultimo-push", "2026-01-02T09:00:00Z"]
        resumo = self.tmp / "resumo.md"
        r = subprocess.run(argv, env={**self.env, "PR_TITULO": titulo, "GITHUB_STEP_SUMMARY": str(resumo)}, capture_output=True, text=True,
                           timeout=120)
        return r.returncode, r.stdout.splitlines(), r.stderr, resumo.read_text(encoding="utf-8") if resumo.exists() else ""


class ArquivoForaDoUtf8(Caso):
    def confere(self, arquivo):
        rc, linhas, erros, resumo = self.roda(eventos=ROTULO_DA_DONA)
        self.assertEqual(rc, 1, linhas)  # o de antes, e o rótulo do dono não o muda
        achadas = [l for l in linhas if "UTF-8" in l]
        self.assertEqual(len(achadas), 1, linhas + [erros])
        self.assertRegex(achadas[0], FORMATO)
        self.assertIn(arquivo, achadas[0])
        self.assertIn(catraca.NAO_LIBERAVEL, achadas[0])
        self.assertIn(achadas[0], resumo)
        self.assertNotIn("Traceback", erros)
        self.assertNotIn("segredo-do-arquivo", "\n".join(linhas) + erros + resumo)

    def test_arquivo_de_regra_diz_o_arquivo_e_o_que_corrigir(self):
        self.escreve("docs/regras/R-X.md", b"segredo-do-arquivo \xff\n")
        self.confere("docs/regras/R-X.md")

    def test_byte_so_na_base_diz_o_arquivo(self):
        """O arquivo apagado no head só existe na base, e é dela que a catraca o lê."""
        self.escreve("docs/regras/R-X.md", b"segredo-do-arquivo \xff\n")
        self.commit()
        self.git("tag", "-f", "base")
        (self.repo / "docs/regras/R-X.md").unlink()
        self.confere("docs/regras/R-X.md")

    def test_nome_com_quebra_de_linha_nao_forja_outra_linha(self):
        self.escreve("docs/regras/a\n::error::b.md", b"\xff\n")
        rc, linhas, _, _ = self.roda()
        self.assertEqual(rc, 1)
        self.assertFalse([l for l in linhas if l.startswith("::")], linhas)

    def test_main_segue_levantando_para_quem_a_importa(self):
        """O `forge-abrir-pr` trata a exceção do `main` e nomeia todos os arquivos do diff: só a linha de comando a traduz."""
        self.escreve("docs/regras/R-X.md", b"\xff\n")
        self.commit()
        with self.assertRaises(UnicodeDecodeError) as erro:
            catraca.main(["--raiz", str(self.repo), "--base", "base", "--eventos", os.devnull])
        self.assertEqual(erro.exception.arquivo, "docs/regras/R-X.md")

    def test_sem_o_nome_do_arquivo_a_mensagem_segue_no_formato(self):
        self.assertRegex(catraca.msg_fora_do_utf8(None), FORMATO)
        self.assertNotIn("None", catraca.msg_fora_do_utf8(None))


class RegraForaDoTitulo(Caso):
    TITULO = "feat(x): texto-do-titulo [afrouxa-regra: R-CONFORMIDADE outro-texto]"

    def afrouxa(self, **mudancas):
        self.escreve("tests/config.json", json.dumps({**CONFIG, **mudancas}))

    def avisos(self, linhas):
        return [l for l in linhas if "não declara" in l]

    def test_rotulo_posto_com_o_id_fora_do_titulo_diz_o_id(self):
        self.afrouxa(neutralidade_nucleo={"termos": []})
        rc, linhas, _, resumo = self.roda(self.TITULO, ROTULO_DA_DONA)
        self.assertEqual(rc, 1, linhas)
        self.assertTrue(any(l.startswith("R-NEUTRO: termo de neutralidade removido") for l in linhas), linhas)  # a violação segue igual
        [aviso] = self.avisos(linhas)
        self.assertRegex(aviso, FORMATO)
        self.assertIn("não declara R-NEUTRO,", aviso)
        self.assertIn("[afrouxa-regra: R-NEUTRO]", aviso)
        self.assertIn(aviso, resumo)
        for trecho in ("texto-do-titulo", "outro-texto"):
            self.assertNotIn(trecho, "\n".join(linhas) + resumo)

    def test_o_titulo_sugerido_traz_todas_as_regras_e_passa(self):
        """Sem marca, vale R-CONFORMIDADE; a marca só com o ID que falta a tiraria. O texto sugerido, posto no título, libera."""
        self.afrouxa(neutralidade_nucleo={"termos": []}, limite_linhas={"agente": 20}, dono="outra")
        rc, linhas, _, _ = self.roda("feat(x): y", ROTULO_DA_DONA)
        self.assertEqual(rc, 1, linhas)
        [aviso] = self.avisos(linhas)
        self.assertIn("não declara R-CONTRIB, R-NEUTRO,", aviso)
        marca = "[afrouxa-regra: R-CONFORMIDADE R-CONTRIB R-NEUTRO]"
        self.assertIn(marca, aviso)
        self.escreve("docs/y.md", "y\n")
        self.assertEqual(self.roda(f"feat(x): y {marca}", ROTULO_DA_DONA)[0], 0)

    def test_custo_nao_manda_declarar(self):
        """R-CUSTO não se libera pelo rótulo: declarar o ID não ajuda, e a mensagem não o sugere."""
        self.afrouxa(custo_permitido={"bin/x": ["claude-print"]})
        rc, linhas, _, _ = self.roda(self.TITULO, ROTULO_DA_DONA)
        self.assertEqual(rc, 1, linhas)
        self.assertTrue(any(l.startswith("R-CUSTO:") for l in linhas), linhas)
        self.assertEqual(self.avisos(linhas), [])

    def test_regra_declarada_nao_ganha_aviso(self):
        self.afrouxa(limite_linhas={"agente": 20})
        for eventos, esperado in (([], 1), (ROTULO_DA_DONA, 0)):
            with self.subTest(esperado=esperado):
                self.escreve("docs/y.md", f"{esperado}\n")
                rc, linhas, _, _ = self.roda("feat(x): y", eventos)
                self.assertEqual(rc, esperado, linhas)
                self.assertEqual(self.avisos(linhas), [])


class UsoQueCriaProcesso(unittest.TestCase):
    def test_a_familia_inteira_do_spawn_conta(self):
        """I-118 (v052 E900.1633): duas formas de criar processo ainda não contavam na dispensa do dia a dia."""
        familia = sorted(n for n in dir(os) if n.startswith(("spawn", "posix_spawn")))
        self.assertGreaterEqual(len(familia), 10)
        for nome in familia:
            with self.subTest(nome):
                self.assertEqual(catraca._usos(ast.parse(f"os.{nome}(a)")), {nome: 1})

    def test_todo_nome_que_cria_processo_conta_tambem_o_interno(self):
        """v052 E900.1664: percorre os módulos, com os nomes que começam por sublinhado, para o próximo nome não ficar de fora."""
        cria = re.compile(r"_*(exec|spawn|posix_spawn|fork|system$|[Pp]open$|run$|call$|check_(call|output)$|get\w*output$)")
        familia = {n for m in (os, subprocess) for n in dir(m) if cria.match(n) and callable(getattr(m, n))}
        familia |= {"_execvpe", "_spawnvef", "_fork_exec", "fork_exec"}  # nem toda versão do Python e nem todo sistema tem os quatro
        self.assertGreaterEqual(len(familia), 30)
        for nome in sorted(familia):
            with self.subTest(nome):
                self.assertEqual(catraca._usos(ast.parse(f"m.{nome}(a)")), {nome: 1})


if __name__ == "__main__":
    unittest.main()
