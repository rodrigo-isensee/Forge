"""Módulo do registro de autoria dos pareceres (`hooks/_autoria.py`): onde grava, o que devolve e o que recusa.

A casa é sempre fictícia (a do `pwd` e a do ambiente): a pasta da máquina de quem roda a suíte não é lida nem gravada."""
import contextlib
import fcntl
import hashlib
import json
import os
import re
import resource
import shutil
import signal
import sys
import tempfile
import threading
import types
import unittest
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "hooks"))
import _autoria  # noqa: E402

LINHA = {"caminho": "docs/reviews/x.md", "sha256": "a" * 64, "agente": "forge:tech-lead", "papel": "tech-lead"}


class Autoria(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(os.path.realpath(tempfile.mkdtemp(prefix="forge-autoria-")))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.casa, self.base = self.tmp / "casa", self.tmp / "projeto"
        self.casa.mkdir()
        self.base.mkdir()
        self.maquina = self.casa / ".forge" / "maquina"
        self.pasta = self.maquina / "autoria"
        ambiente = {k: v for k, v in os.environ.items() if k != "FORGE_MAQUINA"} | {"HOME": str(self.casa)}
        dono = types.SimpleNamespace(pw_dir=str(self.casa))
        for troca in (mock.patch.dict(os.environ, ambiente, clear=True), mock.patch("pwd.getpwuid", return_value=dono)):
            troca.start()
            self.addCleanup(troca.stop)

    def arquivo(self):
        return self.pasta / _autoria.arquivo(self.base)

    def esperada(self, **campos):
        return LINHA | {"base": str(self.base)} | campos

    def recomecar(self):
        """A casa sem `.forge`, seja ele pasta ou link."""
        forge = self.casa / ".forge"
        if forge.is_symlink():
            forge.unlink()
        shutil.rmtree(forge, ignore_errors=True)

    @staticmethod
    def conteudo(alvo):
        arquivos = [alvo] if alvo.is_file() else sorted(alvo.rglob("*"))
        return [(str(p), p.read_bytes() if p.is_file() else None) for p in arquivos]

    def no_prazo(self, funcao, *args):
        saida = []
        linha = threading.Thread(target=lambda: saida.append(funcao(*args)), daemon=True)
        linha.start()
        linha.join(20)
        self.assertFalse(linha.is_alive(), "ficou esperando")
        return saida[0]

    def test_grava_e_le_de_volta(self):
        self.assertTrue(_autoria.gravar(self.base, LINHA))
        self.assertEqual(_autoria.ler(self.base), [self.esperada()])
        self.assertEqual(self.arquivo().name, hashlib.sha256(str(self.base).encode()).hexdigest() + ".jsonl")
        self.assertEqual({p.name for p in self.pasta.iterdir()}, {".trava", self.arquivo().name})
        for caminho, modo in ((self.maquina, 0o700), (self.pasta, 0o700), (self.arquivo(), 0o600)):
            self.assertEqual(caminho.stat().st_mode & 0o777, modo, caminho)

    def test_a_gravacao_acrescenta(self):
        for papel in ("tech-lead", "qa-engineer"):
            self.assertTrue(_autoria.gravar(self.base, LINHA | {"papel": papel}))
        self.assertEqual([r["papel"] for r in _autoria.ler(self.base)], ["tech-lead", "qa-engineer"])
        self.assertEqual(self.arquivo().read_bytes().count(b"\n"), 2, "uma linha por registro, sem linha vazia")

    def test_duas_bases_nao_se_misturam(self):
        outra = self.tmp / "outro"
        outra.mkdir()
        _autoria.gravar(self.base, LINHA)
        _autoria.gravar(outra, LINHA | {"papel": "qa-engineer"})
        self.assertNotEqual(_autoria.arquivo(self.base), _autoria.arquivo(outra))
        self.assertEqual([r["papel"] for r in _autoria.ler(self.base)], ["tech-lead"])
        self.assertEqual([r["papel"] for r in _autoria.ler(outra)], ["qa-engineer"])

    def test_linha_de_outra_base_no_arquivo_nao_volta(self):
        _autoria.gravar(self.base, LINHA)
        with open(self.arquivo(), "a", encoding="utf-8") as f:
            f.write(json.dumps(self.esperada(base="/outra")) + "\n" + json.dumps(LINHA) + "\n")
        self.assertEqual(_autoria.ler(self.base), [self.esperada()])

    def test_a_base_gravada_e_a_do_argumento(self):
        self.assertTrue(_autoria.gravar(self.base, LINHA | {"base": "/outra"}))
        self.assertEqual(_autoria.ler(self.base), [self.esperada()])

    def test_a_mesma_base_por_outro_caminho_da_o_mesmo_arquivo(self):
        atalho = self.tmp / "atalho"
        atalho.symlink_to(self.base)
        _autoria.gravar(atalho, LINHA)
        for caminho in (self.base, atalho, f"{self.base}/../projeto"):
            self.assertEqual(_autoria.arquivo(caminho), _autoria.arquivo(self.base))
            self.assertEqual(_autoria.ler(caminho), [self.esperada()])

    def test_link_em_qualquer_nivel_e_recusado(self):
        for nivel in (self.maquina.parent, self.maquina, self.pasta, self.arquivo()):
            with self.subTest(nivel.name):
                self.recomecar()
                self.assertTrue(_autoria.gravar(self.base, LINHA))
                alvo = self.tmp / f"alvo-{nivel.name}"
                nivel.rename(alvo)
                nivel.symlink_to(alvo)
                antes = self.conteudo(alvo)
                self.assertTrue(antes)
                self.assertEqual(_autoria.ler(self.base), [])
                self.assertFalse(_autoria.gravar(self.base, LINHA))
                self.assertEqual(self.conteudo(alvo), antes)

    def test_link_para_pasta_vazia_nao_recebe_nada(self):
        for nivel in (self.maquina.parent, self.maquina, self.pasta):
            with self.subTest(nivel.name):
                self.recomecar()
                nivel.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
                alvo = self.tmp / f"vazia-{nivel.name}"
                alvo.mkdir(mode=0o700)
                nivel.symlink_to(alvo)
                self.assertFalse(_autoria.gravar(self.base, LINHA))
                self.assertEqual(list(alvo.iterdir()), [])

    def test_modo_aberto_ao_grupo_e_recusado(self):
        for nivel in (self.maquina, self.pasta, self.arquivo()):
            with self.subTest(nivel.name):
                self.recomecar()
                self.assertTrue(_autoria.gravar(self.base, LINHA))
                nivel.chmod(nivel.stat().st_mode | 0o050)
                self.assertEqual(_autoria.ler(self.base), [])
                self.assertFalse(_autoria.gravar(self.base, LINHA))

    def test_outro_dono_e_recusado(self):
        _autoria.gravar(self.base, LINHA)
        antes = self.arquivo().read_bytes()
        with mock.patch.object(_autoria.os, "getuid", return_value=os.getuid() + 1):
            self.assertEqual(_autoria.ler(self.base), [])
            self.assertFalse(_autoria.gravar(self.base, LINHA))
        self.assertEqual(self.arquivo().read_bytes(), antes)

    def test_casa_aberta_ao_grupo_nao_grava(self):
        self.casa.chmod(0o770)
        self.assertFalse(_autoria.gravar(self.base, LINHA))
        self.assertFalse(self.arquivo().exists())

    def test_fifo_ou_pasta_no_lugar_do_arquivo_nao_trava(self):
        for criar in (os.mkfifo, os.mkdir):
            with self.subTest(criar.__name__):
                self.recomecar()
                self.assertTrue(_autoria.gravar(self.base, LINHA))
                self.arquivo().unlink()
                criar(self.arquivo(), 0o600)
                self.assertEqual(self.no_prazo(_autoria.ler, self.base), [])
                leitor = os.open(self.arquivo(), os.O_RDONLY | os.O_NONBLOCK)  # com leitor, o FIFO aceitaria a escrita
                self.addCleanup(os.close, leitor)
                self.assertFalse(self.no_prazo(_autoria.gravar, self.base, LINHA))

    def test_o_ambiente_nao_muda_a_leitura(self):
        _autoria.gravar(self.base, LINHA)
        outra = self.tmp / "outra-casa"
        outra.mkdir()
        for nome, valor in (("HOME", outra), ("FORGE_MAQUINA", outra / "maquina")):
            with self.subTest(nome), mock.patch.dict(os.environ, {nome: str(valor)}):
                self.assertTrue(_autoria.gravar(self.base, LINHA | {"papel": "outro"}))
                self.assertEqual(_autoria.ler(self.base), [self.esperada()])

    def test_ler_nao_cria_e_distingue_sem_pasta_de_sem_registro(self):
        self.assertIsNone(_autoria.ler(self.base))
        self.assertEqual(list(self.casa.iterdir()), [])
        self.maquina.parent.mkdir()
        self.assertIsNone(_autoria.ler(self.base))
        self.maquina.mkdir(mode=0o700)
        self.assertEqual(_autoria.ler(self.base), [])
        self.assertEqual(list(self.maquina.iterdir()), [])
        self.pasta.mkdir(mode=0o700)
        self.assertEqual(_autoria.ler(self.base), [])
        self.assertEqual(list(self.pasta.iterdir()), [])

    def test_linha_ilegivel_nao_derruba_as_outras(self):
        for ruim in (b"{quebrada", b"\xff\xfe", b"[1]", b"", b'"texto"', b"[" * 100_000):
            with self.subTest(ruim[:10]):
                self.recomecar()
                _autoria.gravar(self.base, LINHA)
                with open(self.arquivo(), "ab") as f:
                    f.write(ruim + b"\n")
                _autoria.gravar(self.base, LINHA | {"papel": "qa-engineer"})
                self.assertEqual([r["papel"] for r in _autoria.ler(self.base)], ["tech-lead", "qa-engineer"])

    def test_separador_unicode_no_texto_nao_parte_a_linha(self):
        papel = "a\u2028b\u0085c"
        self.assertTrue(_autoria.gravar(self.base, LINHA | {"papel": papel}))
        self.assertEqual(_autoria.ler(self.base), [self.esperada(papel=papel)])

    def test_gravacoes_ao_mesmo_tempo_ficam_inteiras(self):
        def grava(papel):
            for _ in range(25):
                _autoria.gravar(self.base, LINHA | {"papel": papel * 500})
        linhas = [threading.Thread(target=grava, args=(papel,)) for papel in "ab"]
        for linha in linhas:
            linha.start()
        for linha in linhas:
            linha.join(60)
        papeis = [r["papel"] for r in _autoria.ler(self.base)]
        self.assertEqual((len(papeis), papeis.count("a" * 500), papeis.count("b" * 500)), (50, 25, 25))

    @contextlib.contextmanager
    def trava_presa(self, espera):
        """A trava presa por um descritor só de leitura, com a espera dela trocada."""
        _autoria.gravar(self.base, LINHA)
        with open(self.pasta / ".trava", "rb") as trava, mock.patch.object(_autoria, "ESPERA_DA_TRAVA_S", espera):
            fcntl.flock(trava, fcntl.LOCK_EX)
            yield

    def test_trava_presa_nao_impede_o_registro(self):
        with self.trava_presa(0.2):
            self.assertTrue(self.no_prazo(_autoria.gravar, self.base, LINHA | {"papel": "qa-engineer"}))
        self.assertEqual([r["papel"] for r in _autoria.ler(self.base)], ["tech-lead", "qa-engineer"])

    def test_gravacoes_ao_mesmo_tempo_sem_a_trava_ficam_inteiras(self):
        """Oito gravam juntos com a trava presa, com linhas maiores que o buffer: nenhuma se perde, se corta ou muda de ordem."""
        def grava(papel):
            for n in range(25):
                _autoria.gravar(self.base, LINHA | {"papel": papel, "n": n, "texto": papel * 20_000})
        with self.trava_presa(0):
            linhas = [threading.Thread(target=grava, args=(papel,)) for papel in "abcdefgh"]
            for linha in linhas:
                linha.start()
            for linha in linhas:
                linha.join(60)
        registros = _autoria.ler(self.base)[1:]
        self.assertEqual(len(registros), 200)
        for papel in "abcdefgh":
            self.assertEqual([(r["n"], r["texto"]) for r in registros if r["papel"] == papel], [(n, papel * 20_000) for n in range(25)])

    def test_escrita_pela_metade_nao_vale_nem_estraga_a_seguinte(self):
        """O disco que enche no meio da linha: a gravação diz que falhou, e a seguinte não se junta ao resto."""
        _autoria.gravar(self.base, LINHA)
        tamanho, limite = self.arquivo().stat().st_size, resource.getrlimit(resource.RLIMIT_FSIZE)
        anterior = signal.signal(signal.SIGXFSZ, signal.SIG_IGN)
        resource.setrlimit(resource.RLIMIT_FSIZE, (tamanho + 20, limite[1]))
        try:
            gravou = _autoria.gravar(self.base, LINHA)
        finally:
            resource.setrlimit(resource.RLIMIT_FSIZE, limite)
            signal.signal(signal.SIGXFSZ, anterior)
        self.assertEqual((gravou, self.arquivo().stat().st_size), (False, tamanho + 20))
        self.assertTrue(_autoria.gravar(self.base, LINHA | {"papel": "qa-engineer"}))
        self.assertEqual([r["papel"] for r in _autoria.ler(self.base)], ["tech-lead", "qa-engineer"])

    @mock.patch.object(_autoria, "ESPERA_DA_TRAVA_S", 30)
    def test_a_gravacao_espera_a_trava(self):
        _autoria.gravar(self.base, LINHA)
        with open(self.pasta / ".trava", "a", encoding="utf-8") as trava:
            fcntl.flock(trava, fcntl.LOCK_EX)
            linha = threading.Thread(target=_autoria.gravar, args=(self.base, LINHA), daemon=True)
            linha.start()
            linha.join(0.5)
            self.assertTrue(linha.is_alive())
            self.assertEqual(len(_autoria.ler(self.base)), 1)
        linha.join(20)
        self.assertEqual(len(_autoria.ler(self.base)), 2)

    def test_trava_por_link_nao_e_seguida(self):
        _autoria.gravar(self.base, LINHA)
        alvo = self.tmp / "alvo"
        (self.pasta / ".trava").unlink()
        (self.pasta / ".trava").symlink_to(alvo)
        self.assertFalse(_autoria.gravar(self.base, LINHA))
        self.assertFalse(alvo.exists())
        self.assertEqual(len(_autoria.ler(self.base)), 1)

    def test_sem_fcntl_nao_grava_nem_quebra(self):
        with mock.patch.dict(sys.modules, {"fcntl": None}):
            self.assertFalse(_autoria.gravar(self.base, LINHA))
        self.assertEqual(list(self.casa.iterdir()), [])

    def test_so_o_hook_grava_e_so_o_forge_check_le(self):
        """v052 E900.1063: um arquivo só grava o registro e um só o lê; nenhum outro de `hooks/` e `bin/` cita o módulo."""
        arquivos = [p for pasta in ("hooks", "bin") for p in (RAIZ / pasta).rglob("*")
                    if p.is_file() and "__pycache__" not in p.parts and p.name != "_autoria.py"]
        self.assertGreater(len(arquivos), 50)
        for pasta in ("hooks", "bin"):
            self.assertGreater(len([p for p in arquivos if p.is_relative_to(RAIZ / pasta)]), 10, pasta)
        nome = re.compile(rb"(?<!\w)_autoria(?!\w)")
        usos = {str(p.relative_to(RAIZ)): sorted(set(re.findall(rb"(?<!\w)_autoria\.(?!py\b)(\w+)", p.read_bytes())))
                for p in arquivos if nome.search(p.read_bytes())}
        self.assertEqual(usos, {"hooks/conformidade.py": [b"gravar"], "bin/forge-check": [b"ler"]})


if __name__ == "__main__":
    unittest.main()
