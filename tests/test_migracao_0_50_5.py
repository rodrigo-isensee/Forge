"""Migração 0.50.5 (v049 E1.3314, VERSAO-NOVA-FORJADA-DERRUBA-VD3, PR-0b): o projeto que já tem sandbox recebe
`.forge/run/versao-nova` e `.forge/run/abertura` no `denyWrite` do `.claude/settings.json`.

Os casos antes/depois ficam em tests/migracoes/0.50.5/. Os ataques do brief: (a) atalho simbólico, (b) settings com
`allowUnsandboxedCommands` ligado, (c) entrada do projeto apagada ou fora de ordem, (d) escrita pela metade, (e) `enabled` que só
parece verdadeiro e (f) caminho parecido contado como presente. (b), (c), (e) e (f) são casos da pasta; (a) e (d), testes daqui.
"""
import errno
import json
import os
import re
import runpy
import shutil
import stat
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from modelo_git import pasta_temporaria  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
MIGRAR = RAIZ / "migrations/0.50.5/migrar"
CASOS = RAIZ / "tests/migracoes/0.50.5"
ENTRADAS = [".forge/run/versao-nova", ".forge/run/abertura"]
AMBIENTE = {"PATH": os.defpath, "LC_ALL": "C.UTF-8"}  # lista positiva: nada de FORGE_*, GIT_* ou do CI
LIGADO = {"sandbox": {"enabled": True, "filesystem": {"denyWrite": ["x"]}}}


