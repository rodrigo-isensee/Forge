"""C6a do COPIA-LEVE-DISCO: o --instalar clona por blocos o modelo de dependências da chave e confere o resultado contra a âncora.

Ataques (docs/arquitetura/copia-leve-disco.md, linhas C6a): modelo sem reflink ou noutra montagem, modelo alterado depois da
âncora, pacote local mudado sem mudar o lockfile, dependência local fora da cópia, link no modelo ou no `.novo`, interrupção no
meio, pasta de dependências fora do git da cópia. Sem rede: stack falsa, `cp` falso no PATH (o CI não tem reflink)."""
import fcntl
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import apoio_forge_copia_rapido as rapido  # noqa: E402
import test_forge_copia as tfc  # noqa: E402
from apoio_carregar import carregar  # noqa: E402

MOD = carregar("forge_copia_deps", tfc.BIN)
# Vai na frente dos programas que o teste roda com `python3 -I -c`.
CARGA = f"import sys\nsys.path.insert(0, {str(Path(__file__).resolve().parent)!r})\nfrom apoio_carregar import carregar\n"
CP_REAL = shutil.which("cp")
CP_FALSO = f"""#!/bin/sh
printf '%s\\n' "$*" >> "$CP_LOG"
for a; do d=$a; done
case "$CP_MODO" in
  falha) echo "cp: failed to clone: Operation not supported" >&2; exit 1;;
  corta) mkdir -p "$d/parcial"; kill -9 $$;;
  troca) rm -rf "$d"; mkdir -p "$CP_FORA"; ln -s "$CP_FORA" "$d"; exit 0;;
  espera) p=$(dirname "$d"); mv "$p" "$p.x"; mkdir -p "$d"; exit 0;;
  barreira) for a; do case $a in -*) ;; *) o=$a; break;; esac; done
    mkdir "$d" && cd "$d" || exit 1
    {CP_REAL} "$o/propria" . && : > "$CP_FORA/metade"
    i=0; until [ -e "$CP_FORA/segue" ]; do i=$((i+1)); [ $i -le 1200 ] || exit 1; sleep 0.05; done
    {CP_REAL} -R "$o/.marca" "$o/.bin" "$o/@x" .; r=$?; : > "$CP_FORA/fim"; exit $r;;
esac
for a; do shift; [ "$a" = --reflink=always ] && a=--reflink=auto; set -- "$@" "$a"; done
exec {CP_REAL} "$@"
"""
INSTALA = ["sh", "-c", "mkdir -p dm && echo propria > dm/propria"]
SPEC = {"detecta": ["marca.lock"], "comandos": [INSTALA],
        "modelo": {"pasta": "dm", "versao": ["sh", "-c", "echo v20.11.1"], "config": [".cfg"]}}
SPEC_CONFERE = {**SPEC, "modelo": {**SPEC["modelo"], "conferencia": {"marca.lock": ["propria", "igual"]}}}  # M3.5: sem ela, não há espera
CHAVE = re.compile(r"sem modelo de dependências da chave ([0-9a-f]{64})")


def apagando(e):
    """Onde fica a espera `e` cuja remoção começou e não acabou (COPIA-ESPERA-APAGA, v052 E900.645)."""
    return e.with_name(f"apagando-{e.name}")


def id_da_casa(casa):
    """O nome da pasta das âncoras de uma casa (E1.3429): 16 hex do sha256 do caminho real dela, sem chamar a função do código."""
    return hashlib.sha256(os.fsencode(casa)).hexdigest()[:16]


