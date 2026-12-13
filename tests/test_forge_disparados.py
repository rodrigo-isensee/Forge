"""H1 das vagas cheias (v049 E1.1562): `ler_disparados` lê os briefs em voo do `agentes.json` e os fechados pelo `Cobre:`,
devolve a união sem repetição e, na dúvida (estado ilegível, sem diretório comum, acima do teto), None, nunca lista parcial.
Os testes T1 a T13 e os ataques 1 a 10 são os da seção 3 do desenho v049-vagas-cheias-cortes. Sem rede, sem git: a raiz é um
clone falso do Forge numa pasta temporária, com HOME também temporário (AR-4)."""
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "hooks"))
sys.path.insert(0, str(RAIZ / "bin"))
import _comum  # noqa: E402
import agentes  # noqa: E402
import forge_disparados as D  # noqa: E402

C1, C2 = "docs/briefs/v049-tech-lead-1.md", "docs/briefs/v049-qa-2.md"
A, B = "a" * 64, "b" * 64


def par(caminho, sha):
    return {"caminho": caminho, "sha256": sha}


def registro(*briefs, desde=1000):
    return {"id": "a" + "1" * 16, "desde": desde, "briefs": list(briefs)}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        home = self.tmp / "home"
        home.mkdir()
        ambiente = mock.patch.dict(os.environ, {"HOME": str(home)})
        ambiente.start()
        self.addCleanup(ambiente.stop)
        self.raiz = self.tmp / "raiz"
        (self.raiz / ".claude-plugin").mkdir(parents=True)
        (self.raiz / ".claude-plugin" / "plugin.json").write_text('{"name": "forge"}', encoding="utf-8")
        (self.raiz / ".git").mkdir()
        self.arquivo = self.raiz / ".git" / "forge" / "run" / "agentes.json"
        self.arquivo.parent.mkdir(parents=True)

    def gravar(self, estado):
        self.arquivo.write_text(json.dumps(estado), encoding="utf-8")

    def ler(self, selados=(), fechadas=()):
        return D.ler_disparados(self.raiz, list(selados), set(fechadas))


class EmVoo(Base):
    def test_t1_registro_em_voo_sai_como_disparado(self):
        self.gravar({"agentes": [{"briefs": [par(C1, A)]}]})
        self.assertEqual(self.ler(), [par(C1, A)])

    def test_t2_reselo_com_hash_novo_enquanto_o_antigo_roda_tambem_sai(self):
        self.gravar({"agentes": [{"briefs": [par(C1, A)]}]})
        self.assertIn(par(C1, B), self.ler([(C1, A, []), (C1, B, [])]))

    def test_t3_registro_vencido_ainda_conta(self):
        self.gravar({"agentes": [registro(par(C1, A), desde=0)]})
        self.assertIn(par(C1, A), self.ler())

    def test_t4_interrompido_fica_fora(self):
        self.gravar({"agentes": [], "interrompidos": [registro(par(C2, A))]})
        self.assertNotIn(C2, [d["caminho"] for d in self.ler()])

    def test_t5_registro_forjado_fica_fora(self):
        forjados = [par("docs/briefs/../x.md", A), par("/etc/x.md", A), par("docs/briefs/a\x01b.md", A), par(C1, "a" * 63)]
        self.gravar({"agentes": [registro(f) for f in forjados]})
        self.assertEqual(self.ler(), [])

    def test_t6_lixo_no_registro_e_ignorado_e_o_valido_segue(self):
        self.gravar({"agentes": ["x", {"briefs": "y"}, registro(par(C1, A))]})
        self.assertEqual(len(self.ler()), 1)

    def test_t6_desde_nao_numerico_nao_derruba(self):
        self.gravar({"agentes": [7, None, {"briefs": [par(C1, A)], "desde": "ontem"}, registro(par(C2, B))]})
        self.assertEqual(self.ler(), [par(C2, B), par(C1, A)])


class Fechados(unittest.TestCase):
    def test_t7_cobre_contido_nas_fechadas(self):
        self.assertEqual(D.fechados([(C1, A, ["E1.1"])], {"E1.1"}), [par(C1, A)])

    def test_t7_cobre_com_uma_etapa_aberta_nao_fecha(self):
        self.assertEqual(D.fechados([(C1, A, ["E1.1", "E1.2"])], {"E1.1"}), [])

    def test_t7_sem_cobre_nao_fecha(self):
        self.assertEqual(D.fechados([(C1, A, [])], {"E1.1"}), [])


