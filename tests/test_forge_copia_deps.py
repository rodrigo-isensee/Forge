"""C6a do COPIA-LEVE-DISCO: o --instalar clona por blocos o modelo de dependências da chave e confere o resultado contra a âncora.

Ataques (docs/arquitetura/copia-leve-disco.md, linhas C6a): modelo sem reflink ou noutra montagem, modelo alterado depois da
âncora, pacote local mudado sem mudar o lockfile, dependência local fora da cópia, link no modelo ou no `.novo`, interrupção no
meio, pasta de dependências fora do git da cópia. Sem rede: stack falsa, `cp` falso no PATH (o CI não tem reflink)."""
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from importlib.machinery import SourceFileLoader
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_forge_copia as tfc  # noqa: E402

MOD = SourceFileLoader("forge_copia_deps", str(tfc.BIN)).load_module()
CP_REAL = shutil.which("cp")
CP_FALSO = f"""#!/bin/sh
printf '%s\\n' "$*" >> "$CP_LOG"
for a; do d=$a; done
case "$CP_MODO" in
  falha) echo "cp: failed to clone: Operation not supported" >&2; exit 1;;
  corta) mkdir -p "$d/parcial"; kill -9 $$;;
  troca) rm -rf "$d"; mkdir -p "$CP_FORA"; ln -s "$CP_FORA" "$d"; exit 0;;
  espera) p=$(dirname "$d"); mv "$p" "$p.x"; mkdir -p "$d"; exit 0;;
esac
for a; do shift; [ "$a" = --reflink=always ] && a=--reflink=auto; set -- "$@" "$a"; done
exec {CP_REAL} "$@"
"""
INSTALA = ["sh", "-c", "mkdir -p dm && echo propria > dm/propria"]
SPEC = {"detecta": ["marca.lock"], "comandos": [INSTALA],
        "modelo": {"pasta": "dm", "versao": ["sh", "-c", "echo v20.11.1"], "config": [".cfg"]}}
CHAVE = re.compile(r"sem modelo de dependências da chave ([0-9a-f]{64})")