class Modelo(tfc.Base):
    pacote = tfc.Instalar.pacote
    roda = rapido.roda
    arquivos = tfc.Subpasta.arquivos

    def setUp(self):
        super().setUp()
        self.preparar()

    def preparar(self):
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
        ancora = self.fora / "estado" / "forge" / "deps" / id_da_casa(self.pasta) / f"{chave}.manifesto"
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
        ancora = self.fora / "estado" / "forge" / "deps" / id_da_casa(self.pasta) / f"{chave}.manifesto"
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
        return sorted(n for n in e.iterdir() if n.name != ".gitignore") if e.is_dir() and not e.is_symlink() else []

    def direto(self, d, spec=SPEC_CONFERE, lock="marca.lock", **muda):
        """para_espera no processo, com os dados da chave da cópia `d` (já instalada) trocados por `muda`. O pacote destes testes é
        o SPEC, sem `conferencia`: o --instalar dele não cria espera (M3.5), e só esta chamada cria."""
        cmds = spec.get("por_lockfile", {}).get(lock, spec["comandos"])
        err = io.StringIO()
        with mock.patch.dict(os.environ, self.env), redirect_stderr(err):
            dados, _ = MOD.componentes(str(d), str(d), lock, spec["modelo"], cmds)
            dados.update(muda)
            MOD.para_espera(str(d), spec["modelo"], MOD.chave_de(dados), dados, spec["detecta"])
        return err.getvalue()

    def test_instalar_nao_cria_espera(self):
        """M3.5: com o lockfile sem `conferencia`, cada cópia instala a própria, sem espera, sem clone e sem falar dela, como na 0.50.4."""
        for nome in ("a0", "a1"):
            r = self.roda(self.wt / nome, "--instalar")
            self.instalou_a_propria(self.wt / nome, r, "sem modelo de dependências da chave")
            self.assertNotIn("espera", r.stderr)
            self.assertFalse(os.path.lexists(self.pasta / "deps-espera"))
        self.assertFalse(self.cp_log.exists(), "clonou a instalação própria")

    def com_conferencia(self):
        """O pacote cujo --instalar cria a espera (E1.4000)."""
        shutil.rmtree(self.fora / "raiz")
        self.pacote(SPEC_SELAR)
        self.escreve("marca.lock", LOCK)

    def test_instalar_cria_uma_espera_por_chave(self):
        """E1.4000: a primeira cópia da chave deixa a espera completa; a segunda instala a própria e não cria outra."""
        self.com_conferencia()
        for nome, dito in (("a0", "foi à espera"), ("a1", "já há uma espera completa")):
            r = self.roda(self.wt / nome, "--instalar")
            self.instalou_a_propria(self.wt / nome, r, "sem modelo de dependências da chave")
            self.assertIn(dito, r.stderr)
            [e] = self.esperas()
            self.assertTrue((e / "registro.json").is_file())

    def test_a3_3_so_o_par_modelo_e_ancora_barra_a_espera(self):
        """Só o modelo ou só a âncora: a espera nasce, e a chave não trava; com os dois no lugar, não nasce."""
        self.com_conferencia()
        self.env["CP_MODO"] = "falha"
        dm, ancora = self.modelo(self.chave())
        self.env.pop("CP_MODO")
        guardado = self.fora / "guardado"
        for nome, sai in (("so-modelo", ancora), ("so-ancora", dm.parent)):
            with self.subTest(nome):
                sai.rename(guardado)
                r = self.roda(self.wt / nome, "--instalar")
                self.instalou_a_propria(self.wt / nome, r, "falta o modelo ou a âncora")
                [e] = self.esperas()
                shutil.rmtree(e)
                guardado.rename(sai)
        (dm / "pacote.js").write_text("trocado\n")  # com o par no lugar e o modelo recusado
        r = self.roda(self.wt / "par", "--instalar")
        self.instalou_a_propria(self.wt / "par", r, "não bate com a âncora")
        self.assertIn("já tem modelo e âncora", r.stderr)
        self.assertEqual(self.esperas(), [])

    def test_a3_5_lockfile_que_nunca_promove_nao_cria_espera(self):
        """O instalar.json real do node-react, com pnpm e npm falsos: o package-lock.json cria a espera, o pnpm-lock.yaml não."""
        shutil.rmtree(self.fora / "raiz")
        self.pacote(NODE_REACT)
        for nome, corpo in (("node", "echo v20.11.1"), ("npm", "mkdir node_modules"), ("pnpm", "mkdir node_modules")):
            (self.fora / "fbin" / nome).write_text(f"#!/bin/sh\n{corpo}\n")
            (self.fora / "fbin" / nome).chmod(0o755)
        for lock, nascem in (("package-lock.json", 1), ("pnpm-lock.yaml", 0)):  # o pnpm vem antes no `detecta`: ganha na segunda volta
            with self.subTest(lock):
                self.escreve(lock, "{}")
                d = self.wt / lock[:4]
                r = self.roda(d, "--instalar")
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertIn(f"{lock} em .", r.stderr)
                self.assertTrue((d / "node_modules").is_dir())
                self.assertEqual(len(self.esperas()), nascem, r.stderr)
                self.assertEqual("espera" in r.stderr, bool(nascem), r.stderr)
                shutil.rmtree(self.pasta / "deps-espera", ignore_errors=True)
        confere = {"conferencia": {"a": ["x", "igual"], "b": ["x", "subconjunto-json:p"], "c": ["x", "subconjunto-json:p"]}, "ausentes": {"c": {}}}
        self.assertEqual([MOD.promovivel(confere, n) for n in "abcd"], [True, False, True, False])

    def test_a3_6_e_a3_9_a_espera_que_falha_so_avisa(self):
        """Pelo --instalar, com `deps-espera` como link e com o clone de blocos que falha: rc 0, a própria instalada, nada do outro lado."""
        self.com_conferencia()
        (self.fora / "marcador").mkdir()
        os.symlink(self.fora / "marcador", self.pasta / "deps-espera")
        self.instalou_a_propria(self.wt / "a0", self.roda(self.wt / "a0", "--instalar"), "a espera falhou")
        self.assertEqual(list((self.fora / "marcador").iterdir()), [])
        (self.pasta / "deps-espera").unlink()
        self.env["CP_MODO"] = "falha"
        self.instalou_a_propria(self.wt / "a1", self.roda(self.wt / "a1", "--instalar"), "o clone de blocos falhou")
        self.assertEqual(self.esperas(), [])

    def test_a3_4_sem_o_gitignore_nao_ha_espera(self):
        """O .gitignore de `deps-espera` que é link, ou que não é só `*`: recusa antes do conteúdo, e nem ele nem o alvo mudam."""
        self.com_conferencia()
        alvo, arq = self.fora / "alvo", self.pasta / "deps-espera" / ".gitignore"
        alvo.write_text("*\n")  # o alvo serviria: quem recusa é o link
        arq.parent.mkdir()
        for i, (cria, motivo) in enumerate(((lambda: arq.symlink_to(alvo), "a espera falhou"), (lambda: arq.write_text("*\n!x\n"), "não é só `*`"),
                                            (lambda: arq.write_text(""), "não é só `*`"))):
            with self.subTest(i):
                cria()
                antes = arq.read_text()
                self.instalou_a_propria(self.wt / f"g{i}", self.roda(self.wt / f"g{i}", "--instalar"), motivo)
                self.assertEqual((arq.read_text(), alvo.read_text(), self.esperas()), (antes, "*\n", []))
                arq.unlink()

    def test_gravar_que_falha_nao_deixa_sobra_e_nao_apaga_o_que_havia(self):
        fd = os.open(self.fora, os.O_RDONLY)
        self.addCleanup(os.close, fd)

        def cheio(aberto, *_):
            os.close(aberto)
            raise OSError("disco cheio")
        with mock.patch("os.fdopen", cheio), self.assertRaisesRegex(OSError, "disco cheio"):
            MOD.gravar("novo", b"x", fd)
        self.assertFalse((self.fora / "novo").exists())
        (self.fora / "havia").write_text("fica")
        with self.assertRaises(FileExistsError):
            MOD.gravar("havia", b"x", fd)
        self.assertEqual((self.fora / "havia").read_text(), "fica")

    def test_sem_chave_nao_vai_a_espera_mesmo_ligada(self):
        """Versão ilegível não dá chave; ESPERA_AUTOMATICA em False (a reversão do corte) desliga a criação."""
        d = self.wt / "a0"
        self.assertEqual(self.roda(d).returncode, 0)
        for versao, ligada, idas in ((SPEC["modelo"]["versao"], True, 1), (["false"], True, 0), (SPEC["modelo"]["versao"], False, 0)):
            spec = {**SPEC, "modelo": {**SPEC["modelo"], "versao": versao}}
            with self.subTest(versao=versao, ligada=ligada), mock.patch.dict(os.environ, self.env), redirect_stderr(io.StringIO()), \
                    mock.patch.object(MOD, "ESPERA_AUTOMATICA", ligada), mock.patch.object(MOD, "stacks", return_value=[("falsa", spec)]), \
                    mock.patch.object(MOD, "para_espera") as espera:
                self.assertEqual(MOD.instalar(str(d)), 0)
                self.assertEqual(espera.call_count, idas)

    def test_sem_modelo_a_propria_vai_a_espera_completa_antes_de_voltar(self):
        """P1.1 e P4.1: o nome tem 16 hex aleatórios; manifesto, lockfile e config ficam ao lado e o registro.json, por último."""
        chave = self.chave()
        self.direto(self.wt / "a0")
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
        self.direto(self.wt / "a0")
        self.assertIn("já há uma espera completa", self.direto(self.wt / "a1"))
        self.assertEqual(len(self.esperas()), 1)
        self.escreve("pacotes/nucleo/index.js", "2\n")  # outra chave: a espera completa da primeira não a segura
        self.chave("a2")
        self.direto(self.wt / "a2")
        self.assertEqual(len(self.esperas()), 2)

    def test_espera_sem_registro_nao_conta_e_o_nome_nao_vem_do_pid(self):
        """P1.2 e P1.3: morte antes do rename do registro deixa a espera incompleta, que não segura a próxima; com o pid igual (o
        do sandbox), os nomes diferem."""
        self.chave()
        d = self.wt / "a0"
        with mock.patch("os.getpid", return_value=4):
            with mock.patch("os.rename", side_effect=SystemExit(9)), self.assertRaises(SystemExit):
                self.direto(d)
            self.direto(d)
        nomes = [e.name for e in self.esperas()]
        self.assertEqual(len(set(nomes)), 2, nomes)
        self.assertEqual([(self.pasta / "deps-espera" / n / "registro.json").exists() for n in nomes].count(True), 1)

    def test_deps_espera_como_link_nao_e_seguida(self):
        """P1.4: a pasta das esperas que é link fica como está e o alvo dela, vazio; a espera só avisa."""
        (self.fora / "marcador").mkdir()
        os.symlink(self.fora / "marcador", self.pasta / "deps-espera")
        self.chave()
        self.assertIn("a espera falhou", self.direto(self.wt / "a0"))
        self.assertEqual(list((self.fora / "marcador").iterdir()), [])

    def test_disco_acima_do_limiar_ou_chave_com_modelo_nao_cria_espera(self):
        """P1.5 e P1.7: disco acima do limiar e chave que já tem modelo (mesmo sem usá-lo) não criam espera."""
        self.chave()
        with mock.patch.object(MOD, "uso_do_disco", return_value=MOD.LIMIAR_DISCO + 1):
            self.assertIn("disco acima", self.direto(self.wt / "a0"))
        self.assertEqual(self.esperas(), [])
        self.modelo(self.chave("a1"))
        self.env["CP_MODO"] = "falha"
        d = self.wt / "a2"
        self.instalou_a_propria(d, self.roda(d, "--instalar"), "clone de blocos falhou")
        self.assertIn("já tem modelo e âncora", self.direto(d))
        self.assertEqual(self.esperas(), [])

    def test_registro_fora_do_esquema_nao_cria_espera(self):
        """P1.6 (C7-cond-2): um caso por campo; o legítimo (árvore de 64 hex, pasta numa subpasta) passa."""
        self.chave()
        for muda in ({"versao": "12345"}, {"versao": 20}, {"arvores": ["xyz"]}, {"arvores": {"a" * 40: 1}}, {"pasta": ".."},
                     {"pasta": "a/b"}, {"pasta": "../x"}, {"lockfile": "outro.lock"}):
            with self.subTest(muda=muda):
                self.assertIn("sai do esquema", self.direto(self.wt / "a0", **muda))
                self.assertEqual(self.esperas(), [])
        self.assertTrue(MOD.registro_valido({"versao": "20", "arvores": ["b" * 64], "pasta": "web", "lockfile": "marca.lock"}, ["marca.lock"]))
        for fora in ({"versao": "20", "arvores": [], "pasta": ".", "lockfile": "marca.lock", "x": 1}, ["arvores", "lockfile", "pasta", "versao"]):
            self.assertFalse(MOD.registro_valido(fora, ["marca.lock"]), fora)

    def test_falha_da_espera_so_avisa_e_nao_deixa_metade(self):
        """P1.7: sem reflink, com o clone morto no meio, com a pasta das dependências ou a da espera trocada no clone, só
        avisa, sem espera completa nem metade; a stack sem `modelo` não cria espera."""
        (self.fora / "alvo-da-troca").mkdir()
        for i, modo in enumerate(("falha", "corta", "troca", "espera")):
            self.env["CP_MODO"] = modo
            self.chave(f"f{i}")
            self.assertIn("sem espera", self.direto(self.wt / f"f{i}"))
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
m = carregar("fc", sys.argv[1])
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
        return subprocess.run([sys.executable, "-I", "-c", CARGA + FILHO, str(tfc.BIN), str(self.dm), modo, str(self.fora)],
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


# C7, P2b (deps --selar --seco): docs/kanban/desenho-copia-leve-2112.md (seção 4, C7-chave e P2.11) e os ataques P2.* de
# docs/kanban/ataques-copia-leve-l6a-2112.md. A espera nasce do P1 de verdade (a cópia instala a própria); o teste a altera.
LOCK = json.dumps({"packages": {"": {"name": "r"}, "node_modules/nucleo": {"resolved": "pacotes/nucleo", "link": True}}})
INSTALA_SELAR = ["sh", "-c", "mkdir -p dm/.bin dm/@x && echo propria > dm/propria && cat marca.lock > dm/.marca"
                 " && ln -s ../propria dm/.bin/x && ln -s ../../pacotes/nucleo dm/@x/y"]
AUSENTES = {"raiz": "", "opcional": "optional", "nome_apos": "node_modules/", "citam": ["dependencies", "peerDependencies"],
            "plataforma": {"{0.sysname}-{0.machine}".format(os.uname()): {"os": ["linux", "any"], "cpu": ["x64", "any"],
                                                                          "libc": ["glibc", "any"]}}}
SPEC_SELAR = {"detecta": ["marca.lock", "outra.lock"], "comandos": [INSTALA_SELAR],
              "modelo": {**SPEC["modelo"], "conferencia": {"marca.lock": [".marca", "subconjunto-json:packages"]},
                         "ausentes": {"marca.lock": AUSENTES}}}
NODE_REACT = json.loads((tfc.BIN.parent.parent / "stacks" / "node-react" / "instalar.json").read_text())


class Selar(tfc.Base):
    pacote, roda, arquivos = tfc.Instalar.pacote, rapido.roda, tfc.Subpasta.arquivos
    escreve, chave, esperas, preparar, direto = Modelo.escreve, Modelo.chave, Modelo.esperas, Modelo.preparar, Modelo.direto

    def setUp(self):
        super().setUp()
        self.preparar_espera()

    @rapido.uma_vez_por_classe
    def preparar_espera(self):
        self.preparar()
        self.env.pop("SANDBOX_RUNTIME", None)  # o deps --selar roda fora do sandbox; o (h) o põe de volta
        shutil.rmtree(self.fora / "raiz")
        self.pacote(SPEC_SELAR)
        self.escreve("marca.lock", LOCK)
        self.k = self.chave()  # E1.4000: o --instalar deixa a espera
        [self.e] = self.esperas()
        self.registro = json.loads((self.e / "registro.json").read_text())

    def selar(self, *extra, cwd=None, **env):
        return subprocess.run([*rapido.programa(self.bin), "deps", *(extra or ("--selar", "--seco"))], cwd=cwd or self.origem,
                              env={**self.env, **env}, capture_output=True, text=True)

    def recusa(self, motivo, r=None, k=None):
        r = r or self.selar()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(f"recusaria {k or self.k}: {motivo}", r.stdout, r.stderr)
        self.assertNotIn("promoveria", r.stdout)
        self.assertNotIn("Traceback", r.stderr)
        return r

    def promove(self, r=None):
        r = r or self.selar()
        self.assertEqual((r.returncode, r.stdout), (0, f"promoveria {self.k} (espera {self.e.name})\n"), r.stderr)

    def grava(self, nome, dados):
        (self.e / nome).write_bytes(dados if isinstance(dados, bytes) else json.dumps(dados).encode())

    def remanifesta(self):
        self.grava("manifesto.json", MOD.manifesto(str(self.e / "dm")))

    def fotografia(self):
        """Cada caminho da pasta das cópias e da de fora (estado incluído): tipo, modo, mtime e os bytes ou o alvo do link."""
        foto = {}
        for raiz in (self.pasta, self.fora):
            for pasta, dirs, arqs in os.walk(raiz):
                for n in dirs + arqs:
                    c = os.path.join(pasta, n)
                    s = os.lstat(c)
                    corpo = os.readlink(c) if os.path.islink(c) else Path(c).read_bytes() if os.path.isfile(c) else ""
                    foto[c] = (s.st_mode, s.st_mtime_ns, corpo)
        return foto

    def test_espera_integra_promoveria_sem_escrever_nada(self):
        """(a) A espera honesta, com os links legítimos (.bin e o de workspace), promoveria; a árvore fica igual byte a byte."""
        self.assertEqual(os.readlink(self.e / "dm" / "@x" / "y"), "../../pacotes/nucleo")
        antes = self.fotografia()
        self.promove()
        self.assertEqual(self.fotografia(), antes)
        self.assertFalse((self.fora / "estado").exists())

    def test_registro_fora_do_esquema_recusa(self):
        """(b) C7-cond-2: campo a mais, tipo errado, pasta `../x`, lockfile fora de `detecta`."""
        for muda in ({"x": 1}, {"versao": 20}, {"arvores": "a" * 40}, {"pasta": "../x"}, {"lockfile": "nada.lock"}):
            with self.subTest(muda=muda):
                self.grava("registro.json", {**self.registro, **muda})
                self.recusa("o registro sai do esquema")
        self.grava("registro.json", [])
        self.recusa("o registro sai do esquema")
        self.grava("registro.json", self.registro)
        self.promove()

    def test_stack_da_espera_e_a_do_lockfile_com_modelo(self):
        """A espera vai à stack com `modelo` cujo `detecta` tem o lockfile, entre outras: uma sem modelo e outra de outro lockfile."""
        stacks = self.bin.parent.parent / "stacks"
        for nome, spec in (("a-sem-modelo", {"detecta": ["marca.lock"], "comandos": [["true"]]}),
                           ("b-outra", {**SPEC_SELAR, "detecta": ["z.lock"]})):
            (stacks / nome).mkdir()
            (stacks / nome / "instalar.json").write_text(json.dumps(spec))
        self.promove()

    def test_no_projeto_a_espera_fica_em_forge_do_projeto(self):
        """No projeto (.forge/config.json, sem .claude-plugin), as cópias ficam em <projeto>/.forge/wt e as esperas em
        <projeto>/.forge/deps-espera, onde o P1 as põe."""
        (self.origem / ".forge" / "wt").mkdir(parents=True)
        (self.origem / ".forge" / "config.json").write_text("{}")
        (self.pasta / "deps-espera").rename(self.origem / ".forge" / "deps-espera")
        self.e = self.origem / ".forge" / "deps-espera" / self.e.name
        self.promove()

    def test_registro_e_manifesto_grandes_ou_aninhados_recusam(self):
        """(b) e P2.10: o registro de 10 MB (JSON válido com brancos no fim) e o aninhado demais; o manifesto acima de 64 MiB e o
        aninhado demais: recusa, sem RecursionError solto. No registro, o aninhado que cabe em 64 KiB o Python 3.14 lê (e o esquema
        recusa); no manifesto, o fundo vira `ilegível` ou, onde a pilha da máquina deixa lê-lo, não bate com a pasta. O ramo do
        RecursionError é provado por erro injetado em LimpaEspera."""
        fundo = b"[" * 200000 + b"]" * 200000
        for nome, dados, motivo in (("registro.json", json.dumps(self.registro).encode() + b" " * (10 << 20), "ilegível"),
                                    ("registro.json", b"[" * 30000 + b"]" * 30000, ""), ("manifesto.json", fundo, ""),
                                    ("manifesto.json", (self.e / "manifesto.json").read_bytes() + b" " * (64 << 20), "ilegível")):
            with self.subTest(nome=nome, motivo=motivo):
                original = (self.e / nome).read_bytes()
                self.grava(nome, dados)
                try:
                    saida = self.recusa(motivo).stdout
                finally:
                    self.grava(nome, original)
                if dados is fundo:
                    self.assertRegex(saida, r": (ilegível \(RecursionError|o manifesto\.json não bate com a pasta da espera)")
                else:
                    self.assertIn({"ilegível": "acima de"}.get(motivo, "recusaria"), saida)
        self.promove()

    def renomeia(self, **muda):
        """A espera renomeada para a chave dos dados da cópia com `muda` (a conta honesta do C6a) e o registro com `muda`."""
        d = self.wt / "a0"
        with mock.patch.dict(os.environ, self.env):
            dados, _ = MOD.componentes(str(d), str(d), "marca.lock", SPEC_SELAR["modelo"], SPEC_SELAR["comandos"])
        chave = MOD.chave_de({**dados, **muda})
        self.grava("registro.json", {**self.registro, **muda})
        novo = self.e.with_name(f"{chave}-{self.e.name[65:]}")
        self.e.rename(novo)
        self.e, self.k = novo, chave

    def test_chave_recomposta_diferente_do_nome_recusa(self):
        """(c) P2.1: a espera com o nome de outra chave e o registro com outra versão (no esquema) não batem com a conta."""
        self.renomeia()
        self.promove()
        self.grava("registro.json", {**self.registro, "versao": "21"})
        self.recusa("a chave recomposta difere do nome da espera")
        self.grava("registro.json", self.registro)
        self.e.rename(self.e.with_name("f" * 64 + self.e.name[64:]))
        self.recusa("a chave recomposta difere do nome da espera", k="f" * 64)

    def test_arvore_a_mais_e_a_menos_recusa(self):
        """(d) C7-cond-3: com a chave recomposta certa, o número de árvores tem de ser o de dependências locais do lockfile."""
        for arvores in ([], [*self.registro["arvores"], "c" * 40]):
            with self.subTest(arvores=len(arvores)):
                self.renomeia(arvores=arvores)
                self.recusa("o número de árvores difere")

    def test_link_de_pasta_ou_para_fora_recusa(self):
        """(e) P2.6: deps-espera e a espera como link; dentro da espera, link absoluto, para fora e para a pasta de cima da cópia."""
        for nome, alvo in (("abs", "/etc/passwd"), ("sai", "../../fora"), ("sobe", "../..")):
            with self.subTest(alvo=alvo):
                os.symlink(alvo, self.e / "dm" / nome)
                self.remanifesta()
                self.recusa(f"link absoluto ou para fora da cópia ({nome!r})")
                os.unlink(self.e / "dm" / nome)
        self.remanifesta()
        self.promove()
        self.e.rename(self.fora / "esp")
        os.symlink(self.fora / "esp", self.e)
        self.recusa("ilegível")
        esperas = self.pasta / "deps-espera"
        esperas.rename(self.fora / "esperas")
        os.symlink(self.fora / "esperas", esperas)
        r = self.selar()
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("recusaria deps-espera: não abre sem seguir link", r.stdout)

    def test_link_que_passa_por_outro_link_e_resolvido(self):
        """P2.6 (S1 do review, A1 do QA, S3 da segurança): o `..` depois de um link da espera sobe do alvo dele; o laço recusa; o
        link que passa por outro e fica dentro promove."""
        for pares in ((("s", ".."), ("l", "s/../fora")), (("s", "."), ("o", "s/../..")),
                      (("x", "."), ("y", "x/x/x/../../../../fora-alvo")), (("a", "b"), ("b", "a")), (("x", "/etc"), ("y", "x/z"))):
            with self.subTest(pares=pares):
                for nome, alvo in pares:
                    os.symlink(alvo, self.e / "dm" / nome)
                self.remanifesta()
                self.assertIn("link absoluto ou para fora da cópia (", self.recusa("").stdout)
                for nome, _ in pares:
                    os.unlink(self.e / "dm" / nome)
        os.symlink(".", self.e / "dm" / "s")
        os.symlink("s/s/propria", self.e / "dm" / "ok")
        os.symlink("@x/../..", self.e / "dm" / "topo")  # a pasta do caminho não é link: só sobe um nível
        self.remanifesta()
        self.promove()
        links = {"x": "/etc", "s": "..", "y": "x/z", "q": "../z/s/.."}  # o link absoluto no meio; o `s` de fora do modelo é texto
        self.assertTrue(MOD.fora_da_copia(".", "dm", "y", links["y"], links))
        self.assertFalse(MOD.fora_da_copia(".", "dm", "q", links["q"], links))

    def test_nome_com_controle_sai_escapado(self):
        """A1 da segurança (S1, S2): o nome da espera com quebra de linha, o do link com ESC e o caminho no erro saem com `!r`; nada
        forja a linha `promoveria` nem chega cru ao terminal."""
        falso = "lixo\npromoveria " + "a" * 64 + " (espera " + "a" * 64 + "-" + "0" * 16
        (self.pasta / "deps-espera" / falso).mkdir()
        os.symlink("/etc", self.e / "dm" / "a\x1b[2K\rpromoveria")
        self.remanifesta()
        r = self.selar()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual([x[:9] for x in r.stdout.splitlines()], ["recusaria"] * 2, r.stdout)
        self.assertIn(repr(falso), r.stdout)
        self.assertNotIn("\x1b", r.stdout)
        os.unlink(self.e / "dm" / "a\x1b[2K\rpromoveria")
        (self.pasta / "deps-espera" / falso).rmdir()
        os.mkfifo(self.e / "dm" / "f\x1bla")
        self.assertIn("f\\x1bla", self.recusa("ilegível").stdout)
        self.assertNotIn("\x1b", self.selar().stdout)

    def test_livres_no_sandbox_tem_a_pasta_das_copias(self):
        """A3 da segurança: o `selar` dá a pasta das cópias já lida; os outros modos seguem com a `raiz()`."""
        with mock.patch.dict(os.environ, {"HOME": str(self.home)}), mock.patch.object(MOD, "raiz", return_value=str(self.fora / "r")):
            self.assertIn(str(self.fora / "r"), MOD.livres_no_sandbox(str(self.fora)))
            self.assertNotIn(str(self.fora / "r"), MOD.livres_no_sandbox(str(self.fora), str(self.fora / "c")))
            self.assertIn(str(self.fora / "c"), MOD.livres_no_sandbox(str(self.fora), str(self.fora / "c")))

    def test_nivel_forge_do_projeto_como_link_recusa(self):
        """P2.6 (A4 e S5 da segurança): no projeto, `.forge` trocado por link para uma pasta de fora não é seguido."""
        (self.fora / "forge-real" / "wt").mkdir(parents=True)
        (self.fora / "forge-real" / "config.json").write_text("{}")
        (self.pasta / "deps-espera").rename(self.fora / "forge-real" / "deps-espera")
        os.symlink(self.fora / "forge-real", self.origem / ".forge")
        r = self.selar()
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("recusaria deps-espera: não abre sem seguir link", r.stdout)
        self.assertNotIn("promoveria", r.stdout)

    def test_config_como_link_ou_fifo_recusa(self):
        """P2.5 e P2.6: a config da espera (vazia, como a da cópia) trocada por link para um vazio de fora ou por FIFO não é lida."""
        (self.fora / "vazio").write_bytes(b"")
        (self.e / ".cfg").unlink()
        os.symlink(self.fora / "vazio", self.e / ".cfg")
        self.recusa("ilegível")
        (self.e / ".cfg").unlink()
        os.mkfifo(self.e / ".cfg")
        self.recusa("ilegível")

    def test_lockfile_sem_conferencia_recusa(self):
        """(f) P2.11: a stack sem `conferencia` do lockfile (como o pnpm no node-react) recusa (fecha); o node-react só tem a do npm."""
        shutil.rmtree(self.fora / "raiz")
        self.pacote({**SPEC_SELAR, "modelo": {**SPEC_SELAR["modelo"], "conferencia": {"outra.lock": [".outra", "igual"]}}})
        self.recusa("o instalar.json não declara o arquivo de conferência de marca.lock (modelo.conferencia)")
        self.assertTrue(MOD.modelo_valido(NODE_REACT["modelo"]))
        self.assertEqual(NODE_REACT["modelo"]["conferencia"], {"package-lock.json": [".package-lock.json", "subconjunto-json:packages"]})

    def test_arquivo_de_conferencia_diferente_do_lockfile_recusa(self):
        """(g) P2.11: `subconjunto-json:packages` com uma entrada mudada ou a mais; `igual` com um byte a mais."""
        pacotes = json.loads(LOCK)["packages"]
        for packages in ({**pacotes, "node_modules/nucleo": {"resolved": "outro", "link": True}}, {**pacotes, "node_modules/z": {}}):
            with self.subTest(packages=sorted(packages)):
                self.grava("dm/.marca", {"packages": packages})
                self.remanifesta()
                self.recusa(".marca difere de marca.lock (subconjunto-json:packages)")
        self.grava("dm/.marca", {"packages": {"node_modules/nucleo": pacotes["node_modules/nucleo"]}})
        self.remanifesta()
        self.promove()
        shutil.rmtree(self.fora / "raiz")
        self.pacote({**SPEC_SELAR, "modelo": {**SPEC_SELAR["modelo"], "conferencia": {"marca.lock": [".marca", "igual"]}}})
        self.grava("dm/.marca", LOCK.encode())
        self.remanifesta()
        self.promove()
        self.grava("dm/.marca", LOCK.encode() + b" ")
        self.remanifesta()
        self.recusa(".marca difere de marca.lock (igual)")

    def test_manifesto_diferente_da_pasta_recusa(self):
        (self.e / "dm" / "propria").write_text("trocada\n")
        self.recusa("o manifesto.json não bate com a pasta da espera")

    def test_dentro_do_sandbox_sai_2_sem_ler(self):
        """(h) P2.12."""
        r = self.selar(SANDBOX_RUNTIME="1")
        self.assertEqual((r.returncode, r.stdout), (2, ""), r.stderr)
        self.assertIn("fora do sandbox", r.stderr)

    def test_estado_que_cruza_o_sandbox_recusa_antes_de_ler(self):
        """P2.3: a pasta de estado dentro da pasta das cópias, e o allowWrite do usuário dentro da pasta de estado."""
        r = self.selar(XDG_STATE_HOME=str(self.pasta / "estado"))
        self.assertEqual((r.returncode, r.stdout), (2, ""), r.stderr)
        (self.home / ".claude").mkdir()
        (self.home / ".claude" / "settings.json").write_text(json.dumps(
            {"sandbox": {"filesystem": {"allowWrite": [str(self.fora / "estado" / "forge" / "sub")]}}}))
        r = self.selar()
        self.assertEqual((r.returncode, r.stdout), (2, ""), r.stderr)
        self.assertIn("se cruzam", r.stderr)

    def test_nao_roda_programa_do_path(self):
        """(i) P2.2 (e A3 da segurança): com PATH vazio, promoveria; com node, npm e git falsos no PATH (o git chama o real), o
        marcador deles nunca aparece."""
        self.promove(self.selar(PATH=""))
        falsos = self.fora / "falsos"
        falsos.mkdir()
        real = shutil.which("git", path=self.env["PATH"])
        for n, resto in (("node", ""), ("npm", ""), ("git", f'exec {real} "$@"\n')):
            (falsos / n).write_text(f"#!/bin/sh\ntouch {self.fora / 'marcador'}\n{resto}")
            (falsos / n).chmod(0o755)
        self.promove(self.selar(PATH=f"{falsos}:{self.env['PATH']}"))
        self.assertFalse((self.fora / "marcador").exists())

    def test_regra_de_opcoes(self):
        """Como a do base: o deps só com --selar, o --selar só do deps, sem destino; fora do repositório, recusa."""
        for argv in (("--seco",), ("x", "--selar"), ("x", "--selar", "--seco")):
            with self.subTest(argv=argv):
                r = self.selar(*argv)
                self.assertEqual((r.returncode, r.stdout), (2, ""), r.stderr)
        r = subprocess.run([sys.executable, "-I", str(self.bin), "varrer", "--selar", "--seco"], cwd=self.origem, env=self.env,
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 2, r.stderr)
        r = self.selar(cwd=self.fora)
        self.assertEqual((r.returncode, r.stdout), (2, ""), r.stderr)
        self.assertIn("repositório principal", r.stderr)

    def test_nome_fora_do_formato_espera_sem_registro_e_sem_esperas(self):
        """O nome fora de <chave>-<16 hex> recusa; a espera sem registro.json (em escrita) fica de fora; sem deps-espera, rc 0."""
        (self.pasta / "deps-espera" / "lixo").mkdir()
        (self.pasta / "deps-espera" / f"{self.k}-{'0' * 16}").mkdir()
        r = self.selar()
        self.assertEqual(r.stdout, f"promoveria {self.k} (espera {self.e.name})\nrecusaria 'lixo': nome fora de <chave>-<16 hex> (espera 'lixo')\n")
        shutil.rmtree(self.pasta / "deps-espera")
        r = self.selar()
        self.assertEqual((r.returncode, r.stdout), (0, ""), r.stderr)

    def test_instalar_json_invalido_sai_1(self):
        (self.bin.parent.parent / "stacks" / "falsa" / "instalar.json").write_text("{")
        r = self.selar()
        self.assertEqual((r.returncode, r.stdout), (1, ""), r.stderr)
        self.assertIn("instalar.json inválido", r.stderr)
        self.assertNotIn("Traceback", r.stderr)
        r = self.roda(self.wt / "i1", "--instalar")  # o instalar lê as stacks pela mesma função
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("instalar.json inválido", r.stderr)
        self.assertNotIn("Traceback", r.stderr)

    def test_confere_so_com_objetos_dos_dois_lados(self):
        """P2.11: no `subconjunto-json`, o arquivo ou o lockfile que não é objeto, ou sem o campo, não bate (nem o vazio)."""
        modo = "subconjunto-json:packages"
        for conf, lock in ((b"[]", LOCK), (b"{}", LOCK), (b'{"packages": {}}', b"{}"), (b'{"packages": {}}', b"[]")):
            with self.subTest(conf=conf, lock=lock):
                self.assertFalse(MOD.confere(conf, lock.encode() if isinstance(lock, str) else lock, modo))
        self.assertTrue(MOD.confere(b'{"packages": {}}', LOCK.encode(), modo))

    def test_conferencia_fora_do_formato_e_invalida(self):
        """P2.11: `modelo.conferencia` é objeto de lockfile -> [arquivo da pasta do modelo, `igual` ou `subconjunto-json:<campo>`]."""
        base = SPEC_SELAR["modelo"]
        for conf in ([], {"m": "ab"}, {"m": {0: ".x", 1: "igual"}}, {"m": [".x", "igual", "z"]}, {"m": ["a/b", "igual"]},
                     {"m": ["..", "igual"]}, {"m": [".x", "outro"]}, {"m": [".x", "subconjunto-json:"]}):
            with self.subTest(conf=conf):
                self.assertFalse(MOD.modelo_valido({**base, "conferencia": conf}))
        self.assertTrue(MOD.modelo_valido({**base, "conferencia": {"m": [".x", "igual"]}}))
        self.assertTrue(MOD.modelo_valido(SPEC["modelo"]), "sem `conferencia`, o modelo segue válido")

    # Os dois sentidos (docs/kanban/desenho-copia-dois-sentidos-2212.md, T1 a T10): o que o lockfile pede e não foi instalado
    def instalou(self, faltam, presentes=None, raiz=None, sem_raiz=False):
        """A espera honesta, com a chave recomposta, de um lockfile com a raiz, o nucleo, os `presentes` e os `faltam`; o arquivo de
        conferência tem só o nucleo e os `presentes` (o npm nunca grava a raiz nele)."""
        nucleo = {"node_modules/nucleo": json.loads(LOCK)["packages"]["node_modules/nucleo"]}
        instalados = {**nucleo, **(presentes or {})}
        lock = json.dumps({"packages": {**({} if sem_raiz else {"": raiz or {"name": "r"}}), **instalados, **faltam}}).encode()
        d = self.wt / "a0"
        with mock.patch.dict(os.environ, self.env):
            dados, _ = MOD.componentes(str(d), str(d), "marca.lock", SPEC_SELAR["modelo"], SPEC_SELAR["comandos"])
        self.grava("marca.lock", lock)
        self.grava("dm/.marca", {"packages": instalados})
        self.remanifesta()
        self.k = MOD.chave_de({**dados, "lock": hashlib.sha256(lock).hexdigest()})
        novo = self.e.with_name(f"{self.k}-{self.e.name[65:]}")
        self.e.rename(novo)
        self.e = novo

    def falta(self, *nomes):
        self.recusa(f".marca: falta {len(nomes)} de marca.lock ({nomes[0]!r})")

    def test_t1_dependencia_ausente_que_nao_e_opcional_recusa(self):
        """Também a de outra plataforma, a que ninguém cita e a com `optional` que não é exatamente `true`."""
        for x in ({"dev": True}, {"os": ["darwin"]}, {"optional": 1, "os": ["darwin"]}):
            with self.subTest(x=x):
                self.instalou({"node_modules/x": x})
                self.falta("node_modules/x")

    def test_t2_conferencia_vazia_com_pacotes_no_lockfile_recusa(self):
        self.grava("dm/.marca", {"packages": {}})
        self.remanifesta()
        self.falta("node_modules/nucleo")

    def test_t3_so_a_raiz_ausente_promove(self):
        self.instalou({})
        self.promove()

    def test_t4_opcional_citado_de_outra_plataforma_promove(self):
        """Um só por `os`, um só por `cpu` e um só por `libc`, os três citados pela raiz."""
        aqui = {"optional": True, "os": ["linux"], "cpu": ["x64"], "libc": ["glibc"]}
        for campo, valor in (("os", "darwin"), ("cpu", "arm64"), ("libc", "musl")):
            with self.subTest(campo=campo):
                self.instalou({"node_modules/@s/x": {**aqui, campo: [valor]}}, raiz={"dependencies": {"@s/x": "1"}})
                self.promove()

    def test_t5_opcional_desta_plataforma_citado_recusa(self):
        """Citado só por um presente (também de dentro de outro pacote) ou só pela raiz: a instalação dele falhou."""
        aqui, cita = {"optional": True, "os": ["linux"], "cpu": ["x64"]}, {"peerDependencies": {"@s/x": "1"}}
        self.instalou({"node_modules/p/node_modules/@s/x": aqui}, presentes={"node_modules/p": cita})
        self.falta("node_modules/p/node_modules/@s/x")
        self.instalou({"node_modules/@s/x": aqui}, raiz=cita)
        self.falta("node_modules/@s/x")

    def test_t6_opcional_citado_so_por_ausente_promove(self):
        """A sobra de um opcional de outra plataforma; o campo de citação que não é objeto é ignorado."""
        self.instalou({"node_modules/w": {"optional": True, "cpu": ["wasm32"], "dependencies": {"sobra": "1"}},
                       "node_modules/sobra": {"optional": True}},
                      presentes={"node_modules/p": {"dependencies": 7}}, raiz={"dependencies": {"w": "1"}})
        self.promove()

    def test_t7_campo_que_nao_prova_outra_plataforma_recusa(self):
        for so in (["!win32"], ["any"], ["darwin", "linux"], [], "darwin", {"darwin": 1}, [["darwin"]], None):
            with self.subTest(so=so):
                self.instalou({"node_modules/x": {"optional": True, "os": so}}, raiz={"dependencies": {"x": "1"}})
                self.falta("node_modules/x")

    def test_t8_lockfile_sem_raiz_ou_com_entrada_que_nao_e_objeto_recusa(self):
        self.instalou({}, sem_raiz=True)
        self.recusa("ilegível (ValueError")
        self.instalou({"node_modules/x": 1})
        self.recusa("ilegível (ValueError")

    def sharp_oxide(self):
        """O lockfile e a conferência que o npm 11.21.3 gravou no Linux x64 para `sharp` com `@tailwindcss/oxide` (sem os campos
        integrity, resolved, license, funding e engines), com as ausências do node-react; a tabela x64 vale em qualquer máquina."""
        real = NODE_REACT["modelo"]["ausentes"]["package-lock.json"]
        self.com_ausentes({"marca.lock": {**real, "plataforma": {next(iter(AUSENTES["plataforma"])): real["plataforma"]["Linux-x86_64"]}}})
        return json.loads((Path(__file__).parent / "fixtures" / "copia-deps" / "sharp-oxide.json").read_text())

    def test_t11_presente_que_usa_a_copia_aninhada_nao_cita_a_do_topo(self):
        """A1 do QA em e06b4ec: o `@emnapi/runtime` e o `tslib` do topo faltam, e quem os cita tem a cópia aninhada."""
        f = self.sharp_oxide()
        self.assertLessEqual({"node_modules/@emnapi/runtime", "node_modules/tslib"}, set(f["faltam"]))
        self.instalou(**f)
        self.promove()

    def test_t12_a_copia_aninhada_que_falta_recusa(self):
        """O mesmo caso com a aninhada ausente: a do topo no lockfile não a substitui."""
        f, k = self.sharp_oxide(), "node_modules/@tailwindcss/oxide-wasm32-wasi/node_modules/tslib"
        f["faltam"][k] = f["presentes"].pop(k)
        self.instalou(**f)
        self.falta(k)

    def test_t13_sem_copia_aninhada_vale_a_da_pasta_de_cima(self):
        """Quem cita de dentro de outro pacote, ou de um pacote local, usa a do topo; se ela falta, recusa."""
        for quem in ("node_modules/p/node_modules/@s/q", "pacotes/w"):
            with self.subTest(quem=quem):
                self.instalou({"node_modules/@s/x": {"optional": True}}, presentes={quem: {"dependencies": {"@s/x": "1"}}})
                self.falta("node_modules/@s/x")

    def com_ausentes(self, ausentes):
        shutil.rmtree(self.fora / "raiz")
        self.pacote({**SPEC_SELAR, "modelo": {**SPEC_SELAR["modelo"], "ausentes": ausentes}})

    def test_t9_sem_ausentes_do_lockfile_ou_plataforma_fora_da_tabela_recusa(self):
        self.com_ausentes({"outra.lock": AUSENTES})
        self.recusa("o instalar.json não declara as ausências aceitas de marca.lock (modelo.ausentes)")
        [tabela] = AUSENTES["plataforma"].values()
        self.com_ausentes({"marca.lock": {**AUSENTES, "plataforma": {"Outra-x": tabela}}})
        self.instalou({"node_modules/x": {"optional": True, "os": ["darwin"]}}, raiz={"dependencies": {"x": "1"}})
        self.falta("node_modules/x")

    def test_t10_ausentes_fora_do_formato_e_invalido(self):
        valido = lambda a: MOD.modelo_valido({**SPEC_SELAR["modelo"], "ausentes": a})  # noqa: E731
        sem_citam = {c: v for c, v in AUSENTES.items() if c != "citam"}
        for a in ([], {"m": []}, {"m": sorted(AUSENTES)}, {"m": sem_citam}, {"m": {**AUSENTES, "x": 1}},
                  *({"m": {**AUSENTES, **muda}} for muda in (
                      {"raiz": None}, {"opcional": ""}, {"opcional": 1}, {"nome_apos": ""}, {"citam": []}, {"citam": "ab"},
                      {"citam": [1]}, {"citam": [""]}, {"plataforma": []}, {"plataforma": {}}, {"plataforma": ["p"]}, {"plataforma": {"p": ["os"]}},
                      {"plataforma": {"p": {}}}, {"plataforma": {"p": {"os": []}}}, {"plataforma": {"p": {"os": "linux"}}}))):
            with self.subTest(a=a):
                self.assertFalse(valido(a))
        self.assertTrue(valido({"m": AUSENTES}))
        self.assertEqual(sorted(NODE_REACT["modelo"]["ausentes"]), ["package-lock.json"])
        self.assertTrue(MOD.modelo_valido(NODE_REACT["modelo"]))


GANCHO = """import errno, os, sys
m = carregar("forge_copia_gancho", sys.argv[1])
rename, gravar, conferir = os.rename, m.gravar, m.conferir_espera
{gancho}
sys.exit(m.main(["deps", "--selar"]))
"""


NPM_FALSO = f"""#!{sys.executable} -I
import json, os
pacotes = json.load(open("package-lock.json"))["packages"]
so_prod = os.environ.get("NODE_ENV") == "production"
instala = {{k: v for k, v in pacotes.items() if k and "os" not in v and not (so_prod and v.get("dev"))}}
for k in instala:
    os.makedirs(k)
json.dump({{"packages": instala}}, open("node_modules/.package-lock.json", "w"))
"""


class Promover(tfc.Base):
    """C7 (P2c): deps --selar sem --seco. Ataques P2.4, P2.7, P2.8 e P2.9 de docs/kanban/ataques-copia-leve-l6a-2112.md."""
    pacote, roda, arquivos = tfc.Instalar.pacote, rapido.roda, tfc.Subpasta.arquivos
    escreve, chave, esperas, preparar, direto = Modelo.escreve, Modelo.chave, Modelo.esperas, Modelo.preparar, Modelo.direto
    selar, preparar_espera, fotografia = Selar.selar, Selar.preparar_espera, Selar.fotografia

    def setUp(self):
        super().setUp()
        self.preparar_espera()
        self.deps = self.pasta / "deps"
        self.na_casa(self.pasta)
        self.lista = json.loads((self.e / "manifesto.json").read_text())

    def na_casa(self, casa):
        """As âncoras que o teste espera: as da casa dada, na pasta só dela (E1.3429)."""
        self.ancoras = self.fora / "estado" / "forge" / "deps" / id_da_casa(casa)
        self.ancora, self.novo = self.ancoras / f"{self.k}.manifesto", self.ancoras / f"{self.k}.manifesto.novo"

    def gancho(self, codigo):
        """O deps --selar real num filho, com `codigo` trocando os passos dele (a espera e a chave em sys.argv)."""
        return subprocess.run([sys.executable, "-I", "-c", CARGA + GANCHO.format(gancho=codigo), str(self.bin), str(self.e), self.k],
                              cwd=self.origem, env=self.env, capture_output=True, text=True)

    def promovida(self, r):
        self.assertEqual((r.returncode, r.stdout), (0, f"promovida {self.k} (espera {self.e.name})\n"), r.stderr)
        self.assertFalse(self.e.exists())
        self.assertEqual(json.loads(self.ancora.read_text()), self.lista)
        self.assertFalse(self.novo.exists())

    def recusada(self, r, motivo, sai=False):
        """Recusa sem traceback e sem âncora final; a espera fica no lugar, ou, com `sai`, foi apagada na rodada (E1.3445)."""
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(f"recusada {self.k}: ", r.stdout, r.stderr)
        self.assertIn(motivo, r.stdout)
        self.assertNotIn("promovida", r.stdout)
        self.assertNotIn("Traceback", r.stderr)
        self.assertEqual((os.path.lexists(self.e), "; apagada\n" in r.stdout), (not sai, sai), r.stdout)
        if not sai:
            self.assertEqual(MOD.manifesto(str(self.e / "dm")), self.lista)

    def copia_nova(self, nome="n1"):
        d = self.wt / nome
        r = self.roda(d, "--instalar")
        self.assertEqual(r.returncode, 0, r.stderr)
        return d, r

    def test_promove_e_a_copia_nova_usa_o_modelo(self):
        self.promovida(self.selar("--selar"))
        self.assertTrue((self.ancoras / f"{self.k}.uso").is_file())
        self.assertEqual(MOD.manifesto(str(self.deps / self.k / "dm")), self.lista)
        d, r = self.copia_nova()
        self.assertEqual((d / "dm" / ".forge-deps").read_text(), self.k, r.stderr)

    def test_no_projeto_o_modelo_fica_em_forge_do_projeto(self):
        (self.origem / ".forge" / "wt").mkdir(parents=True)
        (self.origem / ".forge" / "config.json").write_text("{}")
        (self.pasta / "deps-espera").rename(self.origem / ".forge" / "deps-espera")
        self.e = self.origem / ".forge" / "deps-espera" / self.e.name
        self.na_casa(self.origem / ".forge")
        self.promovida(self.selar("--selar"))
        self.assertTrue((self.origem / ".forge" / "deps" / self.k / "dm" / "propria").is_file())

    def test_espera_que_nao_confere_nao_e_promovida(self):
        (self.e / "dm" / "propria").write_text("trocada\n")
        self.lista = MOD.manifesto(str(self.e / "dm"))
        self.recusada(self.selar("--selar"), "o manifesto.json não bate", sai=True)
        self.assertFalse(self.ancora.exists() or self.novo.exists() or (self.deps / self.k).exists())

    def sem_modelo(self):
        self.assertFalse(self.ancora.exists() or self.novo.exists() or (self.deps / self.k).exists())

    def test_instalacao_incompleta_nao_vira_modelo(self):
        """Sonda S1 do review de b829e80, com o instalar.json real do node-react e um npm falso, sem rede:
        stack node-react real, `NODE_ENV=production`, `--instalar`, `deps --selar`, cópia nova sem a variável
        A incompleta é recusada e a cópia nova instala a própria, com `isarray` (dev); a completa é promovida."""
        shutil.rmtree(self.e)
        shutil.rmtree(self.fora / "raiz")
        self.pacote(NODE_REACT)
        for nome, corpo in (("node", "#!/bin/sh\necho v20.11.1\n"), ("npm", NPM_FALSO)):
            (self.fora / "fbin" / nome).write_text(corpo)
            (self.fora / "fbin" / nome).chmod(0o755)
        self.escreve("package-lock.json", json.dumps({"packages": {
            "": {"dependencies": {"is-number": "7"}, "devDependencies": {"isarray": "2"}, "optionalDependencies": {"fsevents": "2"}},
            "node_modules/is-number": {}, "node_modules/isarray": {"dev": True},
            "node_modules/fsevents": {"optional": True, "os": ["darwin"]}}}))
        with mock.patch.dict(self.env, {"NODE_ENV": "production"}):
            self.assertFalse((self.copia_nova("p1")[0] / "node_modules" / "isarray").exists())
        self.env.pop("NODE_ENV", None)
        [e] = self.esperas()
        self.k = e.name[:64]
        self.na_casa(self.pasta)
        r = self.selar("--selar")
        self.assertIn(f"recusada {self.k}: .package-lock.json: falta 1 de package-lock.json ('node_modules/isarray')", r.stdout, r.stderr)
        self.sem_modelo()
        self.assertTrue((self.copia_nova("p2")[0] / "node_modules" / "isarray").is_dir())
        self.assertFalse(e.exists())  # E1.3445: a recusada pelo conteúdo sai na rodada
        self.assertEqual(len(self.esperas()), 1)  # a da p2, completa
        self.assertIn(f"promovida {self.k} ", self.selar("--selar").stdout)
        d, r = self.copia_nova("p4")
        self.assertIn("veio do modelo conferido", r.stderr)
        self.assertTrue((d / "node_modules" / "isarray").is_dir())

    def test_conferencia_trocada_entre_o_walk_e_a_releitura_recusa(self):
        """Sonda S1 da segurança em b829e80:
        espera com a conferência adulterada e manifesto coerente; `ler_teto` dela devolve os bytes do lockfile (troca entre o walk e a releitura); `deps --selar`"""
        (self.e / "dm" / ".marca").write_text(json.dumps({"packages": {"node_modules/mau": {}}}))
        self.lista = MOD.manifesto(str(self.e / "dm"))
        (self.e / "manifesto.json").write_text(json.dumps(self.lista))
        self.recusada(self.gancho(
            "ler = m.ler_teto\n"
            "m.ler_teto = lambda n, *a: open(sys.argv[2] + '/marca.lock', 'rb').read() if n == '.marca' else ler(n, *a)"),
            ".marca mudou durante a conferência", sai=True)
        self.sem_modelo()

    def test_conferencia_link_trocado_por_arquivo_na_releitura_recusa(self):
        """Sonda S2 da segurança em e06b4ec:
        conferência da espera como link com alvo `<sha256 do lockfile>` e manifesto coerente; `ler_teto` dela devolve os bytes do lockfile; `deps --selar`"""
        marca = self.e / "dm" / ".marca"
        marca.unlink()
        marca.symlink_to(hashlib.sha256((self.e / "marca.lock").read_bytes()).hexdigest())
        self.lista = MOD.manifesto(str(self.e / "dm"))
        (self.e / "manifesto.json").write_text(json.dumps(self.lista))
        self.recusada(self.gancho(
            "ler = m.ler_teto\n"
            "m.ler_teto = lambda n, *a: open(sys.argv[2] + '/marca.lock', 'rb').read() if n == '.marca' else ler(n, *a)"),
            ".marca mudou durante a conferência", sai=True)
        self.sem_modelo()

    def test_p2_4_mudanca_depois_da_conferencia_nao_entra_na_ancora(self):
        """O arquivo muda entre a conferência e o rename: a âncora é a lista que bateu, e a cópia seguinte instala a própria."""
        self.promovida(self.gancho(
            "def troca(*a):\n    r = conferir(*a)\n    open(sys.argv[2] + '/dm/propria', 'w').write('do agente')\n    return r\n"
            "m.conferir_espera = troca"))
        self.assertEqual((self.deps / self.k / "dm" / "propria").read_text(), "do agente")
        d, r = self.copia_nova()
        self.assertIn("não bate com a âncora", r.stderr)
        self.assertEqual((d / "dm" / "propria").read_text(), "propria\n")

    def test_p2_7_destino_ocupado_recusa(self):
        """Pasta vazia (o rename passaria por cima), link, link quebrado e arquivo em deps/<chave>: recusa, e o destino fica."""
        alvo = self.deps / self.k
        self.deps.mkdir()
        (self.fora / "alvo").mkdir()
        for nome, cria in (("pasta vazia", alvo.mkdir), ("link", lambda: alvo.symlink_to(self.fora / "alvo")),
                           ("link quebrado", lambda: alvo.symlink_to(self.fora / "nada")), ("arquivo", lambda: alvo.write_text("x"))):
            with self.subTest(nome):
                cria()
                antes = os.lstat(alvo)
                self.recusada(self.selar("--selar"), "já existe")
                self.assertEqual((os.lstat(alvo).st_ino, os.lstat(alvo).st_mode), (antes.st_ino, antes.st_mode))
                self.assertFalse(self.ancora.exists() or self.novo.exists())
                alvo.rmdir() if nome == "pasta vazia" else alvo.unlink()
        self.assertEqual(list((self.fora / "alvo").iterdir()), [])
        self.promovida(self.selar("--selar"))

    def test_p2_7_ancora_existente_nao_e_trocada(self):
        self.ancoras.mkdir(parents=True)
        self.ancora.write_text("[]")
        self.recusada(self.selar("--selar"), "já existe")
        self.assertEqual(self.ancora.read_text(), "[]")
        self.assertFalse((self.deps / self.k).exists() or self.novo.exists())

    def test_segunda_espera_da_chave_recusa(self):
        outra = self.e.with_name(f"{self.k}-{'f' * 16}")
        shutil.copytree(self.e, outra, symlinks=True)
        self.assertEqual(MOD.manifesto(str(outra / "dm")), self.lista)
        r = self.selar("--selar")
        self.assertEqual((r.stdout.count("promovida "), r.stdout.count("recusada ")), (1, 1), r.stdout)
        self.assertEqual(self.esperas(), [])  # E1.3445: a repetida sai na mesma rodada
        self.assertEqual(json.loads(self.ancora.read_text()), self.lista)

    def morre(self, passo):
        """O filho morre (os._exit) logo depois do passo: 1, a âncora .novo; 2, o rename da espera; 3, o rename da âncora."""
        if passo == 1:
            codigo = "def g(n, *a):\n    gravar(n, *a)\n    if n.endswith('.novo'):\n        os._exit(9)\nm.gravar = g"
        else:
            codigo = (f"feitos = []\ndef r(*a, **k):\n    rename(*a, **k)\n    feitos.append(a)\n"
                      f"    if len(feitos) == {passo - 1}:\n        os._exit(9)\nos.rename = r")
        r = self.gancho(codigo)
        self.assertEqual(r.returncode, 9, r.stderr)

    def test_p2_8_morte_depois_da_ancora_nova(self):
        self.morre(1)
        self.assertEqual(json.loads(self.novo.read_text()), self.lista)
        self.assertTrue(self.e.is_dir())
        self.assertFalse(self.ancora.exists() or (self.deps / self.k).exists())
        self.novo.write_text("[]")  # nunca é reusado: a âncora vem da conferência desta rodada
        self.promovida(self.selar("--selar"))

    def test_p2_8_morte_depois_do_rename_da_espera(self):
        """O modelo sem âncora não é usado nem ancorado: a cópia seguinte deixa outra espera, e a rodada tira os dois e a promove."""
        self.morre(2)
        self.assertFalse(self.ancora.exists() or self.e.exists())
        (self.deps / self.k / "dm" / "propria").write_text("do agente\n")
        d, r = self.copia_nova()
        self.assertIn("falta o modelo ou a âncora", r.stderr)
        self.assertFalse((d / "dm" / ".forge-deps").exists())
        [self.e] = self.esperas()
        self.lista = json.loads((self.e / "manifesto.json").read_text())
        antes = self.fotografia()
        Selar.promove(self)
        self.assertEqual(self.fotografia(), antes)
        self.promovida(self.selar("--selar"))
        self.assertEqual((self.deps / self.k / "dm" / "propria").read_text(), "propria\n")

    def test_a3_2_sem_espera_nova_a_rodada_tira_os_dois_e_nada_vira_ancora(self):
        self.morre(2)
        r = self.selar("--selar")
        self.assertEqual((r.returncode, r.stdout), (0, ""), r.stderr)
        self.sem_modelo()

    def test_a3_2_modelo_pela_metade_que_e_link_ou_que_nao_sai(self):
        """O link sai só pelo nome; o modelo que não sai guarda a sobra, para a rodada seguinte tentar de novo."""
        alvo = self.fora / "alvo"
        alvo.mkdir()
        (alvo / "fica").write_text("fica")
        self.ancoras.mkdir(parents=True)
        self.novo.write_text("[]")
        (self.deps / self.k / "x").mkdir(parents=True)
        r = self.gancho("def cai(*a, **k):\n    raise OSError(errno.EIO, 'disco')\nm.shutil.rmtree = cai")
        self.recusada(r, "já existe")
        self.assertIn(f"sobra {self.novo.name}; não consegui apagar", r.stderr)
        self.assertTrue(self.novo.exists() and (self.deps / self.k / "x").is_dir())
        shutil.rmtree(self.deps / self.k)
        (self.deps / self.k).symlink_to(alvo)
        self.promovida(self.selar("--selar"))
        self.assertEqual((alvo / "fica").read_text(), "fica")

    def test_a3_1_a_sobra_da_ancora_nova_nao_trava_a_chave(self):
        """Truncada, íntegra, link e pasta: o --seco diz que promoveria e não a tira; a mesma rodada a tira e promove. Só o nome exato."""
        self.ancoras.mkdir(parents=True)
        (self.fora / "alvo").write_text("fica")
        perto = [self.ancoras / n for n in (f"{self.k}.manifesto.novo.x", f"{'A' * 64}.manifesto.novo", f"{self.k}\n.manifesto.novo")]
        for p in perto:
            p.write_text("fica")
        copia = self.fora / "guardada"
        shutil.copytree(self.e, copia, symlinks=True)
        for nome, cria in (("truncada", lambda: self.novo.write_text("[[")), ("íntegra", lambda: self.novo.write_text(json.dumps(self.lista))),
                           ("link", lambda: self.novo.symlink_to(self.fora / "alvo")), ("pasta", self.novo.mkdir)):
            with self.subTest(nome):
                cria()
                Selar.promove(self)
                self.assertTrue(os.path.lexists(self.novo))
                self.promovida(self.selar("--selar"))
                self.ancora.unlink()
                shutil.rmtree(self.deps / self.k)
                shutil.copytree(copia, self.e, symlinks=True)
        self.assertEqual({p.read_text() for p in (*perto, self.fora / "alvo")}, {"fica"})

    def test_a3_1_a_ancora_que_nao_cabe_no_disco_nao_deixa_sobra(self):
        self.recusada(self.gancho("import resource\nresource.setrlimit(resource.RLIMIT_FSIZE, (16, 16))"), "File too large")
        self.sem_modelo()
        self.promovida(self.selar("--selar"))

    def test_a3_7_duas_copias_ao_mesmo_tempo_dao_um_modelo(self):
        shutil.rmtree(self.e)
        filhos = [subprocess.Popen([sys.executable, "-I", str(self.bin), "clone", str(self.wt / f"j{i}"), "--branch", "melhoria/i", "--origem",
                                    str(self.origem), "--instalar"], cwd=self.origem, env=self.env, stdout=subprocess.PIPE,
                                   stderr=subprocess.STDOUT, text=True) for i in range(2)]
        saidas = [(f.communicate()[0], f.returncode) for f in filhos]
        self.assertEqual([rc for _, rc in saidas], [0, 0], saidas)
        self.assertIn(len(self.esperas()), (1, 2), saidas)
        r = self.selar("--selar")
        self.assertEqual(r.stdout.count("promovida "), 1, r.stdout)
        self.assertEqual(self.esperas(), [])

    def test_a3_4_deps_com_gitignore_que_nao_serve_recusa(self):
        """O .gitignore de `deps` que é link ou outro texto: sai 1 nos dois modos, sem promover nem mudar o que havia."""
        self.deps.mkdir()
        arq, alvo = self.deps / ".gitignore", self.fora / "alvo"
        alvo.write_text("*\n")
        for cria in (lambda: arq.symlink_to(alvo), lambda: arq.write_text("nada\n")):
            cria()
            antes = arq.read_text()
            self.preve("não sai do git", rc=1)
            self.assertEqual((arq.read_text(), alvo.read_text()), (antes, "*\n"))
            arq.unlink()
        self.promovida(self.selar("--selar"))
        self.assertEqual(arq.read_text(), "*\n")

    def test_p2_8_morte_depois_do_rename_da_ancora(self):
        self.morre(3)
        self.assertEqual(json.loads(self.ancora.read_text()), self.lista)
        d, r = self.copia_nova()
        self.assertEqual((d / "dm" / ".forge-deps").read_text(), self.k, r.stderr)

    def test_p2_9_outra_montagem_recusa_sem_copiar(self):
        """O rename com EXDEV recusa: nada é copiado, e a âncora .novo desta rodada não fica (a próxima promove)."""
        self.recusada(self.gancho("def r(*a, **k):\n    raise OSError(errno.EXDEV, 'outra montagem')\nos.rename = r"), "outra montagem")
        self.assertFalse(self.ancora.exists() or self.novo.exists() or (self.deps / self.k).exists())
        self.promovida(self.selar("--selar"))

    def test_trava_ocupada_recusa_sem_mudar_nada(self):
        estado = self.ancoras.parent.parent
        estado.mkdir(parents=True)
        with open(estado / "limpeza.trava", "w") as t:
            fcntl.flock(t, fcntl.LOCK_EX | fcntl.LOCK_NB)
            r = self.selar("--selar")
            self.assertEqual((r.returncode, r.stdout), (2, ""), r.stderr)
            self.assertIn("em curso", r.stderr)
            self.assertFalse(self.deps.exists() or self.ancoras.parent.exists())
            self.ancoras.mkdir(parents=True)
            self.novo.write_text("[]")  # A3.1: sem a trava, a .novo pode ser da outra rodada, viva
            self.assertEqual(self.selar("--selar").returncode, 2)
            self.assertTrue(self.novo.exists())
            Selar.promove(self)  # o --seco não escreve e não pede a trava
        self.promovida(self.selar("--selar"))

    def test_duas_execucoes_ao_mesmo_tempo_promovem_uma_vez(self):
        cmd = [sys.executable, "-I", str(self.bin), "deps", "--selar"]
        filhos = [subprocess.Popen(cmd, cwd=self.origem, env=self.env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for _ in range(2)]
        saidas = [(*f.communicate(), f.returncode) for f in filhos]
        self.assertEqual(sum(s[0].count("promovida ") for s in saidas), 1, saidas)
        self.assertTrue(all(s[2] in (0, 2) and "Traceback" not in s[1] for s in saidas), saidas)
        self.assertEqual(json.loads(self.ancora.read_text()), self.lista)

    def test_destino_que_e_link_nao_e_seguido(self):
        """`deps`, `<estado>/deps` ou a pasta das âncoras da casa como link: sai 1 sem escrever do outro lado; o .novo como link não é seguido."""
        alvo = self.fora / "alvo"
        alvo.mkdir()
        for link in (self.deps, self.ancoras.parent, self.ancoras):
            with self.subTest(link=link.name, pai=link.parent.name):
                link.parent.mkdir(parents=True, exist_ok=True)
                if link.is_dir():
                    link.rmdir()
                link.symlink_to(alvo)
                r = self.selar("--selar")
                self.assertEqual(r.returncode, 1, r.stderr)
                self.assertNotIn("promovida", r.stdout)
                self.assertNotIn("Traceback", r.stderr)
                self.assertTrue(self.e.is_dir())
                link.unlink()
        self.ancoras.mkdir(exist_ok=True)
        self.novo.symlink_to(alvo / "x")
        self.promovida(self.selar("--selar"))
        self.assertEqual(list(alvo.iterdir()), [])

    def test_marca_de_uso_antiga_e_renovada(self):
        """A .uso que sobrou de um modelo apagado não envelhece o modelo novo (o P4 lê o mtime dela)."""
        self.ancoras.mkdir(parents=True)
        uso = self.ancoras / f"{self.k}.uso"
        uso.write_text("")
        os.utime(uso, (1, 1))
        self.promovida(self.selar("--selar"))
        self.assertGreater(uso.stat().st_mtime, 1)


    def preve(self, motivo, rc=0):
        """O --seco recusa sem escrever nada, e a execução diz a mesma coisa (só muda o tempo do verbo)."""
        antes = self.fotografia()
        seco = self.selar()
        self.assertEqual(self.fotografia(), antes)
        self.assertEqual(seco.returncode, rc, seco.stderr)
        self.assertRegex(seco.stdout, r"\Arecusaria [^\n]*\n\Z")
        self.assertIn(motivo, seco.stdout)
        self.assertNotIn("Traceback", seco.stderr)
        real = self.selar("--selar")
        self.assertEqual((real.returncode, real.stdout), (rc, seco.stdout.replace("recusaria", "recusada", 1)), real.stderr)
        self.assertTrue(self.e.is_dir())
        self.assertFalse((self.ancoras / f"{self.k}.uso").exists())  # recusada não marca uso

    def test_seco_preve_o_que_ja_existe(self):
        """O modelo ou a âncora da chave, de qualquer tipo: a prévia recusa com o motivo da execução."""
        self.deps.mkdir()
        self.ancoras.mkdir(parents=True)
        (self.fora / "alvo").mkdir()
        for alvo, motivo in ((self.deps / self.k, "já existe"), (self.ancora, "já existe")):
            for tipo, cria in (("pasta vazia", alvo.mkdir), ("link", lambda a=alvo: a.symlink_to(self.fora / "alvo")),
                               ("link quebrado", lambda a=alvo: a.symlink_to(self.fora / "nada")), ("arquivo", lambda a=alvo: a.write_text("x"))):
                with self.subTest(alvo=alvo.name, tipo=tipo):
                    cria()
                    self.preve(motivo)
                    alvo.rmdir() if tipo == "pasta vazia" else alvo.unlink()
        Selar.promove(self)
        self.promovida(self.selar("--selar"))

    def test_seco_que_promoveria_nao_escreve_nem_le_a_pasta_corrente(self):
        """Sem `deps` nem as âncoras, o nome da chave na pasta corrente não conta; com as duas vazias, nada é escrito nelas."""
        for n in (self.k, self.ancora.name, self.novo.name):
            (self.origem / n).write_text("x")
        for existem in (False, True):
            with self.subTest(existem=existem):
                if existem:
                    self.deps.mkdir()
                    self.ancoras.mkdir(parents=True)
                antes, corrente = self.fotografia(), sorted(os.listdir(self.origem))
                Selar.promove(self)
                self.assertEqual((self.fotografia(), sorted(os.listdir(self.origem))), (antes, corrente))

    def test_seco_preve_a_pasta_que_e_link(self):
        """`deps`, `<estado>/deps` ou a pasta das âncoras da casa como link: a prévia sai 1 com o motivo da execução, sem ler do outro lado."""
        for link in (self.deps, self.ancoras.parent, self.ancoras):
            with self.subTest(link=link.name, pai=link.parent.name):
                link.parent.mkdir(parents=True, exist_ok=True)
                if link.is_dir():
                    link.rmdir()
                link.symlink_to(self.fora)
                self.preve("não abre sem seguir link", rc=1)
                link.unlink()

    def sem_a_marca(self, r, erro):
        """A promoção valeu: diz `promovida`, com o aviso da marca, e a cópia nova usa o modelo."""
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(r.stdout.startswith(f"promovida {self.k} (espera {self.e.name}); aviso: sem a marca {self.k}.uso nova ("), r.stdout)
        self.assertIn(erro, r.stdout)
        self.assertEqual(r.stdout.count("\n"), 1)
        self.assertNotIn("recusada", r.stdout)
        self.assertNotIn("Traceback", r.stderr)
        self.assertFalse(self.e.exists() or self.novo.exists())
        self.assertEqual(json.loads(self.ancora.read_text()), self.lista)
        d, r = self.copia_nova()
        self.assertEqual((d / "dm" / ".forge-deps").read_text(), self.k, r.stderr)

    def test_marca_de_uso_que_nao_grava_nao_diz_recusada(self):
        self.sem_a_marca(self.gancho(
            "def g(n, *a):\n    if n.endswith('.uso'):\n        raise OSError(errno.ENOSPC, 'disco cheio')\n    gravar(n, *a)\n"
            "m.gravar = g"), "disco cheio")

    def test_marca_de_uso_antiga_que_nao_sai_nao_diz_recusada(self):
        (self.ancoras / f"{self.k}.uso").mkdir(parents=True)
        self.sem_a_marca(self.selar("--selar"), f"{self.k}.uso")

    def test_ancora_que_nao_grava_segue_recusada(self):
        """Antes da âncora nada muda: sem espaço para a .novo, recusa, e a espera fica."""
        self.recusada(self.gancho("def g(n, *a):\n    if n.endswith('.novo'):\n        raise OSError(errno.ENOSPC, 'disco cheio')\n    gravar(n, *a)\n"
                                  "m.gravar = g"), "disco cheio")
        self.sem_modelo()


class LimpaEspera(tfc.Base):
    """E1.3445 (P4.1, primeira fatia; docs/kanban/desenho-copia-estado-por-projeto-2212.md, §5): a espera recusada pelo conteúdo ou
    repetida sai na rodada; o resto fica como estava."""
    pacote, roda, arquivos = tfc.Instalar.pacote, rapido.roda, tfc.Subpasta.arquivos
    escreve, chave, esperas, preparar, direto = Modelo.escreve, Modelo.chave, Modelo.esperas, Modelo.preparar, Modelo.direto
    selar, preparar_espera, fotografia = Selar.selar, Selar.preparar_espera, Selar.fotografia
    na_casa, gancho = Promover.na_casa, Promover.gancho

    def setUp(self):
        super().setUp()
        self.preparar_espera()
        self.deps = self.pasta / "deps"
        self.na_casa(self.pasta)
        self.lista = json.loads((self.e / "manifesto.json").read_text())

    def outra(self, fim, **registro):
        """Mais uma espera da chave, com o nome terminado em 16 vezes `fim`; com `registro`, fora do esquema."""
        e = self.e.with_name(f"{self.k}-{fim * 16}")
        shutil.copytree(self.e, e, symlinks=True)
        if registro:
            (e / "registro.json").write_text(json.dumps({**self.registro, **registro}))
        return e

    def marcador(self):
        alvo = self.fora / "marcador"
        alvo.mkdir()
        (alvo / "fica").write_text("fica\n")
        return alvo

    def linha(self, r, e):
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("Traceback", r.stderr)
        [linha] = [n for n in r.stdout.splitlines() if e.name in n]
        return linha

    def test_recusada_pelo_conteudo_sai(self):
        """O motivo da conferência, o ValueError (JSON quebrado), o JSON fundo demais e o RecursionError: cada um sai, e a boa promove.
        O RecursionError é injetado na leitura de um manifesto marcado: o JSON fundo só o levanta conforme a pilha da máquina.
        A boa é a última da ordem: antes dela não há modelo nem âncora, e nenhuma sai por ser repetida."""
        self.e = self.e.rename(self.e.with_name(f"{self.k}-{'f' * 16}"))
        fundo = "[" * 200000 + "]" * 200000
        casos = [(self.outra("a"), "registro.json", "{}", "o registro sai do esquema"),
                 (self.outra("b"), "registro.json", "{", "JSONDecodeError"),
                 (self.outra("c"), "manifesto.json", fundo, "(RecursionError|o manifesto.json não bate com a pasta da espera)"),
                 (self.outra("d"), "manifesto.json", '"injetada"', "RecursionError.*funda")]
        for e, nome, texto, _ in casos:
            (e / nome).write_text(texto)
        r = self.gancho("ler = m.json.loads\ndef cai(dados, *a, **k):\n    if dados == b'\"injetada\"':\n"
                        "        raise RecursionError('funda')\n    return ler(dados, *a, **k)\nm.json.loads = cai")
        for e, _, _, motivo in casos:
            with self.subTest(motivo=motivo):
                self.assertRegex(self.linha(r, e), rf"\Arecusada {self.k}: .*{motivo}.*; apagada\Z")
                self.assertFalse(e.exists())
        self.assertIn("promovida ", self.linha(r, self.e))
        self.assertEqual(MOD.manifesto(str(self.deps / self.k / "dm")), self.lista)

    def test_repetida_sai_e_o_modelo_e_a_ancora_ficam(self):
        e = self.outra("f")
        self.assertIn("promovida ", self.linha(self.gancho("listar = os.listdir\nos.listdir = lambda p='.': "
                                                           "[n for n in listar(p) if not n.endswith('f' * 16)]"), self.e))
        self.assertTrue(e.is_dir())
        r = self.selar("--selar")
        self.assertRegex(self.linha(r, e), r"\Arecusada .*já existe.*; apagada\Z")
        self.assertFalse(e.exists())
        self.assertEqual(json.loads(self.ancora.read_text()), self.lista)
        self.assertEqual(MOD.manifesto(str(self.deps / self.k / "dm")), self.lista)

    def test_fica_o_que_ainda_nao_se_decide(self):
        """Nome fora do padrão, em escrita, erro de sistema (o arquivo que falta e a FIFO): ficam, sem dizer que saem."""
        sem_lock, fifo, escrita = self.outra("a"), self.outra("b"), self.outra("c")
        (sem_lock / "marca.lock").unlink()
        (fifo / "manifesto.json").unlink()
        os.mkfifo(fifo / "manifesto.json")
        (escrita / "registro.json").unlink()
        fora = [self.e.with_name(n) for n in ("lixo", f"{self.k}-{'A' * 16}", f"{self.k}-{'0' * 15}", self.k)]
        for e in fora:
            shutil.copytree(self.outra("d", x=1), e, symlinks=True)
            shutil.rmtree(self.e.with_name(f"{self.k}-{'d' * 16}"))
        r = self.selar("--selar")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual((r.stdout.count("recusada "), r.stdout.count("apaga")), (6, 0), r.stdout)
        self.assertTrue(all(e.is_dir() for e in (sem_lock, fifo, escrita, *fora)))

    def test_so_com_o_modelo_ou_so_com_a_ancora_fica(self):
        """As duas esperas da chave ficam: a recusa da primeira não faz da segunda uma repetida."""
        esperas = [self.e, self.outra("f")]
        self.ancoras.mkdir(parents=True)
        self.deps.mkdir()
        for sobra in (self.deps / self.k, self.ancora):
            with self.subTest(sobra=sobra.name):
                sobra.mkdir()
                for modo in ("--selar",), ("--selar", "--seco"):
                    r = self.selar(*modo)
                    for e in esperas:
                        self.assertRegex(self.linha(r, e), rf"já existe \(espera {e.name}\)\Z")
                        self.assertTrue(e.is_dir())
                sobra.rmdir()

    def test_link_nao_e_seguido(self):
        """O link dentro da espera recusada sai sem tocar a pasta do outro lado; a espera que é link fica, e o outro lado também."""
        alvo, e = self.marcador(), self.outra("a", x=1)
        (e / "para-fora").symlink_to(alvo)
        (e / "dm" / "para-fora").symlink_to(alvo)
        (alvo / "registro.json").write_text("{}")
        ligada = self.e.with_name(f"{self.k}-{'b' * 16}")
        ligada.symlink_to(alvo)
        r = self.selar("--selar")
        self.assertTrue(self.linha(r, e).endswith("; apagada"))
        self.assertNotIn("apaga", self.linha(r, ligada))
        self.assertEqual((e.exists(), ligada.is_symlink()), (False, True))
        self.assertEqual(sorted(os.listdir(alvo)), ["fica", "registro.json"])

    def test_pasta_das_esperas_trocada_por_link_no_meio(self):
        """Depois da conferência, `deps-espera` vira link para uma pasta com o mesmo nome dentro: o apagar vai pelo fd, não por ela."""
        alvo, e = self.marcador(), self.outra("a", x=1)
        (alvo / e.name).mkdir()
        (alvo / e.name / "fica").write_text("fica\n")
        r = self.gancho("def troca(fd, nome, *a):\n    d = os.path.dirname(sys.argv[2])\n    try:\n        return conferir(fd, nome, *a)\n"
                        f"    finally:\n        if nome.endswith('a' * 16):\n            rename(d, d + '-x')\n            os.symlink({str(alvo)!r}, d)\n"
                        "m.conferir_espera = troca")
        self.assertTrue(self.linha(r, e).endswith("; apagada"), r.stdout)
        self.assertEqual((alvo / e.name / "fica").read_text(), "fica\n")
        self.assertFalse((self.pasta / "deps-espera-x" / e.name).exists())

    def test_falha_ao_apagar_uma_nao_para_as_outras(self):
        funda, sem_fd, livre = (self.outra(fim, x=1) for fim in "abc")
        r = self.gancho("apagar = m.shutil.rmtree\ndef cai(nome, dir_fd):\n    espera = os.readlink(f'/proc/self/fd/{dir_fd}')\n"
                        "    if espera.endswith('a' * 16):\n        raise RecursionError('funda')\n"
                        "    if espera.endswith('b' * 16):\n        raise OSError(errno.EMFILE, 'sem fd')\n"
                        "    apagar(nome, dir_fd=dir_fd)\nm.shutil.rmtree = cai")
        for e, erro in ((funda, "RecursionError.*funda"), (sem_fd, "OSError.*sem fd")):
            self.assertRegex(self.linha(r, e), rf"; não consegui apagar \({erro}.*\)\Z")
            self.assertTrue(apagando(e).is_dir())
            self.assertFalse(e.exists())
        self.assertTrue(self.linha(r, livre).endswith("; apagada"))
        self.assertFalse(livre.exists())

    def test_arvore_funda_de_verdade_nao_para_as_outras(self):
        """4000 níveis com o teto de 256 descritores: apagada ou não, a rodada segue, sai 0 e sem traceback."""
        funda, livre = self.outra("a", x=1), self.outra("b", x=1)
        self.addCleanup(subprocess.run, ["rm", "-rf", str(funda), str(apagando(funda))], check=True)
        fd = os.open(funda, os.O_RDONLY)
        for _ in range(4000):
            os.mkdir("n", dir_fd=fd)
            fd, acima = os.open("n", os.O_RDONLY, dir_fd=fd), fd
            os.close(acima)
        os.close(fd)
        r = self.gancho("import resource\nresource.setrlimit(resource.RLIMIT_NOFILE, (256, 256))")
        self.assertRegex(self.linha(r, funda), r"; (apagada|não consegui apagar \(.*\))\Z")
        self.assertTrue(self.linha(r, livre).endswith("; apagada"))
        self.assertFalse(livre.exists())

    def com_pasta(self, *partes):
        """A espera ganha a subpasta `dm/<partes>`, com um arquivo, e a lista dela: continua íntegra."""
        pasta = self.e.joinpath("dm", *partes)
        pasta.mkdir(parents=True)
        (pasta / "f").write_text("f\n")
        self.lista = MOD.manifesto(str(self.e / "dm"))
        (self.e / "manifesto.json").write_text(json.dumps(self.lista))

    def fica_e_depois_promove(self, r):
        """Com o erro de sistema, a espera íntegra fica, sem dizer que sai; a rodada seguinte, sem o erro, a promove."""
        self.assertRegex(self.linha(r, self.e), rf"\Arecusada {self.k}: ilegível \(OSError: .*\) \(espera {self.e.name}\)\Z")
        self.assertEqual(MOD.manifesto(str(self.e / "dm")), self.lista)
        self.assertIn("promovida ", self.linha(self.selar("--selar"), self.e))

    def test_erro_de_sistema_na_subpasta_fica(self):
        """S1 do review: espera íntegra com `dm/n/f`; `os.open` de `n` sobe EIO uma vez; `deps --selar`"""
        self.com_pasta("n")
        self.fica_e_depois_promove(self.gancho(
            "abrir, falta = os.open, ['n']\ndef cai(nome, *a, **k):\n    if nome in falta:\n        falta.remove(nome)\n"
            "        raise OSError(errno.EIO, 'disco')\n    return abrir(nome, *a, **k)\nos.open = cai"))

    def test_sem_descritor_para_a_subpasta_fica(self):
        """S2 do review: espera íntegra de 40 níveis (sem limite, promove); `RLIMIT_NOFILE` 30; `deps --selar`"""
        self.com_pasta(*["n"] * 40)
        self.fica_e_depois_promove(self.gancho("import resource\nresource.setrlimit(resource.RLIMIT_NOFILE, (30, 30))"))

    def test_manifesto_sem_sobe_omite_a_subpasta(self):
        """Só a conferência da espera pede o erro da subpasta; nos outros usos, ela segue de fora da lista."""
        abrir, dm = os.open, str(self.e / "dm")

        def cai(nome, *a, **k):
            if nome == "@x":
                raise OSError("disco")
            return abrir(nome, *a, **k)

        with mock.patch.object(MOD.os, "open", cai):
            self.assertEqual(MOD.manifesto(dm), [i for i in self.lista if not i[0].startswith("@x/")])
            with self.assertRaisesRegex(OSError, "disco"):
                MOD.manifesto(dm, sobe=True)

    def test_sobra_do_apagar_que_caiu_no_meio_e_dita(self):
        """S3 do review: espera recusada pelo registro; `rmtree` tira o `registro.json` e sobe EIO; duas rodadas"""
        e = self.outra("a", x=1)
        r = self.gancho("def cai(nome, dir_fd):\n    if nome.endswith('a' * 16):\n        os.unlink(nome + '/registro.json', dir_fd=dir_fd)\n"
                        "    raise OSError(errno.EIO, 'disco')\nm.shutil.rmtree = cai")
        self.assertRegex(self.linha(r, e), r"; não consegui apagar \(OSError: .*disco.*\)\Z")
        self.assertTrue((apagando(e) / "registro.json").is_file())
        self.assertTrue(self.linha(self.selar("--selar"), e).endswith("; apagada"))
        self.assertFalse(e.exists() or apagando(e).exists())

    def test_vigente_sem_declaracao_nao_apaga(self):
        """O instalar.json sem `conferencia` ou sem `ausentes` do lockfile: o defeito é da vigente; com a declaração, a espera promove."""
        for campo in ("conferencia", "ausentes"):
            shutil.rmtree(self.fora / "raiz")
            self.pacote({**SPEC_SELAR, "modelo": {**SPEC_SELAR["modelo"], campo: {"outra.lock": SPEC_SELAR["modelo"][campo]["marca.lock"]}}})
            for modo in ("--selar", "--seco"), ("--selar",):
                with self.subTest(campo=campo, modo=modo):
                    self.assertRegex(self.linha(self.selar(*modo), self.e), rf"não declara .*\(modelo\.{campo}\) \(espera {self.e.name}\)\Z")
                    self.assertEqual(MOD.manifesto(str(self.e / "dm")), self.lista)
        shutil.rmtree(self.fora / "raiz")
        self.pacote(SPEC_SELAR)
        self.assertIn("promovida ", self.linha(self.selar("--selar"), self.e))

    def test_seco_diz_o_que_apagaria_e_nao_escreve(self):
        """O conteúdo recusado, a repetida do disco e a segunda espera da chave que a própria rodada promoveria."""
        ruim, segunda = self.outra("a", x=1), self.outra("f")
        self.e = self.e.rename(self.e.with_name(f"{self.k}-{'0' * 16}"))
        for preparado in (False, True):
            with self.subTest(preparado=preparado):
                if preparado:
                    self.deps.mkdir()
                    (self.deps / self.k).mkdir()
                    self.ancoras.mkdir(parents=True)
                    self.ancora.write_text("[]")
                antes = self.fotografia()
                r = self.selar()
                self.assertEqual(self.fotografia(), antes)
                for e, motivo in ((ruim, "o registro sai do esquema"), (segunda, "já existe"), *([(self.e, "já existe")] if preparado else [])):
                    self.assertRegex(self.linha(r, e), rf"\Arecusaria .*{motivo}.*; apagaria\Z")
                if not preparado:
                    self.assertEqual(self.linha(r, self.e), f"promoveria {self.k} (espera {self.e.name})")


HORA, DIA = 3600, 86400


class EsperaVencida(tfc.Base):
    """E1.3494 (P4.1, segunda fatia; docs/kanban/desenho-copia-estado-por-projeto-2212.md, §5): a espera que fica sai pela idade da
    `<espera>.vista`, na pasta das âncoras da casa: 1 h sem registro.json, 7 dias nos outros casos."""
    pacote, roda, arquivos = tfc.Instalar.pacote, rapido.roda, tfc.Subpasta.arquivos
    escreve, chave, esperas, preparar, direto = Modelo.escreve, Modelo.chave, Modelo.esperas, Modelo.preparar, Modelo.direto
    selar, preparar_espera, fotografia = Selar.selar, Selar.preparar_espera, Selar.fotografia
    na_casa, gancho = Promover.na_casa, Promover.gancho
    outra, marcador, linha = LimpaEspera.outra, LimpaEspera.marcador, LimpaEspera.linha

    def setUp(self):
        super().setUp()
        self.preparar_espera()
        self.deps = self.pasta / "deps"
        self.na_casa(self.pasta)

    def vista(self, e):
        return self.ancoras / f"{e.name}.vista"

    def vista_ha(self, e, segundos):
        """A espera foi vista pela primeira vez há `segundos`."""
        self.ancoras.mkdir(parents=True, exist_ok=True)
        self.vista(e).touch()
        os.utime(self.vista(e), (time.time() - segundos,) * 2)

    def sem(self, e, arquivo):
        (e / arquivo).unlink()
        return e

    def fica(self, e, r=None):
        r = r or self.selar("--selar")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("apaga", r.stdout)
        self.assertTrue(os.path.lexists(e))

    def sai(self, e, motivo):
        self.assertRegex(self.linha(self.selar("--selar"), e), rf"\Arecusada {self.k}: .*{motivo}.* \(espera {e.name}\); apagada\Z")
        self.assertFalse(os.path.lexists(e) or os.path.lexists(self.vista(e)))

    def test_sem_registro_sai_com_mais_de_1_h_de_vista(self):
        self.sem(self.e, "registro.json")
        self.fica(self.e)
        self.assertLess(abs(time.time() - self.vista(self.e).stat().st_mtime), 600)
        self.vista_ha(self.e, HORA - 300)
        antes = self.vista(self.e).stat().st_mtime_ns
        self.fica(self.e)
        self.assertEqual(self.vista(self.e).stat().st_mtime_ns, antes)  # a rodada seguinte não renova a vista
        self.vista_ha(self.e, HORA + 60)
        self.sai(self.e, "sem registro.json")

    def test_so_modelo_so_ancora_e_erro_de_sistema_saem_com_mais_de_7_dias(self):
        sem_lock = self.sem(self.outra("a"), "marca.lock")
        self.ancoras.mkdir(parents=True)
        self.deps.mkdir()
        for nome, sobra in (("so-modelo", self.deps / self.k), ("so-ancora", self.ancora)):
            e = self.outra("b" if nome == "so-modelo" else "c")
            sobra.mkdir()
            for caso, motivo in ((e, "já existe"), *([(sem_lock, "FileNotFoundError")] if nome == "so-ancora" else [])):
                with self.subTest(nome=nome, motivo=motivo):
                    self.vista(caso).unlink(missing_ok=True)
                    self.fica(caso)
                    self.assertTrue(self.vista(caso).is_file())
                    for idade in (HORA + 60, 7 * DIA - 300):
                        self.vista_ha(caso, idade)
                        self.fica(caso)
                    self.vista_ha(caso, 7 * DIA + 60)
                    self.sai(caso, motivo)
                    self.assertTrue(sobra.is_dir() and self.e.is_dir())
            sobra.rmdir()

    def test_vigente_sem_declaracao_sai_com_mais_de_7_dias(self):
        shutil.rmtree(self.fora / "raiz")
        self.pacote({**SPEC_SELAR, "modelo": {**SPEC_SELAR["modelo"], "conferencia": {}}})
        self.vista_ha(self.e, 7 * DIA - 300)
        self.fica(self.e)
        self.vista_ha(self.e, 7 * DIA + 60)
        self.sai(self.e, "não declara")

    def test_touch_na_espera_nao_muda_a_idade(self):
        """O mtime da espera é do agente: o antigo não adianta a saída, e o novo não a atrasa."""
        self.sem(self.e, "registro.json")
        os.utime(self.e, (1, 1))
        self.fica(self.e)
        self.vista_ha(self.e, HORA + 60)
        for c in (self.e, *self.e.iterdir()):
            os.utime(c)
        self.sai(self.e, "sem registro.json")

    def test_a_vista_sai_com_a_promovida_a_recusada_e_a_repetida(self):
        self.e = self.e.rename(self.e.with_name(f"{self.k}-{'0' * 16}"))
        esperas = [self.e, self.outra("a", x=1), self.outra("f")]
        for e in esperas:
            self.vista_ha(e, 60)
        r = self.selar("--selar")
        self.assertIn("promovida ", self.linha(r, self.e))
        for e in esperas:
            with self.subTest(e=e.name[-1]):
                self.assertFalse(e.exists() or self.vista(e).exists(), r.stdout)

    def test_espera_que_e_link_arquivo_ou_fifo_sai_por_unlink(self):
        alvo = self.marcador()
        (alvo / "registro.json").write_text("{}")
        link, arquivo, fifo = (self.e.with_name(f"{self.k}-{f * 16}") for f in "abc")
        link.symlink_to(alvo)
        arquivo.write_text("x")
        os.mkfifo(fifo)
        for e in (link, arquivo, fifo):
            with self.subTest(e=e.name[-1]):
                self.vista_ha(e, 7 * DIA - 300)
                self.fica(e, self.selar("--selar"))
                self.vista_ha(e, 7 * DIA + 60)
                self.sai(e, "ilegível")
        self.assertEqual(sorted(os.listdir(alvo)), ["fica", "registro.json"])

    def test_seco_nao_cria_vista_nem_apaga(self):
        """Sem a pasta das âncoras, com ela e com a vista vencida; a vista de mesmo nome na pasta corrente não conta."""
        self.sem(self.e, "registro.json")
        corrente = self.origem / self.vista(self.e).name
        corrente.write_text("")
        os.utime(corrente, (1, 1))
        for preparo in ("sem pasta", "sem vista", "vencida"):
            with self.subTest(preparo):
                if preparo == "sem vista":
                    self.ancoras.mkdir(parents=True)
                elif preparo == "vencida":
                    self.vista_ha(self.e, HORA + 60)
                antes = self.fotografia()
                r = self.selar()
                self.assertEqual(self.fotografia(), antes)
                if preparo == "vencida":
                    self.assertTrue(self.linha(r, self.e).endswith("; apagaria"))
                else:
                    self.assertEqual((r.returncode, r.stdout), (0, ""), r.stderr)

    def test_seco_que_promoveria_nao_tira_a_vista(self):
        self.vista_ha(self.e, 60)
        antes = self.fotografia()
        Selar.promove(self)
        self.assertEqual(self.fotografia(), antes)

    def test_vista_que_nao_e_arquivo_comum_nao_e_seguida_nem_pendura(self):
        self.sem(self.e, "registro.json")
        velho = self.marcador() / "fica"
        os.utime(velho, (1, 1))
        self.ancoras.mkdir(parents=True)
        v = self.vista(self.e)
        for tipo, cria in (("link", lambda: v.symlink_to(velho)), ("link quebrado", lambda: v.symlink_to(self.fora / "nada")),
                           ("fifo", lambda: os.mkfifo(v)), ("pasta", v.mkdir)):
            with self.subTest(tipo):
                cria()
                os.utime(v, (1, 1), follow_symlinks=False)
                r = subprocess.run([sys.executable, "-I", str(self.bin), "deps", "--selar"], cwd=self.origem, env=self.env,
                                   capture_output=True, text=True, timeout=60)
                self.fica(self.e, r)
                self.assertRegex(self.linha(r, self.e), r"; aviso: não li nem criei a \.vista \(OSError: .*\)\Z")
                self.assertTrue(os.path.lexists(v))
                v.rmdir() if tipo == "pasta" else v.unlink()
        self.assertEqual((velho.read_text(), (self.fora / "nada").exists()), ("fica\n", False))

    def test_vista_que_nao_grava_ou_nao_sai_nao_para_a_rodada(self):
        presa = self.sem(self.outra("0"), "registro.json")
        self.e = self.e.rename(self.e.with_name(f"{self.k}-{'f' * 16}"))
        self.vista(self.e).mkdir(parents=True)
        r = self.gancho("def g(n, *a):\n    if n.endswith('.vista'):\n        raise OSError(errno.ENOSPC, 'disco cheio')\n    gravar(n, *a)\n"
                        "m.gravar = g")
        self.assertRegex(self.linha(r, presa), r"; aviso: .*disco cheio.*\Z")
        self.assertTrue(presa.is_dir())
        self.assertEqual(self.linha(r, self.e), f"promovida {self.k} (espera {self.e.name})")

    def test_vencida_que_nao_sai_guarda_a_vista(self):
        self.sem(self.e, "registro.json")
        self.vista_ha(self.e, HORA + 60)
        r = self.gancho("def cai(*a, **k):\n    raise OSError(errno.EIO, 'disco')\nm.shutil.rmtree = cai")
        self.assertRegex(self.linha(r, self.e), r"; não consegui apagar \(OSError: .*disco.*\)\Z")
        self.assertTrue(apagando(self.e).is_dir() and self.vista(self.e).is_file())
        self.assertRegex(self.linha(self.selar("--selar"), self.e), rf"\Asobra apagando-{self.e.name}: .*; apagada\Z")
        self.assertFalse(self.e.exists() or apagando(self.e).exists() or self.vista(self.e).exists())

    def test_nome_fora_do_padrao_fica_sempre_e_sem_vista(self):
        fora = self.e.rename(self.e.with_name(f"{self.k}-{'0' * 15}"))
        self.fica(fora)
        self.assertFalse(self.vista(fora).exists())
        self.vista_ha(fora, 30 * DIA)
        self.fica(fora)
        self.assertTrue(self.vista(fora).is_file())


class CloneEmCurso(tfc.Base):
    """COPIA-ESPERA-APAGA (v052 E900.645): a rodada que apaga a espera vencida com o clone ainda a preenchê-la nunca deixa modelo
    incompleto. A corrida vai por barreira: o `cp` copia só `propria` e para; o `rmdir` da pasta já esvaziada o solta e o espera acabar."""
    pacote, roda, arquivos = tfc.Instalar.pacote, rapido.roda, tfc.Subpasta.arquivos
    escreve, chave, esperas, preparar, direto = Modelo.escreve, Modelo.chave, Modelo.esperas, Modelo.preparar, Modelo.direto
    selar, preparar_espera, fotografia = Selar.selar, Selar.preparar_espera, Selar.fotografia
    na_casa, gancho = Promover.na_casa, Promover.gancho
    vista, vista_ha, linha = EsperaVencida.vista, EsperaVencida.vista_ha, LimpaEspera.linha
    NO_MEIO = "def cai(*a, **k):\n    {}\nm.shutil.rmtree = cai"

    def setUp(self):
        super().setUp()
        self.preparar_espera()
        self.deps = self.pasta / "deps"
        self.na_casa(self.pasta)
        self.lista = json.loads((self.e / "manifesto.json").read_text())

    def ate(self, caminho):
        fim = time.monotonic() + 60
        while not caminho.exists():
            self.assertLess(time.monotonic(), fim, f"a barreira {caminho.name} não chegou")
            time.sleep(0.02)

    def vencida(self):
        (self.e / "registro.json").unlink()
        self.vista_ha(self.e, HORA + 60)

    def test_apagar_com_o_clone_em_curso_nunca_promove_modelo_incompleto(self):
        shutil.rmtree(self.e)
        barreira = self.fora / "barreira"
        barreira.mkdir()
        self.env.update(CP_MODO="barreira", CP_FORA=str(barreira))
        dito = []
        clone = threading.Thread(target=lambda: dito.append(self.direto(self.wt / "a0", SPEC_SELAR)))
        clone.start()
        try:
            self.ate(barreira / "metade")
            [self.e] = self.esperas()
            self.vista_ha(self.e, HORA + 60)
            r = self.gancho("import time\nrmdir = os.rmdir\ndef barra(nome, *a, **k):\n"
                            f"    if nome == 'dm':\n        open({str(barreira / 'segue')!r}, 'w').close()\n"
                            f"        fim = time.monotonic() + 60\n        while not os.path.exists({str(barreira / 'fim')!r}):\n"
                            "            assert time.monotonic() < fim, 'o clone não acabou'\n            time.sleep(0.02)\n"
                            "    rmdir(nome, *a, **k)\nos.rmdir = barra")
        finally:
            (barreira / "segue").touch()
            clone.join(90)
        self.assertRegex(self.linha(r, self.e), r"sem registro\.json .*; não consegui apagar \(OSError: ")
        segunda = self.selar("--selar")
        self.assertNotIn("promovida", segunda.stdout)
        self.assertFalse((self.deps / self.k).exists() or self.ancora.exists())
        self.assertIn("sem espera da chave", dito[0])
        self.assertRegex(self.linha(segunda, self.e), rf"\Asobra apagando-{self.e.name}: remoção interrompida; apagada\Z")
        self.assertEqual(self.esperas(), [])

    def test_registro_gravado_depois_do_rename_fica_so_na_sobra(self):
        """O clone já passou da conferência do caminho quando a rodada tira a espera: o registro vai pelo fd e cai na sobra."""
        shutil.rmtree(self.e)
        gravar = MOD.gravar

        def no_fim(nome, *a):
            if nome == "registro.json.novo":
                [self.e] = self.esperas()
                self.vista_ha(self.e, HORA + 60)
                self.linha(self.gancho(self.NO_MEIO.format("raise OSError(errno.EIO, 'disco')")), self.e)
            gravar(nome, *a)
        with mock.patch.object(MOD, "gravar", no_fim):
            self.direto(self.wt / "a0", SPEC_SELAR)
        self.assertTrue((apagando(self.e) / "registro.json").is_file())
        self.assertFalse(self.e.exists())
        r = self.selar("--selar")
        self.assertTrue(self.linha(r, self.e).endswith("; apagada"))
        self.assertNotIn("promovida", r.stdout)

    def test_rodada_morta_no_meio_deixa_a_sobra_fora_do_nome_e_a_seguinte_a_recolhe(self):
        self.vencida()
        self.assertEqual(self.gancho(self.NO_MEIO.format("os._exit(9)")).returncode, 9)
        self.assertEqual(self.esperas(), [apagando(self.e)])
        antes = self.fotografia()
        self.assertTrue(self.linha(self.selar(), self.e).endswith("; apagaria"))
        self.assertEqual(self.fotografia(), antes)
        self.assertTrue(self.linha(self.selar("--selar"), self.e).endswith("; apagada"))
        self.assertEqual((self.esperas(), self.vista(self.e).exists()), ([], False))

    def test_sem_o_rename_a_espera_fica_inteira(self):
        self.vencida()
        r = self.gancho("def nega(*a, **k):\n    raise OSError(errno.EACCES, 'negado')\nos.rename = nega")
        self.assertRegex(self.linha(r, self.e), r"; não consegui apagar \(PermissionError: .*negado.*\)\Z")
        self.assertEqual(MOD.manifesto(str(self.e / "dm")), self.lista)
        self.assertTrue(self.vista(self.e).is_file())

    def test_so_o_nome_exato_da_sobra_sai(self):
        fora = self.e.rename(self.e.with_name(f"apagando-{self.e.name}0"))
        self.assertNotIn("apaga", self.linha(self.selar("--selar"), fora).replace("apagando-", ""))
        self.assertEqual(MOD.manifesto(str(fora / "dm")), self.lista)


class AncoraOrfa(tfc.Base):
    """E1.3550 e E1.3743 (P2.7 e P4.5 de docs/kanban/ataques-copia-leve-l6a-2112.md): a âncora sem modelo dá lugar à da espera
    conferida só se as duas guardam a mesma árvore; senão a chave selada segue recusando, e a âncora fica."""
    pacote, roda, arquivos = tfc.Instalar.pacote, rapido.roda, tfc.Subpasta.arquivos
    escreve, chave, esperas, preparar, direto = Modelo.escreve, Modelo.chave, Modelo.esperas, Modelo.preparar, Modelo.direto
    selar, preparar_espera, fotografia = Selar.selar, Selar.preparar_espera, Selar.fotografia
    na_casa, gancho, copia_nova = Promover.na_casa, Promover.gancho, Promover.copia_nova
    outra, marcador, linha = LimpaEspera.outra, LimpaEspera.marcador, LimpaEspera.linha
    grava, remanifesta, morre = Selar.grava, Selar.remanifesta, Promover.morre

    def setUp(self):
        """A âncora órfã guarda a árvore da espera com outro mtime, como a de uma instalação anterior."""
        super().setUp()
        self.preparar_espera()
        self.deps = self.pasta / "deps"
        self.na_casa(self.pasta)
        self.lista = json.loads((self.e / "manifesto.json").read_text())
        self.ancoras.mkdir(parents=True)
        self.orfa = json.dumps([[*i[:4], i[4] - 1, i[5]] if i[1] == "f" else i for i in self.lista])
        self.assertNotEqual(json.loads(self.orfa), self.lista)
        self.ancora.write_text(self.orfa)

    def recusa_nos_dois_modos(self, motivo):
        """O --seco e a execução dizem a mesma recusa, sem falar em apagar a âncora; a espera fica, e nada vira modelo."""
        seco, real = (re.sub(r"\d+ kB", "", self.linha(self.selar(*modo), self.e))  # o RecursionError diz quanto da pilha usou
                      for modo in (("--selar", "--seco"), ("--selar",)))
        self.assertRegex(seco, rf"\Arecusaria {self.k}: .*{motivo}.* \(espera {self.e.name}\)\Z")
        self.assertEqual(real, seco.replace("recusaria", "recusada", 1))
        self.assertTrue(self.e.is_dir())
        self.assertFalse(os.path.lexists(self.deps / self.k) or self.novo.exists())

    def promovida(self, r):
        self.assertEqual(self.linha(r, self.e), f"promovida {self.k} (espera {self.e.name}); apagou a âncora órfã da chave")
        self.assertEqual(json.loads(self.ancora.read_text()), self.lista)
        self.assertEqual(MOD.manifesto(str(self.deps / self.k / "dm")), self.lista)
        self.assertFalse(self.e.exists() or self.novo.exists())

    def intacta(self):
        self.assertEqual(self.ancora.read_text(), self.orfa)

    def test_modelo_apagado_pelo_agente_a_chave_promove_de_novo(self):
        """P4.5: `rm -rf` do modelo promovido; com outra espera da chave, a rodada seguinte promove e a cópia nova usa o modelo."""
        guardada = self.fora / "guardada"
        shutil.copytree(self.e, guardada, symlinks=True)
        self.promovida(self.selar("--selar"))
        shutil.rmtree(self.deps / self.k)
        guardada.rename(self.e)
        self.promovida(self.selar("--selar"))
        d, r = self.copia_nova()
        self.assertEqual((d / "dm" / ".forge-deps").read_text(), self.k, r.stderr)

    def test_modelo_presente_nao_perde_a_ancora(self):
        """Pasta com arquivo, pasta vazia, link, link quebrado e arquivo em deps/<chave>: a âncora fica, e a espera não promove."""
        alvo, modelo, guardada = self.marcador(), self.deps / self.k, self.fora / "guardada"
        self.deps.mkdir()
        shutil.copytree(self.e, guardada, symlinks=True)
        for nome, cria in (("pasta", lambda: (modelo / "dm").mkdir(parents=True)), ("vazia", modelo.mkdir),
                           ("link", lambda: modelo.symlink_to(alvo)), ("link quebrado", lambda: modelo.symlink_to(self.fora / "nada")),
                           ("arquivo", lambda: modelo.write_text("x"))):
            with self.subTest(nome):
                cria()
                antes = os.lstat(modelo)
                for modo in ("--selar", "--seco"), ("--selar",):
                    linha = self.linha(self.selar(*modo), self.e)
                    self.assertRegex(linha, r"\Arecus.*já existe")
                    self.assertNotIn("órfã", linha)
                    self.intacta()
                    self.assertEqual(os.lstat(modelo).st_ino, antes.st_ino)
                shutil.rmtree(modelo) if nome in ("pasta", "vazia") else modelo.unlink()
                shutil.copytree(guardada, self.e, symlinks=True)
        self.assertEqual(os.listdir(alvo), ["fica"])

    def test_deps_que_e_link_nao_leva_a_apagar_nada(self):
        alvo = self.marcador()
        self.deps.symlink_to(alvo)
        for modo in ("--selar", "--seco"), ("--selar",):
            with self.subTest(modo=modo):
                r = self.selar(*modo)
                self.assertEqual(r.returncode, 1, r.stderr)
                self.assertNotIn("órfã", r.stdout)
                self.intacta()
                self.assertTrue(self.e.is_dir())
                self.assertEqual(os.listdir(alvo), ["fica"])

    def test_chave_selada_nao_recebe_outro_conteudo(self):
        """A chave promovida cujo modelo sumiu recusa a espera de conteúdo diferente e coerente; a cópia nova instala a própria."""
        guardada = self.fora / "guardada"
        shutil.copytree(self.e, guardada, symlinks=True)
        self.promovida(self.selar("--selar"))
        shutil.rmtree(self.deps / self.k)
        guardada.rename(self.e)
        (self.e / "dm" / "a-mais").write_text("outro\n")
        self.remanifesta()
        antes = self.ancora.read_text()
        self.recusa_nos_dois_modos("a espera difere da âncora sem modelo da chave, que já existe")
        self.assertEqual(self.ancora.read_text(), antes)
        d, r = self.copia_nova()
        self.assertFalse((d / "dm" / "a-mais").exists() or (d / "dm" / ".forge-deps").exists(), r.stderr)

    def test_ancora_que_difere_em_qualquer_campo_recusa(self):
        """Item a mais ou a menos, tipo, modo, tamanho, sha256 e alvo do link; e o JSON que não é uma lista de listas."""
        def muda(tipo, campo, valor):
            lista = json.loads(self.orfa)
            next(i for i in lista if i[1] == tipo)[campo] = valor
            return lista

        orfa = json.loads(self.orfa)
        for nome, guardada in (("a mais", [*orfa, ["z", "f", 0o644, 0, 0, "0" * 64]]), ("a menos", orfa[1:]), ("vazia", []),
                               ("caminho", muda("f", 0, "outro")), ("tipo", muda("f", 1, "d")), ("modo", muda("f", 2, 0o755)),
                               ("tamanho", muda("f", 3, 1)), ("sha256", muda("f", 5, "0" * 64)), ("link", muda("l", 5, "../fora")),
                               ("objeto", {"a": 1}), ("número", 5), ("lista de textos", ["abcdef"]), ("lista de números", [5]),("nulo", None)):
            with self.subTest(nome):
                self.ancora.write_text(json.dumps(guardada))
                self.recusa_nos_dois_modos("a espera difere da âncora sem modelo da chave, que já existe")
                self.assertEqual(json.loads(self.ancora.read_text()), guardada)

    def test_ancora_que_nao_se_le_recusa(self):
        """Link (mesmo para uma lista igual) e link quebrado não são seguidos; pasta, FIFO e JSON quebrado ou fundo demais também recusam."""
        igual = self.fora / "igual"
        igual.write_text(self.orfa)
        for nome, cria in (("link", lambda: self.ancora.symlink_to(igual)), ("quebrado", lambda: self.ancora.symlink_to(self.fora / "nada")),
                           ("pasta", self.ancora.mkdir), ("fifo", lambda: os.mkfifo(self.ancora)),
                           ("json", lambda: self.ancora.write_text("{")), ("fundo", lambda: self.ancora.write_text("[" * 200000))):
            with self.subTest(nome):
                self.ancora.rmdir() if self.ancora.is_dir() else self.ancora.unlink()
                cria()
                antes = os.lstat(self.ancora)
                self.recusa_nos_dois_modos(r"não li \(.*\) a âncora sem modelo da chave, que já existe")
                self.assertEqual((os.lstat(self.ancora).st_ino, os.lstat(self.ancora).st_mode), (antes.st_ino, antes.st_mode))
        self.assertEqual(igual.read_text(), self.orfa)
        self.assertFalse((self.fora / "nada").exists())

    def test_ancora_trocada_depois_de_lida_nao_sai(self):
        """A que sai é a que foi comparada: trocada por outro arquivo ou reescrita, logo depois da leitura ou já no `promover`, recusa."""
        outra = self.fora / "outra"
        troca = {"trocada": f"os.replace({str(outra)!r}, {str(self.ancora)!r})", "reescrita": f"open({str(self.ancora)!r}, 'w').write('[]')"}
        passos = {"na leitura": "ler = m.ler_teto\ndef l(n, *a):\n    r = ler(n, *a)\n    if n.endswith('.manifesto'):\n        {}\n    return r\n"
                                "m.ler_teto = l", "no promover": "def g(*a):\n    gravar(*a)\n    {}\nm.gravar = g"}
        for como, codigo in troca.items():
            for quando, passo in passos.items():
                with self.subTest(como=como, quando=quando):
                    self.ancora.write_text(self.orfa)
                    outra.write_text("[]")
                    linha = self.linha(self.gancho(passo.format(codigo)), self.e)
                    self.assertRegex(linha, rf"\Arecusada {self.k}: .*mudou depois de lida.* \(espera {self.e.name}\)\Z")
                    self.assertEqual(self.ancora.read_text(), "[]")
                    self.assertTrue(self.e.is_dir())
                    self.assertFalse(self.novo.exists() or (self.deps / self.k).exists())

    def test_espera_recusada_pela_conferencia_nao_apaga_a_ancora(self):
        """O conteúdo recusado, o ilegível, a em escrita e o nome fora do padrão."""
        ruim, ilegivel, escrita, curta = self.outra("a", x=1), self.outra("b"), self.outra("c"), self.e.with_name(f"{self.k}-{'0' * 15}")
        (ilegivel / "registro.json").write_text("{")
        (escrita / "registro.json").unlink()
        self.e.rename(curta)
        for modo in ("--selar", "--seco"), ("--selar",):
            with self.subTest(modo=modo):
                r = self.selar(*modo)
                self.assertEqual((r.returncode, r.stdout.count("recus")), (0, 3), r.stdout + r.stderr)
                self.assertNotRegex(r.stdout, "órfã|âncora")
                self.intacta()
        self.assertFalse(ruim.exists() or ilegivel.exists())
        self.assertTrue(escrita.is_dir() and curta.is_dir())

    def test_morte_no_meio_da_promocao_deixa_a_ancora(self):
        """Morto depois da .novo ou do rename da espera: a chave nunca fica sem âncora."""
        for passo in (1, 2):
            with self.subTest(passo=passo):
                self.morre(passo)
                self.intacta()
                self.novo.unlink()

    def test_seco_diz_e_nao_apaga(self):
        """Sem `deps` e com ela vazia; a segunda espera da chave, mesmo de outro conteúdo, é repetida da que a rodada promoveria, como
        na execução, e não repete a âncora."""
        self.e = self.e.rename(self.e.with_name(f"{self.k}-{'0' * 16}"))
        segunda = self.outra("f")
        (segunda / "dm" / "a-mais").write_text("outro\n")
        (segunda / "manifesto.json").write_text(json.dumps(MOD.manifesto(str(segunda / "dm"))))
        for existe in (False, True):
            with self.subTest(existe=existe):
                if existe:
                    self.deps.mkdir()
                antes = self.fotografia()
                r = self.selar()
                self.assertEqual(self.fotografia(), antes)
                self.assertEqual(self.linha(r, self.e), f"promoveria {self.k} (espera {self.e.name}); apagaria a âncora órfã da chave")
                self.assertRegex(self.linha(r, segunda), r"\Arecusaria .*: o modelo ou a âncora da chave já existe .*\); apagaria\Z")
        real = self.selar("--selar")
        self.promovida(real)
        self.assertRegex(self.linha(real, segunda), r"\Arecusada .*: o modelo ou a âncora da chave já existe .*\); apagada\Z")

    def test_promocao_que_falha_deixa_a_ancora(self):
        """O rename da espera que falha: a âncora fica, a .novo desta rodada sai, e a rodada seguinte promove."""
        linha = self.linha(self.gancho("def r(*a, **k):\n    raise OSError(errno.EACCES, 'negado')\nos.rename = r"), self.e)
        self.assertRegex(linha, rf"\Arecusada {self.k}: .*negado.* \(espera {self.e.name}\)\Z")
        self.intacta()
        self.assertFalse(self.novo.exists() or (self.deps / self.k).exists())
        self.promovida(self.selar("--selar"))

    def test_novo_preso_sai_e_a_ancora_orfa_da_lugar(self):
        """Com a .novo de uma rodada morta ao lado da âncora sem modelo, os dois modos dizem o mesmo, e a chave promove."""
        self.novo.write_text("[]")
        self.assertEqual(self.linha(self.selar(), self.e), f"promoveria {self.k} (espera {self.e.name}); apagaria a âncora órfã da chave")
        self.intacta()
        self.promovida(self.selar("--selar"))

    def test_a3_2_modelo_com_ancora_fica_e_so_a_sobra_sai(self):
        (self.deps / self.k).mkdir(parents=True)
        self.novo.write_text("[]")
        self.assertRegex(self.linha(self.selar(), self.e), r"\Arecusaria .*já existe .*; apagaria\Z")
        self.assertRegex(self.linha(self.selar("--selar"), self.e), r"\Arecusada .*já existe .*; apagada\Z")
        self.intacta()
        self.assertTrue((self.deps / self.k).is_dir())
        self.assertFalse(self.novo.exists())

    def test_modelo_que_some_depois_da_olhada_nao_troca_a_ancora(self):
        """O agente tira deps/<chave> entre a procura da órfã e o `promover`: recusa, e a âncora e a espera ficam."""
        (self.deps / self.k).mkdir(parents=True)
        r = self.gancho(f"promover = m.promover\ndef some(*a):\n    os.rmdir({str(self.deps / self.k)!r})\n    return promover(*a)\n"
                        "m.promover = some")
        self.assertRegex(self.linha(r, self.e), rf"\Arecusada {self.k}: .*já existe \(espera {self.e.name}\)\Z")
        self.intacta()
        self.assertTrue(self.e.is_dir())
        self.assertFalse((self.deps / self.k).exists() or self.novo.exists())

    def test_modelo_que_aparece_depois_da_olhada_nao_diz_que_a_ancora_saiu(self):
        """O agente põe deps/<chave> entre a comparação e o `promover`: recusa, e a âncora fica."""
        r = self.gancho(f"promover = m.promover\ndef poe(*a):\n    os.mkdir({str(self.deps / self.k)!r})\n    return promover(*a)\n"
                        "m.promover = poe")
        self.assertRegex(self.linha(r, self.e), rf"\Arecusada {self.k}: o modelo ou a âncora da chave já existe \(espera {self.e.name}\)")
        self.assertNotIn("órfã", r.stdout)
        self.intacta()
        self.assertFalse(self.novo.exists())

    def test_so_o_nome_de_ancora_sai(self):
        """Lista positiva: maiúscula, 63 ou 65 hex, quebra de linha no fim e caminho não contam como âncora órfã; os 64 hex contam."""
        self.deps.mkdir()
        fds = [os.open(p, os.O_RDONLY | os.O_DIRECTORY) for p in (self.deps, self.ancoras)]
        self.addCleanup(lambda: [os.close(fd) for fd in fds])
        for chave in ("A" * 64, "a" * 63, "a" * 65, "a" * 63 + "\n", "../" + "a" * 61):
            with self.subTest(chave=chave):
                arquivo = self.ancoras / f"{chave}.manifesto"
                arquivo.write_text(self.orfa)
                self.assertEqual(MOD.conferir_orfa(chave, *fds, self.lista), (self.lista, None))
        self.assertEqual(MOD.conferir_orfa(self.k, *fds, self.lista), (self.lista, MOD.identidade(self.ancora.name, fds[1])))


class PorProjeto(tfc.Base):
    """E1.3429 (docs/kanban/desenho-copia-estado-por-projeto-2212.md, linha 1 da §6): cada casa tem a própria pasta de âncoras."""
    pacote, arquivos = tfc.Instalar.pacote, tfc.Subpasta.arquivos
    roda, escreve, chave, esperas = rapido.roda, Modelo.escreve, Modelo.chave, Modelo.esperas
    preparar, direto, selar, preparar_espera = Modelo.preparar, Modelo.direto, Selar.selar, Selar.preparar_espera

    def setUp(self):
        super().setUp()
        self.preparar_espera()
        self.estado = self.fora / "estado" / "forge" / "deps"

    def projeto(self, nome):
        """Um clone da mesma origem, como projeto (.forge/config.json), com as cópias em <projeto>/.forge/wt."""
        p = self.home / nome
        self.git(self.home, "clone", "-q", str(self.origem), str(p))
        (p / ".forge").mkdir()
        (p / ".forge" / "config.json").write_text("{}")
        return p

    def copia_em(self, p, nome):
        """(a cópia nova do projeto com --instalar, o que ela disse)."""
        d = p / ".forge" / "wt" / nome
        r = subprocess.run([sys.executable, "-I", str(self.bin), "clone", str(d), "--branch", "melhoria/i", "--origem", str(self.origem),
                            "--instalar"], cwd=p, env=self.env, capture_output=True, text=True, errors="surrogateescape")
        self.assertEqual(r.returncode, 0, r.stderr)
        return d, r.stderr

    def espera_em(self, p, nome="c0"):
        """A cópia instala a própria, e a espera da chave nasce na casa do projeto."""
        dito = self.copia_em(p, nome)[1]
        self.assertIn(f"sem modelo de dependências da chave {self.k}", dito)
        self.assertIn("foi à espera", dito)

    def ancora(self, casa):
        return self.estado / id_da_casa(casa) / f"{self.k}.manifesto"

    def promove(self, p):
        """O deps --selar do projeto promove, a âncora fica na pasta da casa dele e a cópia seguinte usa o modelo dele."""
        self.assertRegex(self.selar(cwd=p).stdout, rf"\Apromoveria {self.k} [^\n]*\n\Z")
        r = self.selar("--selar", cwd=p)
        self.assertRegex(r.stdout, rf"\Apromovida {self.k} [^\n]*\n\Z", r.stderr)
        self.assertEqual(json.loads(self.ancora(p / ".forge").read_text()), MOD.manifesto(str(p / ".forge" / "deps" / self.k / "dm")))
        d, dito = self.copia_em(p, "usa")
        self.assertEqual((d / "dm" / ".forge-deps").read_text(), self.k, dito)

    def test_dois_clones_da_mesma_origem_com_a_mesma_chave_promovem_e_usam_o_proprio(self):
        a, b = self.projeto("a"), self.projeto("b")
        for p in (a, b):
            self.espera_em(p)
            self.promove(p)
        self.assertEqual(sorted(e.name for e in self.estado.iterdir()), sorted(id_da_casa(p / ".forge") for p in (a, b)))

    def test_novo_preso_num_projeto_nao_barra_o_outro(self):
        a, b = self.projeto("a"), self.projeto("b")
        for p in (a, b):
            self.espera_em(p)
        preso = self.ancora(a / ".forge").with_suffix(".manifesto.novo")
        preso.parent.mkdir(parents=True)
        preso.write_text("[]")
        self.promove(b)
        self.assertEqual(preso.read_text(), "[]")  # a rodada de B só tira as sobras da pasta dela
        self.promove(a)

    def test_a3_4_espera_e_modelo_ficam_fora_do_git_do_projeto(self):
        """O `git status -uall` do projeto não vê `deps-espera` com a espera nem `deps` com o modelo."""
        p = self.projeto("a")

        def visto():
            return [n for n in self.git(p, "status", "--porcelain", "-uall").stdout.splitlines() if "deps" in n]
        self.espera_em(p)
        self.assertEqual(visto(), [])
        self.promove(p)
        self.assertTrue((p / ".forge" / "deps" / self.k / "dm" / "propria").is_file())
        self.assertEqual(visto(), [])
        (p / ".forge" / "deps" / ".gitignore").unlink()
        self.assertNotEqual(visto(), [])  # o que o .gitignore esconde existe

    def test_ancora_sem_modelo_so_segura_a_espera_da_propria_casa(self):
        """A âncora de A (o modelo saiu) segura a espera de A e não a de B, e a rodada de B não a tira (E1.3550); a solta em
        <estado>/deps não é de ninguém: não se lê nem sai."""
        a, b = self.projeto("a"), self.projeto("b")
        solta = self.estado / f"{self.k}.manifesto"
        solta.parent.mkdir(parents=True)
        solta.write_text("[]")
        self.espera_em(a)
        self.promove(a)
        shutil.rmtree(a / ".forge" / "deps" / self.k)
        self.espera_em(a, "c1")  # M3.3: só com a âncora, a espera nasce
        self.espera_em(b)
        antes = self.ancora(a / ".forge").read_text()
        self.promove(b)
        self.assertEqual((solta.read_text(), self.ancora(a / ".forge").read_text()), ("[]", antes))

    def test_rodada_num_projeto_nao_apaga_a_espera_do_outro(self):
        """E1.3445: com o par da chave em A, a rodada de A não toca a espera recusada de B, e a de B não acha a dela repetida."""
        a, b = self.projeto("a"), self.projeto("b")
        for p in (a, b):
            self.espera_em(p)
        self.promove(a)
        [boa] = (b / ".forge" / "deps-espera").glob(f"{self.k}-*")
        ruim = boa.with_name(f"{self.k}-{'f' * 16}")
        shutil.copytree(boa, ruim, symlinks=True)
        (ruim / "registro.json").write_text("{}")
        self.assertEqual(self.selar("--selar", cwd=a).stdout, "")
        self.assertTrue(boa.is_dir() and ruim.is_dir())
        r = self.selar("--selar", cwd=b)
        self.assertIn(f"promovida {self.k} (espera {boa.name})\n", r.stdout, r.stderr)
        self.assertIn(f"(espera {ruim.name}); apagada\n", r.stdout)
        self.assertTrue((a / ".forge" / "deps" / self.k).is_dir() and self.ancora(a / ".forge").is_file())

    def test_rodada_num_projeto_nao_toca_a_vista_nem_a_espera_vencida_do_outro(self):
        """E1.3494: o mesmo nome de espera nos dois projetos, vencida nos dois: a rodada de A só apaga a de A."""
        a, b = self.projeto("a"), self.projeto("b")
        pares = []
        for p in (a, b):
            e = p / ".forge" / "deps-espera" / self.e.name
            shutil.copytree(self.e, e, symlinks=True)
            (e / "registro.json").unlink()
            vista = self.estado / id_da_casa(p / ".forge") / f"{e.name}.vista"
            vista.parent.mkdir(parents=True)
            vista.write_text("")
            os.utime(vista, (1, 1))
            pares.append((e, vista))
        (ea, va), (eb, vb) = pares
        self.assertIn("; apagada\n", self.selar("--selar", cwd=a).stdout)
        self.assertFalse(ea.exists() or va.exists())
        self.assertTrue(eb.is_dir() and vb.is_file())
        self.assertEqual(vb.stat().st_mtime, 1)

    def test_caminho_que_nao_e_utf8(self):
        p = self.projeto(os.fsdecode(b"proj\xe9"))
        self.espera_em(p)
        self.promove(p)

    def test_pasta_das_copias_como_link_vale_pelo_caminho_real(self):
        real = self.home / "contrib-real"
        self.pasta.rename(real)
        self.pasta.symlink_to(real)
        r = self.selar("--selar")
        self.assertIn(f"promovida {self.k} ", r.stdout, r.stderr)
        self.assertTrue(self.ancora(real).is_file())
        r = self.roda(self.wt / "n1", "--instalar")
        self.assertEqual((self.wt / "n1" / "dm" / ".forge-deps").read_text(), self.k, r.stderr)

    def test_claude_plugin_criado_no_projeto_nao_mistura_o_par(self):
        """O .claude-plugin criado no projeto leva o --selar à casa do Forge: modelo e âncora dela, juntos; os do projeto não nascem."""
        a = self.projeto("a")
        self.espera_em(a)
        (a / ".claude-plugin").mkdir()
        self.assertIn(f"promovida {self.k} (espera {self.e.name})", self.selar("--selar", cwd=a).stdout)
        self.assertTrue(self.ancora(self.pasta).is_file() and (self.pasta / "deps" / self.k).is_dir())
        self.assertFalse(self.ancora(a / ".forge").parent.exists() or (a / ".forge" / "deps").exists())
        (a / ".claude-plugin").rmdir()
        self.assertIn("falta o modelo ou a âncora", self.copia_em(a, "c1")[1])
        self.promove(a)


class EmSubpasta(tfc.Base):
    """E1.4186: a cópia em qualquer nível da pasta das cópias usa a casa (deps, deps-espera e âncoras) que o `deps --selar` lê."""
    pacote, arquivos = tfc.Instalar.pacote, tfc.Subpasta.arquivos
    roda, escreve, chave, esperas = rapido.roda, Modelo.escreve, Modelo.chave, Modelo.esperas
    preparar, direto, selar, preparar_espera = Modelo.preparar, Modelo.direto, Selar.selar, Selar.preparar_espera
    projeto, copia_em, ancora = PorProjeto.projeto, PorProjeto.copia_em, PorProjeto.ancora

    def setUp(self):
        super().setUp()
        self.preparar_espera()
        self.estado = self.fora / "estado" / "forge" / "deps"

    def so_na_casa(self, casa):
        """Nenhum `deps` nem `deps-espera` fora da casa: nem ao lado da cópia, nem na pasta das cópias, nem no HOME."""
        achadas = {Path(d) / n for d, subs, _ in os.walk(self.home) for n in subs if n in ("deps", "deps-espera")}
        self.assertEqual({a.parent for a in achadas}, {casa})

    def usa(self, d, dito):
        self.assertEqual((d / "dm" / ".forge-deps").read_text(), self.k, dito)

    def no_projeto(self):
        """Um projeto sem a espera que o preparo deixou na casa do Forge."""
        shutil.rmtree(self.pasta / "deps-espera")
        return self.projeto("a")

    def test_no_projeto_a_espera_da_subpasta_e_promovida_e_a_copia_seguinte_usa_o_modelo(self):
        p = self.no_projeto()
        self.assertIn("foi à espera", self.copia_em(p, "n1/a")[1])
        self.so_na_casa(p / ".forge")
        self.assertIn("já há uma espera completa", self.copia_em(p, "raso")[1])
        r = self.selar("--selar", cwd=p)
        self.assertRegex(r.stdout, rf"\Apromovida {self.k} [^\n]*\n\Z", r.stderr)
        self.assertTrue(self.ancora(p / ".forge").is_file())
        for nome in ("n1/c", "n1/n2/c", "raso-2"):
            with self.subTest(nome):
                self.usa(*self.copia_em(p, nome))
        self.so_na_casa(p / ".forge")

    def test_no_forge_todo_nivel_da_pasta_das_copias_usa_a_mesma_casa(self):
        shutil.rmtree(self.e)  # a espera do preparo, feita pela cópia no primeiro nível
        d = self.wt / "n1" / "a"
        self.assertIn("foi à espera", self.roda(d, "--instalar").stderr)
        r = self.selar("--selar")
        self.assertRegex(r.stdout, rf"\Apromovida {self.k} [^\n]*\n\Z", r.stderr)
        for d in (self.wt / "n1" / "c", self.wt / "raso", self.pasta / "sem-wt"):
            with self.subTest(d.name):
                self.usa(d, self.roda(d, "--instalar").stderr)
        self.so_na_casa(self.pasta)

    def test_subpasta_por_link(self):
        """O link para dentro da pasta das cópias usa a casa do projeto; o link para fora é recusado, e nada nasce do outro lado."""
        p = self.no_projeto()
        wt = p / ".forge" / "wt"
        (wt / "real" / "fundo").mkdir(parents=True)
        (wt / "dentro").symlink_to(wt / "real" / "fundo")
        self.assertIn("foi à espera", self.copia_em(p, "dentro/a")[1])
        self.so_na_casa(p / ".forge")
        alvo = self.fora / "alvo" / "sub"
        alvo.mkdir(parents=True)
        (wt / "para-fora").symlink_to(alvo)
        self.recusa_fora(p, wt / "para-fora" / "a")
        self.assertEqual(list((self.fora / "alvo").rglob("*")), [alvo])

    def recusa_fora(self, p, d):
        r = subprocess.run([sys.executable, "-I", str(self.bin), "clone", str(d), "--branch", "melhoria/i", "--origem", str(self.origem),
                            "--instalar"], cwd=p, env=self.env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("o destino fica fora de", r.stderr)
        self.assertFalse(d.exists())

    def test_copia_fora_da_pasta_das_copias(self):
        """O destino fora é recusado; e, chamada direto com uma cópia de fora, a espera não nasce dois níveis acima dela."""
        p = self.no_projeto()
        d = self.fora / "x" / "y" / "a"
        self.recusa_fora(p, d)
        self.assertFalse((self.fora / "x").exists() or (p / ".forge" / "deps-espera").exists())
        self.git(self.home, "clone", "-q", str(self.origem), str(d))
        (d / "dm").mkdir()
        self.direto(d, SPEC_SELAR)
        self.assertEqual([n.name for n in (self.fora / "x").iterdir()], ["y"])

    def test_subpasta_com_nome_de_controle(self):
        """`.lixo` e `dono-*` como subpasta: a casa é a de sempre, e a pasta de controle só ganha a cópia."""
        p = self.no_projeto()
        for sub, dito in ((".lixo", "foi à espera"), ("dono-x", "já há uma espera completa")):
            with self.subTest(sub):
                d, saida = self.copia_em(p, f"{sub}/a")
                self.assertIn(dito, saida)
                self.assertEqual(list(d.parent.iterdir()), [d])
                self.so_na_casa(p / ".forge")


if __name__ == "__main__":
    unittest.main()