class Migracao0505(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(pasta_temporaria("forge-migra-0505-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.projeto = self.tmp / "projeto"
        self.settings = self.projeto / ".claude/settings.json"
        self.settings.parent.mkdir(parents=True)

    def gravar(self, conteudo):
        texto = conteudo if isinstance(conteudo, str) else json.dumps(conteudo, ensure_ascii=False, indent=2) + "\n"
        self.settings.write_bytes(texto.encode("utf-8"))
        return self.settings.read_bytes()

    def migrar(self, projeto=None, cwd=None):
        return subprocess.run([sys.executable, "-I", str(MIGRAR), str(projeto or self.projeto)], cwd=cwd or self.tmp,
                              env=AMBIENTE, capture_output=True, text=True, timeout=30)

    def deny_write(self):
        return json.loads(self.settings.read_text(encoding="utf-8"))["sandbox"]["filesystem"]["denyWrite"]

    def confere_sem_mudanca(self, antes, r, trecho):
        self.assertEqual((r.returncode, r.stderr, self.settings.read_bytes()), (0, "", antes))
        self.assertIn(trecho, r.stdout)
        self.assertEqual(os.listdir(self.settings.parent), ["settings.json"])

    def test_casos_antes_e_depois_e_rodar_de_novo_nao_muda(self):
        casos = sorted(CASOS.glob("*.json"))
        self.assertGreaterEqual(len(casos), 16)
        for caso in casos:
            dados = json.loads(caso.read_text(encoding="utf-8"))
            with self.subTest(caso=caso.stem):
                antes = self.gravar(dados["antes"])
                r = self.migrar()
                self.assertEqual((r.returncode, r.stderr), (0, ""))
                linhas = r.stdout.splitlines()
                self.assertEqual(len(linhas), len(dados["saida"]), r.stdout)
                for linha, trecho in zip(linhas, dados["saida"]):
                    self.assertIn(trecho, linha)
                # o texto inteiro, e não só o dicionário: a ordem das chaves e das entradas do projeto também fica
                self.assertEqual(self.settings.read_text(encoding="utf-8"),
                                 json.dumps(dados["depois"], ensure_ascii=False, indent=2) + "\n")
                if dados["antes"] == dados["depois"]:
                    self.assertEqual(self.settings.read_bytes(), antes)
                depois, inode = self.settings.read_bytes(), self.settings.stat().st_ino
                self.confere_sem_mudanca(depois, self.migrar(), "sem mudança")
                self.assertEqual(self.settings.stat().st_ino, inode)  # sem mudança, nem regrava

    def test_sem_settings_ou_sem_a_pasta_nao_cria_nada(self):
        r = self.migrar()
        self.assertEqual((r.returncode, r.stderr, os.listdir(self.settings.parent)), (0, "", []))
        self.assertIn("sem mudança", r.stdout)  # ausente é normal, não aviso
        self.settings.parent.rmdir()
        r = self.migrar()
        self.assertEqual((r.returncode, r.stderr, os.listdir(self.projeto)), (0, "", []))
        self.assertIn("sem mudança", r.stdout)

    def test_ilegivel_ou_com_tipo_errado_avisa_e_nao_altera(self):
        ligado = '{"sandbox": {"enabled": true, %s}}'
        for texto in ("", "{quebrado", "[]", "null", '"texto"', '{"sandbox": []}', '{"sandbox": "true"}', '{"sandbox": null}',
                      ligado % '"filesystem": []', ligado % '"filesystem": null', ligado % '"filesystem": {"denyWrite": "x"}',
                      ligado % '"filesystem": {"denyWrite": null}', ligado % '"filesystem": {"denyWrite": {"x": 1}}',
                      '{"env": {"A": "1"}, "env": {"B": "2"}, "sandbox": {"enabled": true}}',  # chave repetida: regravar apagaria uma
                      '{"nome": "é\\ud800", "sandbox": {"enabled": true}}',  # não volta a ser UTF-8
                      "[" * 200000):
            with self.subTest(texto=texto[:60]):
                self.confere_sem_mudanca(self.gravar(texto), self.migrar(), "aviso: ")
        self.settings.write_bytes(b'{"nome": "\xff", "sandbox": {"enabled": true}}')
        self.confere_sem_mudanca(self.settings.read_bytes(), self.migrar(), "aviso: ")

    def test_settings_que_nao_e_arquivo_comum_avisa_sem_travar(self):
        self.settings.mkdir()
        r = self.migrar()
        self.assertEqual((r.returncode, r.stderr, os.listdir(self.settings)), (0, "", []))
        self.assertIn("aviso: ", r.stdout)
        self.settings.rmdir()
        os.mkfifo(self.settings)  # sem O_NONBLOCK a abertura esperaria um escritor para sempre
        r = self.migrar()
        self.assertEqual((r.returncode, stat.S_ISFIFO(self.settings.lstat().st_mode)), (0, True), r.stderr)
        self.assertIn("aviso: ", r.stdout)

    def test_a_settings_como_atalho_e_recusado_e_o_alvo_fica(self):
        fora = self.tmp / "settings-do-usuario.json"
        fora.write_text(json.dumps(LIGADO), encoding="utf-8")
        for alvo in (fora, self.tmp / "nao-existe.json"):
            with self.subTest(alvo=alvo.name):
                self.settings.symlink_to(alvo)
                r = self.migrar()
                self.assertEqual((r.returncode, r.stdout), (1, ""))
                self.assertIn("recusado .claude/settings.json: ", r.stderr)
                self.assertTrue(self.settings.is_symlink())
                self.settings.unlink()
        self.assertEqual(json.loads(fora.read_text(encoding="utf-8")), LIGADO)
        self.assertFalse((self.tmp / "nao-existe.json").exists())

    def test_a_pasta_claude_como_atalho_e_recusada_e_o_alvo_fica(self):
        fora = self.tmp / "claude-do-usuario"
        antes = self.gravar(LIGADO)
        self.settings.parent.rename(fora)
        self.settings.parent.symlink_to(fora, target_is_directory=True)
        r = self.migrar()
        self.assertEqual((r.returncode, r.stdout, os.listdir(fora)), (1, "", ["settings.json"]))
        self.assertIn("recusado .claude: ", r.stderr)
        self.assertEqual((fora / "settings.json").read_bytes(), antes)

    def test_projeto_relativo_ou_com_ponto_ponto(self):
        for projeto, cwd in (("projeto", self.tmp), (".", self.projeto), ("../projeto", self.projeto),
                             (f"{self.projeto}/../projeto", self.tmp)):
            with self.subTest(projeto=projeto):
                self.gravar(LIGADO)
                r = self.migrar(projeto, cwd)
                self.assertEqual((r.returncode, self.deny_write()), (0, ["x", *ENTRADAS]), r.stderr)

    def test_mantem_indentacao_fim_de_linha_escape_e_permissao(self):
        com_acento = {**LIGADO, "nome": "ação"}
        base = json.dumps(com_acento, ensure_ascii=False, indent=4)
        for nome, texto in {"quatro espaços": base + "\n", "sem fim de linha no final": base,
                            "crlf": base.replace("\n", "\r\n") + "\r\n", "tabulação": json.dumps(LIGADO, indent="\t") + "\n",
                            "uma linha": json.dumps(LIGADO) + "\n", "sem recuo": json.dumps(LIGADO, indent=0) + "\n",
                            "escape ascii": json.dumps(com_acento, indent=2) + "\n"}.items():
            with self.subTest(nome):
                self.gravar(texto)
                self.settings.chmod(0o600)
                self.assertEqual(self.migrar().returncode, 0)
                novo = self.settings.read_bytes().decode("utf-8")
                # tirando as duas entradas do texto novo, sobra o texto de antes, byte a byte
                self.assertEqual(re.sub(r',\s*"\.forge/run/(versao-nova|abertura)"', "", novo), texto)
                self.assertEqual(self.deny_write(), ["x", *ENTRADAS])
                self.assertEqual(stat.S_IMODE(self.settings.stat().st_mode), 0o600)

    def no_processo(self, alvo, erro):
        """Roda o `migrar` neste processo com `os.<alvo>` falhando: (código de saída, stdout, stderr)."""
        saida, erros = StringIO(), StringIO()
        with mock.patch.object(sys, "argv", [str(MIGRAR), str(self.projeto)]), redirect_stdout(saida), redirect_stderr(erros), \
                mock.patch.object(os, alvo, side_effect=erro) as falha, self.assertRaises(SystemExit) as fim:
            runpy.run_path(str(MIGRAR), run_name="__main__")
        falha.assert_called_once()
        return fim.exception.code, saida.getvalue(), erros.getvalue()

    def test_pasta_sem_permissao_de_leitura_avisa_e_nao_altera(self):
        antes = self.gravar(LIGADO)
        rc, saida, erros = self.no_processo("open", PermissionError(errno.EACCES, "negado"))
        self.assertEqual((rc, erros, self.settings.read_bytes()), (0, "", antes))
        self.assertIn("aviso: .claude ilegível (negado)", saida)

    def test_d_gravacao_que_falha_deixa_o_settings_inteiro_e_sem_temporario(self):
        # EBUSY no replace: o settings montado só para leitura pelo sandbox; EPERM no fchmod: falha no meio da gravação
        for alvo, codigo in (("replace", errno.EBUSY), ("fchmod", errno.EPERM)):
            with self.subTest(alvo):
                antes = self.gravar(LIGADO)
                rc, saida, erros = self.no_processo(alvo, OSError(codigo, os.strerror(codigo)))
                self.assertEqual((rc, self.settings.read_bytes(), os.listdir(self.settings.parent)), (1, antes, ["settings.json"]))
                self.assertEqual(saida, "")  # não anuncia entrada que não gravou
                self.assertIn("forge atualizar", erros)
                self.assertIn("fora da sessão", erros)

    def test_d_troca_o_arquivo_inteiro_em_vez_de_escrever_por_cima(self):
        antes = self.gravar(LIGADO)
        copia = self.tmp / "mesmo-inode.json"
        os.link(self.settings, copia)
        self.assertEqual(self.migrar().returncode, 0)
        self.assertEqual(copia.read_bytes(), antes)
        self.assertEqual(self.deny_write(), ["x", *ENTRADAS])

    def test_nao_cria_os_arquivos_de_controle(self):
        self.gravar(LIGADO)
        self.assertEqual(self.migrar().returncode, 0)
        self.assertEqual(os.listdir(self.projeto), [".claude"])

    def test_leia_resume_para_o_forge_upgrade_e_diz_o_passo_da_pessoa(self):
        texto = (MIGRAR.parent / "LEIA.md").read_text(encoding="utf-8")
        self.assertIn("denyWrite", texto.splitlines()[2].split(". ")[0])  # a linha que o forge-upgrade imprime
        for trecho in ("requer migração", "forge atualizar", "fora da sessão", *ENTRADAS):
            self.assertIn(trecho, texto)
        self.assertTrue(os.access(MIGRAR, os.X_OK))


if __name__ == "__main__":
    unittest.main()