class Modelo(tfc.Base):
    pacote = tfc.Instalar.pacote
    roda = tfc.Instalar.roda
    arquivos = tfc.Subpasta.arquivos

    def setUp(self):
        super().setUp()
        self.env = {k: v for k, v in self.env.items() if "TOKEN" not in k.upper()}  # AR-4: nada de credencial herdada
        fbin = self.fora / "fbin"
        fbin.mkdir()
        (fbin / "cp").write_text(CP_FALSO)
        (fbin / "cp").chmod(0o755)
        self.cp_log = self.fora / "cp.log"
        self.env.update({"XDG_STATE_HOME": str(self.fora / "estado"), "PATH": f"{fbin}:{self.env['PATH']}",
                         "CP_LOG": str(self.cp_log), "CP_FORA": str(self.fora / "alvo-da-troca")})
        self.wt = self.pasta / "wt"
        self.wt.mkdir()
        self.escreve("marca.lock", "nucleo: link:pacotes/nucleo\n")
        self.escreve("pacotes/nucleo/index.js", "1\n")
        self.pacote(SPEC)

    def escreve(self, caminho, texto):
        (self.origem / caminho).parent.mkdir(parents=True, exist_ok=True)
        (self.origem / caminho).write_text(texto)
        self.arquivos()

    def chave(self, nome="a0"):
        """Cópia sem modelo: instala a própria e diz a chave."""
        d, r = self.wt / nome, self.roda(self.wt / nome, "--instalar")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual((d / "dm" / "propria").read_text(), "propria\n", r.stderr)
        return CHAVE.search(r.stderr).group(1)

    def modelo(self, chave):
        """O modelo da chave ao lado das cópias e a âncora fora delas (o C7 as grava)."""
        dm = self.pasta / "deps" / chave / "dm"
        (dm / ".bin").mkdir(parents=True)
        (dm / "pacote.js").write_text("modelo\n")
        os.symlink("../pacote.js", dm / ".bin" / "x")
        ancora = self.fora / "estado" / "forge" / "deps" / f"{chave}.manifesto"
        ancora.parent.mkdir(parents=True, exist_ok=True)
        ancora.write_text(json.dumps(MOD.manifesto(str(dm))))
        return dm, ancora

    def usou_o_modelo(self, d, r, chave):
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual((d / "dm" / "pacote.js").read_text(), "modelo\n", r.stderr)
        self.assertEqual((d / "dm" / ".forge-deps").read_text(), chave)
        self.assertFalse((d / "dm" / "propria").exists(), "rodou a instalação própria com o modelo conferido")

    def instalou_a_propria(self, d, r, motivo):
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(motivo, r.stderr)
        self.assertEqual((d / "dm" / "propria").read_text(), "propria\n", r.stderr)
        self.assertFalse((d / "dm" / "pacote.js").exists(), "usou o modelo")
        self.assertFalse((d / "dm.novo").exists(), "o .novo ficou")

    def test_clona_o_modelo_conferido_com_reflink_obrigatorio(self):
        chave = self.chave()
        self.modelo(chave)
        d = self.wt / "a1"
        self.usou_o_modelo(d, self.roda(d, "--instalar"), chave)
        self.assertIn("-RT --preserve=timestamps,links --reflink=always --", self.cp_log.read_text())

    def test_sem_reflink_instala_a_propria(self):
        self.modelo(self.chave())
        self.env["CP_MODO"] = "falha"
        d = self.wt / "a1"
        self.instalou_a_propria(d, self.roda(d, "--instalar"), "clone de blocos falhou")

    def test_modelo_noutra_montagem_nem_tenta_o_clone(self):
        chave = self.chave()
        dm, _ = self.modelo(chave)
        d = self.wt / "a1"
        self.assertEqual(self.roda(d).returncode, 0)
        real = MOD.montagem
        err = io.StringIO()
        with mock.patch.dict(os.environ, self.env), mock.patch.object(MOD, "montagem", side_effect=lambda c: -1 if c == str(dm) else real(c)), redirect_stderr(err):
            self.assertFalse(MOD.do_modelo(str(d), str(d), "marca.lock", SPEC["modelo"], SPEC["comandos"])[0])
        self.assertIn("outra montagem", err.getvalue())
        self.assertFalse(self.cp_log.exists() and f"{d}{os.sep}" in self.cp_log.read_text(), "tentou o clone noutra montagem")

    def test_modelo_alterado_depois_da_ancora_instala_a_propria(self):
        chave = self.chave()
        bate = "não bate com a âncora"
        for i, (altera, motivo) in enumerate(((lambda dm: (dm / "pacote.js").write_text("trocad\n"), bate),  # mesmo tamanho
                                              (lambda dm: (dm / "a-mais.js").write_text("x"), bate),
                                              (lambda dm: os.mkfifo(dm / "fila"), "tipo de arquivo inesperado"),
                                              (lambda dm: ((dm / "pacote.js").unlink(), os.symlink("/etc/passwd", dm / "pacote.js")), bate),
                                              (lambda dm: (dm / "pacote.js").chmod(0o755), bate))):  # A1 do QA: só o modo
            dm, ancora = self.modelo(chave)
            st = (dm / "pacote.js").stat()
            altera(dm)
            if not (dm / "pacote.js").is_symlink():
                os.utime(dm / "pacote.js", ns=(st.st_atime_ns, st.st_mtime_ns))
            d = self.wt / f"b{i}"
            self.instalou_a_propria(d, self.roda(d, "--instalar"), motivo)
            shutil.rmtree(dm.parent)
            ancora.unlink()

    def test_arquivo_maior_que_um_bloco_alterado_no_fim_instala_a_propria(self):
        """A4 do review: o sha256 em blocos cobre o arquivo inteiro, não só o primeiro bloco."""
        chave = self.chave()
        dm = self.pasta / "deps" / chave / "dm"
        dm.mkdir(parents=True)
        (dm / "grande.bin").write_bytes(b"a" * (1 << 20) + b"fim")
        ancora = self.fora / "estado" / "forge" / "deps" / f"{chave}.manifesto"
        ancora.parent.mkdir(parents=True, exist_ok=True)
        ancora.write_text(json.dumps(MOD.manifesto(str(dm))))
        st = (dm / "grande.bin").stat()
        (dm / "grande.bin").write_bytes(b"a" * (1 << 20) + b"FIM")
        os.utime(dm / "grande.bin", ns=(st.st_atime_ns, st.st_mtime_ns))
        d = self.wt / "b9"
        self.instalou_a_propria(d, self.roda(d, "--instalar"), "não bate com a âncora")

    def test_link_do_importador_do_pnpm_e_relativo_a_pasta_dele(self):
        """A1 do review e da segurança: no `importers:` do pnpm-lock, o `link:` vale a partir do importador; o `file:` e o que fica
        fora do bloco valem a partir do lockfile. Uma pasta `nucleo` na raiz não pode ficar no lugar de `pacotes/nucleo`."""
        self.escreve("nucleo/index.js", "raiz\n")
        for i, lock in enumerate(("importers:\n  .:\n    x: 1\n  pacotes:\n    nucleo: link:nucleo\npackages:\n  y: 1\n",
                                  "importers:\n  'pacotes/web':\n    nucleo: link:../nucleo\n",
                                  "importers:\n  pacotes:\n    nucleo: file:pacotes/nucleo\n",
                                  "outro:\n  grupo:\n    nucleo: link:pacotes/nucleo\n")):
            with self.subTest(lock=lock):
                self.escreve("marca.lock", lock)
                chave = self.chave(f"p{i}a")
                self.escreve("pacotes/nucleo/index.js", f"{i}\n")
                self.assertNotEqual(self.chave(f"p{i}b"), chave)

    def test_pacote_local_mudado_sem_mudar_o_lockfile_muda_a_chave(self):
        chave = self.chave()
        self.modelo(chave)
        self.escreve("pacotes/nucleo/index.js", "2\n")
        self.assertNotEqual(self.chave("a1"), chave)

    def test_argv_do_instalar_entra_na_chave(self):
        chave = self.chave()
        self.modelo(chave)
        shutil.rmtree(self.fora / "raiz")
        self.pacote({**SPEC, "comandos": [INSTALA + ["outro"]]})
        self.assertNotEqual(self.chave("a1"), chave)

    def test_dependencia_local_fora_da_copia_recusa_a_chave(self):
        for i, lock in enumerate(("nucleo: link:../../fora\n", "nucleo: file:atalho\n")):
            (self.origem / "atalho").exists() or os.symlink(str(self.fora), self.origem / "atalho")
            self.escreve("marca.lock", lock)
            d = self.wt / f"c{i}"
            self.instalou_a_propria(d, self.roda(d, "--instalar"), "dependência local fora da cópia")

    def test_dependencia_local_fora_do_git_recusa_a_chave(self):
        self.escreve("marca.lock", "nucleo: link:nao-versionada\n")
        d = self.wt / "c9"
        self.instalou_a_propria(d, self.roda(d, "--instalar"), "dependência local fora do git da cópia")

    def test_runtime_ausente_ou_versao_ilegivel_instala_a_propria(self):
        for i, (versao, motivo) in enumerate(((["nao-existe-forge-c6a"], "chave ilegível"),
                                              (["sh", "-c", "echo sem"], "versão ilegível"),
                                              (["sh", "-c", "echo v20; exit 3"], "versão ilegível"))):
            shutil.rmtree(self.fora / "raiz")
            self.pacote({**SPEC, "modelo": {**SPEC["modelo"], "versao": versao}})
            d = self.wt / f"r{i}"
            self.instalou_a_propria(d, self.roda(d, "--instalar"), motivo)

    def test_dependencia_local_do_json_entra_na_chave(self):
        self.escreve("marca.lock", json.dumps({"packages": {"": 1, "node_modules/y": {"version": "1.0.0"},
                                                               "node_modules/n": {"resolved": "pacotes/nucleo", "link": True}}}))
        chave = self.chave()
        self.escreve("pacotes/nucleo/index.js", "2\n")
        self.assertNotEqual(self.chave("a1"), chave)

    def test_config_da_chave_como_link_nao_e_lida(self):
        os.symlink(str(self.fora / "segredo"), self.origem / ".cfg")
        (self.fora / "segredo").write_text("x")
        self.arquivos()
        d = self.wt / "k1"
        self.instalou_a_propria(d, self.roda(d, "--instalar"), "chave ilegível")

    def test_link_no_modelo_ou_no_novo_nao_e_seguido(self):
        chave = self.chave()
        dm, _ = self.modelo(chave)
        shutil.move(dm, self.fora / "dm-real")
        os.symlink(self.fora / "dm-real", dm)
        d = self.wt / "l0"
        self.instalou_a_propria(d, self.roda(d, "--instalar"), "é link")
        os.unlink(dm)
        shutil.move(self.fora / "dm-real", dm)
        shutil.move(dm.parent, self.fora / "chave-real")
        os.symlink(self.fora / "chave-real", dm.parent)
        d = self.wt / "l1"
        self.instalou_a_propria(d, self.roda(d, "--instalar"), "é link")
        os.unlink(dm.parent)
        shutil.move(self.fora / "chave-real", dm.parent)
        shutil.move(self.pasta / "deps", self.fora / "deps-real")
        os.symlink(self.fora / "deps-real", self.pasta / "deps")
        d = self.wt / "l6"
        self.instalou_a_propria(d, self.roda(d, "--instalar"), "é link")

    def test_novo_ja_na_copia_nao_e_seguido(self):
        chave = self.chave()
        self.modelo(chave)
        os.symlink(str(self.fora / "alvo"), self.origem / "dm.novo")
        self.arquivos()
        d, r = self.wt / "l2", self.roda(self.wt / "l2", "--instalar")
        self.assertIn("já existe", r.stderr)
        self.assertFalse((self.fora / "alvo").exists(), "escreveu pelo link")
        self.assertTrue((d / "dm.novo").is_symlink())

    def test_novo_que_sobrou_de_um_forge_copia_morto_e_apagado(self):
        """A2 do QA: o .novo de verdade, fora do git, que um forge-copia morto no meio do clone deixou, sai e o modelo entra; o
        .novo que é link fica, sem apagar o alvo; o versionado fica e a cópia instala a própria."""
        chave = self.chave()
        self.modelo(chave)
        d = self.wt / "n1"
        self.assertEqual(self.roda(d).returncode, 0)
        (d / "dm.novo" / "parcial").mkdir(parents=True)
        (self.fora / "alvo-n").mkdir()
        (self.fora / "alvo-n" / "f").write_text("x")
        for sobra, usa in ((lambda: None, True), (lambda: os.symlink(self.fora / "alvo-n", d / "dm.novo"), False)):
            shutil.rmtree(d / "dm", ignore_errors=True)
            sobra()
            err = io.StringIO()
            with mock.patch.dict(os.environ, self.env), redirect_stderr(err):
                self.assertEqual(MOD.do_modelo(str(d), str(d), "marca.lock", SPEC["modelo"], SPEC["comandos"])[0], usa, err.getvalue())
            self.assertEqual((d / "dm" / "pacote.js").exists(), usa, err.getvalue())
        self.assertIn("já existe", err.getvalue())
        self.assertTrue((self.fora / "alvo-n" / "f").exists(), "apagou pelo link")
        self.escreve("dm.novo/versionado.js", "v\n")
        d, r = self.wt / "n2", self.roda(self.wt / "n2", "--instalar")
        self.assertIn("já existe", r.stderr)
        self.assertEqual((d / "dm.novo" / "versionado.js").read_text(), "v\n", "apagou o .novo versionado")

    def test_pasta_de_dependencias_ja_versionada_instala_a_propria(self):
        self.modelo(self.chave())
        self.escreve("dm/versionado.js", "v\n")
        d, r = self.wt / "l5", self.roda(self.wt / "l5", "--instalar")
        self.assertIn("já existe", r.stderr)
        self.assertFalse((d / "dm" / "pacote.js").exists(), "misturou o modelo na pasta versionada")

    def test_novo_trocado_por_link_durante_o_clone_e_recusado(self):
        self.modelo(self.chave())
        self.env["CP_MODO"] = "troca"
        d = self.wt / "l3"
        self.instalou_a_propria(d, self.roda(d, "--instalar"), "clone de blocos falhou")

    def test_ancora_como_link_nao_e_lida(self):
        chave = self.chave()
        _, ancora = self.modelo(chave)
        shutil.move(ancora, self.fora / "ancora-real")
        os.symlink(self.fora / "ancora-real", ancora)
        d = self.wt / "l4"
        self.instalou_a_propria(d, self.roda(d, "--instalar"), "falhou antes do clone")

    def test_interrupcao_no_meio_do_clone_nao_deixa_metade(self):
        self.modelo(self.chave())
        self.env["CP_MODO"] = "corta"
        d = self.wt / "i1"
        self.instalou_a_propria(d, self.roda(d, "--instalar"), "clone de blocos falhou")
        self.assertFalse((d / "dm" / "parcial").exists())

    def test_modelo_sem_ancora_nao_e_usado(self):
        chave = self.chave()
        _, ancora = self.modelo(chave)
        ancora.unlink()
        d = self.wt / "s1"
        self.instalou_a_propria(d, self.roda(d, "--instalar"), "sem modelo de dependências da chave")

    def test_ancora_sem_modelo_nao_e_usada(self):
        dm, _ = self.modelo(self.chave())
        shutil.rmtree(dm)
        d = self.wt / "s2"
        self.instalou_a_propria(d, self.roda(d, "--instalar"), "sem modelo de dependências da chave")

    def test_pasta_de_dependencias_fica_fora_do_git_da_copia(self):
        chave = self.chave()
        self.modelo(chave)
        d = self.wt / "g1"
        self.usou_o_modelo(d, self.roda(d, "--instalar"), chave)
        self.git(d, "add", "-A")
        self.assertEqual(self.git(d, "status", "--porcelain").stdout, "")

    def test_modelo_invalido_no_instalar_json_e_recusado(self):
        for i, modelo in enumerate(({"pasta": "a/b", "versao": ["x"], "config": []}, {"pasta": "dm", "versao": "x", "config": []},
                                    {"pasta": "..", "versao": ["x"], "config": []}, {"pasta": "dm", "versao": ["x"], "config": ["a/b"]},
                                    {"pasta": "dm", "versao": ["x"], "config": "ab"}, "x",
                                    {"pasta": "dm", "versao": ["x"], "config": [".."]})):  # A3 do review
            shutil.rmtree(self.fora / "raiz")
            self.pacote({**SPEC, "modelo": modelo})
            r = self.roda(self.wt / f"v{i}", "--instalar")
            self.assertEqual(r.returncode, 1, (modelo, r.stderr))
            self.assertIn("inválido", r.stderr)

    # C6b (P1 do docs/kanban/desenho-copia-leve-2112.md; ataques P1.1 a P1.7 e P4.1 de docs/kanban/ataques-copia-leve-l6a-2112.md)
    def esperas(self):
        e = self.pasta / "deps-espera"
        return sorted(e.iterdir()) if e.is_dir() and not e.is_symlink() else []

    def direto(self, d, **muda):
        """para_espera no processo, com os dados da chave da cópia `d` (já instalada) trocados por `muda`."""
        err = io.StringIO()
        with mock.patch.dict(os.environ, self.env), redirect_stderr(err):
            dados, _ = MOD.componentes(str(d), str(d), "marca.lock", SPEC["modelo"], SPEC["comandos"])
            dados.update(muda)
            MOD.para_espera(str(d), str(d), SPEC["modelo"], MOD.chave_de(dados), dados, SPEC["detecta"])
        return err.getvalue()

    def test_sem_modelo_a_propria_vai_a_espera_completa_antes_de_voltar(self):
        """P1.1 e P4.1: o nome tem 16 hex aleatórios; manifesto, lockfile e config ficam ao lado e o registro.json, por último."""
        chave = self.chave()
        self.assertEqual(len(self.esperas()), 1)
        [e] = self.esperas()
        self.assertRegex(e.name, f"^{chave}-[0-9a-f]{{16}}$")
        self.assertEqual((e / "dm" / "propria").read_text(), "propria\n")
        self.assertEqual(json.loads((e / "manifesto.json").read_text()), MOD.manifesto(str(e / "dm")))
        self.assertEqual((e / "marca.lock").read_text(), "nucleo: link:pacotes/nucleo\n")
        self.assertEqual((e / ".cfg").read_bytes(), b"")
        registro = json.loads((e / "registro.json").read_text())
        self.assertEqual(sorted(registro), ["arvores", "lockfile", "pasta", "versao"])
        self.assertEqual((registro["versao"], registro["pasta"], registro["lockfile"]), ("20", ".", "marca.lock"))
        self.assertRegex(registro["arvores"][0], "^[0-9a-f]{40}$")
        self.assertFalse((e / "registro.json.novo").exists())
        d = self.wt / "a0"
        self.assertEqual(MOD.chave_de(MOD.componentes(str(d), str(d), "marca.lock", SPEC["modelo"], SPEC["comandos"])[0]), chave)

    def test_segunda_copia_da_chave_nao_cria_outra_espera(self):
        """P1.5: com a espera completa da chave, a cópia seguinte não cria outra."""
        self.assertEqual(self.chave("a0"), self.chave("a1"))
        self.assertEqual(len(self.esperas()), 1)
        self.escreve("pacotes/nucleo/index.js", "2\n")  # outra chave: a espera completa da primeira não a segura
        self.chave("a2")
        self.assertEqual(len(self.esperas()), 2)

    def test_espera_sem_registro_nao_conta_e_o_nome_nao_vem_do_pid(self):
        """P1.2 e P1.3: morte antes do rename do registro deixa a espera incompleta, que não segura a próxima; com o pid igual (o
        do sandbox), os nomes diferem."""
        self.chave()
        shutil.rmtree(self.pasta / "deps-espera")
        d = self.wt / "a0"
        with mock.patch("os.getpid", return_value=4):
            with mock.patch("os.rename", side_effect=SystemExit(9)), self.assertRaises(SystemExit):
                self.direto(d)
            self.direto(d)
        nomes = [e.name for e in self.esperas()]
        self.assertEqual(len(set(nomes)), 2, nomes)
        self.assertEqual([(self.pasta / "deps-espera" / n / "registro.json").exists() for n in nomes].count(True), 1)

    def test_deps_espera_como_link_nao_e_seguida(self):
        """P1.4: a pasta das esperas que é link fica como está e o alvo dela, vazio; a cópia volta com a própria."""
        (self.fora / "marcador").mkdir()
        os.symlink(self.fora / "marcador", self.pasta / "deps-espera")
        self.chave()
        self.assertEqual(list((self.fora / "marcador").iterdir()), [])

    def test_disco_acima_do_limiar_ou_chave_com_modelo_nao_cria_espera(self):
        """P1.5 e P1.7: disco acima do limiar e chave que já tem modelo (mesmo sem usá-lo) não criam espera."""
        self.chave()
        shutil.rmtree(self.pasta / "deps-espera")
        with mock.patch.object(MOD, "uso_do_disco", return_value=MOD.LIMIAR_DISCO + 1):
            self.assertIn("disco acima", self.direto(self.wt / "a0"))
        self.assertEqual(self.esperas(), [])
        self.modelo(self.chave("a1"))
        shutil.rmtree(self.pasta / "deps-espera")
        self.env["CP_MODO"] = "falha"
        d = self.wt / "a2"
        self.instalou_a_propria(d, self.roda(d, "--instalar"), "já tem modelo")
        self.assertEqual(self.esperas(), [])

    def test_registro_fora_do_esquema_nao_cria_espera(self):
        """P1.6 (C7-cond-2): um caso por campo; o legítimo (árvore de 64 hex, pasta numa subpasta) passa."""
        self.chave()
        shutil.rmtree(self.pasta / "deps-espera")
        for muda in ({"versao": "12345"}, {"versao": 20}, {"arvores": ["xyz"]}, {"arvores": {"a" * 40: 1}}, {"pasta": ".."},
                     {"pasta": "a/b"}, {"pasta": "../x"}, {"lockfile": "outro.lock"}):
            with self.subTest(muda=muda):
                self.assertIn("sai do esquema", self.direto(self.wt / "a0", **muda))
                self.assertEqual(self.esperas(), [])
        self.assertTrue(MOD.registro_valido({"versao": "20", "arvores": ["b" * 64], "pasta": "web", "lockfile": "marca.lock"}, ["marca.lock"]))
        for fora in ({"versao": "20", "arvores": [], "pasta": ".", "lockfile": "marca.lock", "x": 1}, ["arvores", "lockfile", "pasta", "versao"]):
            self.assertFalse(MOD.registro_valido(fora, ["marca.lock"]), fora)

    def test_falha_da_espera_so_avisa_e_nao_deixa_metade(self):
        """P1.7: sem reflink, com o clone morto no meio, com a pasta das dependências ou a da espera trocada no clone, a cópia
        volta com a própria e rc 0, sem espera completa nem metade; a stack sem `modelo` não cria espera."""
        (self.fora / "alvo-da-troca").mkdir()
        for i, modo in enumerate(("falha", "corta", "troca", "espera")):
            self.env["CP_MODO"] = modo
            self.assertIn("sem espera", self.roda(self.wt / f"f{i}", "--instalar").stderr)
            self.assertEqual(list((self.pasta / "deps-espera").glob("*/registro.json")), [], modo)
            self.assertEqual([list(e.iterdir()) for e in self.esperas() if not e.name.endswith(".x")], [], modo)
            shutil.rmtree(self.pasta / "deps-espera")
        self.assertEqual(list((self.fora / "alvo-da-troca").iterdir()), [])
        self.env.pop("CP_MODO")
        shutil.rmtree(self.fora / "raiz")
        self.pacote({k: v for k, v in SPEC.items() if k != "modelo"})
        self.assertEqual(self.roda(self.wt / "f9", "--instalar").returncode, 0)
        self.assertFalse((self.pasta / "deps-espera").exists())

    def test_pasta_e_nome_do_lockfile_entram_na_chave(self):
        """C7-cond-1: o mesmo lockfile numa subpasta ou com outro nome de `detecta` dá outra chave."""
        raiz = self.chave()
        for c in ("marca.lock", "pacotes/nucleo/index.js"):
            (self.origem / c).unlink()
        self.escreve("sub/marca.lock", "nucleo: link:pacotes/nucleo\n")
        self.escreve("sub/pacotes/nucleo/index.js", "1\n")
        sub = CHAVE.search(self.roda(self.wt / "a1", "--instalar").stderr).group(1)
        self.assertNotEqual(sub, raiz)
        shutil.rmtree(self.fora / "raiz")
        self.pacote({**SPEC, "detecta": ["marca.lock", "outra.lock"]})
        (self.origem / "sub" / "marca.lock").rename(self.origem / "sub" / "outra.lock")
        self.arquivos()
        self.assertNotIn(CHAVE.search(self.roda(self.wt / "a2", "--instalar").stderr).group(1), (raiz, sub))

    def test_locais_no_texto_nao_toca_o_disco(self):
        """C7-cond-3: a contagem só pelo texto, relativa à pasta do lockfile, sem realpath."""
        self.assertEqual(MOD.locais_no_texto("a: link:../fora\nb: file:x\n"), ["./../fora", "./x"])