class Duvida(Base):
    def test_t8_estado_ilegivel_da_none(self):
        alvo = self.tmp / "alvo.json"
        alvo.write_text('{"agentes": []}', encoding="utf-8")
        formas = {
            "link": lambda: self.arquivo.symlink_to(alvo),
            "fifo": lambda: os.mkfifo(self.arquivo),
            "grande": lambda: self.arquivo.write_bytes(b" " * (agentes.LIMITE_DO_ESTADO + 1)),
            "fundo": lambda: self.arquivo.write_text("[" * 5000 + "]" * 5000, encoding="utf-8"),
            "quebrado": lambda: self.arquivo.write_text('{"agentes": [', encoding="utf-8"),
            "raiz-lista": lambda: self.arquivo.write_text("[]", encoding="utf-8"),
        }
        for nome, criar in formas.items():
            with self.subTest(nome):
                if os.path.lexists(self.arquivo):
                    os.unlink(self.arquivo)
                criar()
                self.assertIsNone(self.ler())

    def test_t9_estado_ausente_vale_vazio_e_os_fechados_saem(self):
        self.assertEqual(self.ler([(C1, A, ["E1.1"])], {"E1.1"}), [par(C1, A)])

    def test_t10_acima_do_teto_da_none_e_no_teto_passa(self):
        def caminhos(n):
            return [registro(par(f"docs/briefs/b{i:03d}.md", A)) for i in range(n)]
        self.gravar({"agentes": caminhos(D.TETO_DOS_DISPARADOS)})
        self.assertEqual(len(self.ler()), 256)
        self.gravar({"agentes": caminhos(300)})
        self.assertIsNone(self.ler())

    def test_t11_sem_diretorio_comum_da_none(self):
        self.gravar({"agentes": [registro(par(C1, A))]})
        with mock.patch.object(agentes, "arquivo_de_estado", return_value=None):
            self.assertIsNone(self.ler())

    def test_t11_git_forjado_sem_diretorio_comum_da_none(self):
        shutil.rmtree(self.raiz / ".git")
        (self.raiz / ".git").write_text("gitdir: /nao/existe/worktrees/x\n", encoding="utf-8")
        self.assertIsNone(self.ler())


class SemRedeNemGit(Base):
    def test_t12_sem_subprocesso_nem_socket_o_t1_passa_igual(self):
        def recusa(*_a, **_k):
            raise AssertionError("rede ou subprocesso no H1")
        self.gravar({"agentes": [{"briefs": [par(C1, A)]}]})
        with mock.patch.object(subprocess, "run", recusa), mock.patch.object(subprocess, "Popen", recusa), \
                mock.patch.object(socket, "socket", recusa):
            self.assertEqual(self.ler(), [par(C1, A)])


class Projeto(Base):
    """A1 da volta 1 (PR 1407): numa raiz de projeto o `arquivo_de_estado` do hook roda git (`Hook.copia_principal`); com o
    git falho ele cairia na worktree, sem `agentes.json`, e o em-voo viraria `[]`. O H1 é sem git: em projeto, None."""
    def setUp(self):
        super().setUp()
        self.principal = self.tmp / "projeto"
        (self.principal / ".git").mkdir(parents=True)
        (self.principal / ".forge" / "run").mkdir(parents=True)
        (self.principal / ".forge" / "versao").write_text("0.49.0\n", encoding="utf-8")
        (self.principal / ".forge" / "run" / "agentes.json").write_text(
            json.dumps({"agentes": [registro(par(C1, A))]}), encoding="utf-8")
        self.wt = self.tmp / "wt"
        (self.wt / ".forge").mkdir(parents=True)
        (self.wt / ".forge" / "versao").write_text("0.49.0\n", encoding="utf-8")
        (self.wt / ".git").write_text(f"gitdir: {self.principal}/.git/worktrees/wt\n", encoding="utf-8")

    def test_s1_worktree_de_projeto_com_git_falho_da_none(self):
        with mock.patch.object(_comum, "git", return_value=(128, "")):
            self.assertIsNone(D.ler_disparados(self.wt, [], set()))

    def test_t12_projeto_sem_subprocesso_nem_socket_da_none(self):
        def recusa(*_a, **_k):
            raise AssertionError("rede ou subprocesso no H1")
        with mock.patch.object(subprocess, "run", recusa), mock.patch.object(subprocess, "Popen", recusa), \
                mock.patch.object(socket, "socket", recusa):
            self.assertIsNone(D.ler_disparados(self.wt, [], set()))
            self.assertIsNone(D.ler_disparados(self.principal, [], set()))


class Uniao(Base):
    def test_t13_mesmo_par_em_voo_e_fechado_sai_uma_vez_em_ordem(self):
        self.gravar({"agentes": [registro(par(C1, A))]})
        saida = self.ler([(C1, A, ["E1.1"]), (C2, B, ["E1.1"])], {"E1.1"})
        self.assertEqual(saida.count(par(C1, A)), 1)
        self.assertEqual(saida, [par(C2, B), par(C1, A)])


if __name__ == "__main__":
    unittest.main()