FILHO = """import os, sys
from importlib.machinery import SourceFileLoader
m = SourceFileLoader("fc", sys.argv[1]).load_module()
pasta, modo = sys.argv[2], sys.argv[3]
fila, real = os.path.join(pasta, "fila"), os.path.join(sys.argv[4], "real")
if modo == "troca":  # o lstat vê um arquivo comum e o open acha a FIFO: a troca entre os dois (S2)
    lstat, st = os.lstat, os.stat
    finge = lambda c: os.path.basename(str(c)) == "fila"
    os.lstat = lambda c, **k: lstat(real) if finge(c) else lstat(c, **k)
    os.stat = lambda c, **k: lstat(real) if finge(c) and not k.get("follow_symlinks", True) else st(c, **k)
for f in ((lambda: m.manifesto(pasta)),) if modo == "troca" else (lambda: m.conteudo(fila), lambda: m.resumo(fila)):
    try:
        f()
    except OSError as e:
        print("recusou:", e)
    else:
        print("leu")
"""


class ManifestoPorFd(unittest.TestCase):
    """P2.5 e P2a (docs/kanban/desenho-copia-leve-2112.md): o manifesto, o resumo e o conteúdo leem por fd, sem seguir link e sem
    pendurar em FIFO, com a mesma lista de saída de antes."""

    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.dm, self.fora = Path(t.name).resolve() / "dm", Path(t.name).resolve() / "fora"
        (self.dm / ".bin").mkdir(parents=True)
        (self.dm / "sub" / "fundo").mkdir(parents=True)
        (self.dm / "pacote.js").write_text("modelo\n")
        (self.dm / "sub" / "fundo" / "b.js").write_bytes(b"b" * ((1 << 20) + 3))
        (self.dm / "sub" / "x.sh").write_text("x")
        (self.dm / "sub" / "x.sh").chmod(0o755)
        os.symlink("../pacote.js", self.dm / ".bin" / "x")
        os.symlink("/fora/da/arvore", self.dm / "sub" / "solto")
        self.fora.mkdir()
        (self.fora / "segredo").write_text("s")
        (self.fora / "real").write_text("r")

    def filho(self, modo):
        """Num processo à parte: na base, o open da FIFO pendura, e o teto de 10 s derruba o teste (nunca a suíte)."""
        env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin")}
        return subprocess.run([sys.executable, "-I", "-c", FILHO, str(tfc.BIN), str(self.dm), modo, str(self.fora)],
                              env=env, capture_output=True, text=True, timeout=10)

    def test_mesma_lista_de_saida_que_o_os_walk(self):
        esperado = []
        for topo, dirs, arqs in os.walk(self.dm):
            for nome in dirs + arqs:
                c = os.path.join(topo, nome)
                s, rel = os.lstat(c), os.path.relpath(c, self.dm)
                if os.path.islink(c):
                    esperado.append([rel, "l", 0, 0, 0, os.readlink(c)])
                elif os.path.isdir(c):
                    esperado.append([rel, "d", s.st_mode & 0o7777, 0, 0, ""])
                else:
                    esperado.append([rel, "f", s.st_mode & 0o7777, s.st_size, s.st_mtime_ns, hashlib.sha256(Path(c).read_bytes()).hexdigest()])
        self.assertEqual(len(esperado), 8)
        self.assertEqual(MOD.manifesto(str(self.dm)), sorted(esperado))

    def test_fifo_no_lugar_do_arquivo_e_recusada_sem_pendurar(self):
        os.mkfifo(self.dm / "fila")
        r = self.filho("direto")
        self.assertEqual(r.stdout.count("recusou: tipo de arquivo inesperado"), 2, r.stdout + r.stderr)

    def test_fifo_trocada_entre_o_lstat_e_o_open_e_recusada(self):
        os.mkfifo(self.dm / "fila")
        r = self.filho("troca")
        self.assertEqual(r.stdout.strip(), "recusou: tipo de arquivo inesperado: fila", r.stdout + r.stderr)

    def test_raiz_que_e_link_nao_e_seguida(self):
        os.symlink(self.dm, self.fora / "link")
        with self.assertRaises(OSError):
            MOD.manifesto(str(self.fora / "link"))

    def test_subpasta_trocada_por_link_depois_do_lstat_nao_e_seguida(self):
        """A pasta `sub` vira link para fora entre o lstat e a descida: o manifesto não lista o que está do outro lado."""
        shutil.rmtree(self.dm / "sub")
        os.symlink(self.fora, self.dm / "sub")
        lstat, st, pasta = os.lstat, os.stat, self.dm / ".bin"
        finge = lambda c: os.path.basename(str(c)) == "sub"  # noqa: E731
        with mock.patch("os.lstat", lambda c, **k: lstat(pasta) if finge(c) else lstat(c, **k)), \
                mock.patch("os.stat", lambda c, **k: lstat(pasta) if finge(c) and not k.get("follow_symlinks", True) else st(c, **k)):
            itens = MOD.manifesto(str(self.dm))
        self.assertIn("sub", [i[0] for i in itens])
        self.assertEqual([i for i in itens if i[0].startswith("sub" + os.sep)], [], "seguiu a pasta trocada por link")


if __name__ == "__main__":
    unittest.main()
