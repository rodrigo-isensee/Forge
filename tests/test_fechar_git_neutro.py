"""SEG-GIT-FORA-DO-SANDBOX (v048 E14.1001): todo `git` do `bin/forge-fechar` passa pela função `git` do script. Leitura e plumbing
rodam sem fsmonitor, sem ganchos e sem filtros nem drivers de merge da config da cópia; o envio (push, commit, merge) roda só sem
fsmonitor e com os ganchos ATIVOS (o pre-push roda, R-VERIFY). O `com_teto git ...` (push --delete, ls-remote) leva a mesma config.

Reaproveita o ambiente de `test_fechar.Fechar` (repositório temporário, `gh` e `forge-check` falsos) sem herdar os testes dele.
"""
import base64
import contextlib
import shutil
import socketserver
import ssl
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import remoto_sem_manutencao, sem_git_herdado  # noqa: E402
from apoio_locale import exigir_locale  # noqa: E402
import test_fechar as base  # noqa: E402  (o módulo, não a classe: a classe seria coletada de novo aqui)
import test_fechar_corte as corte  # noqa: E402
import test_forge_fechar as limpeza  # noqa: E402

# Registra cada chamada do script (as do `gh` falso, marcadas por GH_FALSO_RODANDO, ficam fora) com a config que chegou pelo ambiente;
# as do `forge-copia limpar` (outro programa, com a blindagem própria: WORKTREE-REMOVE-LIMPAR-E-FECHAR), marcadas por GIT_DE_COPIA pelo
# `python3` falso que o roda, também ficam fora.
# $ESTADO/filtro_ilegivel: a leitura das chaves de filtro falha (128).
GIT_REGISTRA = r'''#!/usr/bin/env bash
[ -n "${GH_FALSO_RODANDO-}" ] && exec "$(dirname "$0")/git-base" "$@"
[ -n "${GIT_DE_COPIA-}" ] && exec "$(dirname "$0")/git-base" "$@"
cfg=""; i=0
while [ "$i" -lt "${GIT_CONFIG_COUNT:-0}" ]; do k="GIT_CONFIG_KEY_$i" v="GIT_CONFIG_VALUE_$i"; cfg="$cfg ${!k}=${!v}"; i=$((i + 1)); done
printf '%s ::%s\n' "$*" "$cfg" >> "$ESTADO/chamadas_git"
if [ "$1" = config ] && [[ "$*" == *"--get-regexp ^(filter"* ]] && [ -f "$ESTADO/filtro_ilegivel" ]; then echo "fatal: bad config" >&2; exit 128; fi
exec "$(dirname "$0")/git-base" "$@"
'''
ENVIO = ("push", "commit", "merge")


class Teste(unittest.TestCase):
    tearDown = base.Fechar.tearDown
    git = base.Fechar.git
    fechar = base.Fechar.fechar

    def setUp(self):
        base.Fechar.setUp(self)
        bin_ = self.tmp / "bin"
        (bin_ / "git").rename(bin_ / "git-base")
        (bin_ / "git").write_text(GIT_REGISTRA, encoding="utf-8")
        (bin_ / "git").chmod(0o755)
        (bin_ / "python3").write_text('#!/usr/bin/env bash\ncase " $* " in *"/bin/forge-copia "*) export GIT_DE_COPIA=1 ;; esac\n'
                                      f'exec {sys.executable} "$@"\n', encoding="utf-8")
        (bin_ / "python3").chmod(0o755)
        self.marcas = self.tmp / "marcas"
        self.marcas.mkdir()
        gh = self.tmp / "gh-marcado"
        gh.write_text(f'#!/bin/sh\nGH_FALSO_RODANDO=1 exec {self.tmp / "gh"} "$@"\n', encoding="utf-8")
        gh.chmod(0o755)
        self.env["FORGE_GH"] = str(gh)

    def script(self, nome, corpo):
        caminho = self.tmp / nome
        caminho.write_text("#!/bin/sh\n" + corpo, encoding="utf-8")
        caminho.chmod(0o755)
        return caminho

    def chamadas_do_script(self, args=False):
        """(subcomando, config) de cada git que o script rodou (as do teste ficam antes da marca); com `args`, (subcomando, argumentos)."""
        linhas = (self.tmp / "estado" / "chamadas_git").read_text().splitlines()
        saida = []
        for linha in linhas[self.inicio:]:
            texto, cfg = linha.split(" ::", 1)
            partes = texto.split()
            sub = next((p for j, p in enumerate(partes) if not p.startswith("-") and (j == 0 or partes[j - 1] not in ("-C", "-c"))), "")
            saida.append((sub, partes if args else cfg.split()))
        return saida

    def marcar_inicio(self):
        arq = self.tmp / "estado" / "chamadas_git"
        self.inicio = len(arq.read_text().splitlines()) if arq.exists() else 0

    def test_pre_push_roda_no_envio_e_leitura_sem_gancho_nem_fsmonitor(self):
        """O push --delete da limpeza (com_teto) roda o pre-push da cópia; o branch -D não roda gancho nem o fsmonitor da cópia."""
        self.limpeza_com_gancho(com_worktree=False)

    def test_worktree_de_principal_com_config_fora_da_lista_fica_sem_rodar_nada(self):
        """COPIA-LIMPAR-CONFIG: o forge-copia limpar deixa a worktree (limpeza pendente) e não roda o fsmonitor nem o gancho."""
        self.limpeza_com_gancho(com_worktree=True)

    def worktree_na_pasta_das_copias(self):
        wt = self.tmp / ".forge-contrib" / "wt" / "wt-x"  # WORKTREE-REMOVE-LIMPAR-E-FECHAR: a pasta das cópias do forge-copia
        wt.parent.mkdir(parents=True)
        self.git("worktree", "add", "-q", str(wt), "melhoria/x")
        return wt

    def test_worktree_sai_sem_rodar_o_fsmonitor_da_config_global(self):
        """A config global passa pela conferência da config local: quem impede o fsmonitor no status do forge-copia limpar é o BLINDADO."""
        wt = self.worktree_na_pasta_das_copias()
        fsmonitor = self.script("fsmonitor", f"touch {self.marcas}/fsmonitor\nexit 1\n")
        self.git("config", "--global", "core.fsmonitor", str(fsmonitor))
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertFalse(wt.exists())
        self.assertFalse((self.marcas / "fsmonitor").exists(), "nenhum git do fechamento roda o fsmonitor")

    def test_o_motivo_do_fechamento_esconde_o_endereco_no_nome_da_chave(self):
        wt = self.worktree_na_pasta_das_copias()
        self.git("config", "exemplo.https://u:SENHA-FALSA@h.invalid/.x", "1")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 3, r.stderr + r.stdout)
        self.assertTrue(wt.exists())
        self.assertIn("'exemplo.***.x'", r.stderr + r.stdout)
        self.assertNotIn("SENHA-FALSA", r.stdout + r.stderr)

    def limpeza_com_gancho(self, com_worktree):
        ganchos = self.tmp / "ganchos"
        ganchos.mkdir()
        m = self.marcas
        (ganchos / "pre-push").write_text(f'#!/bin/sh\necho "pre-push $*" >> {m}/pre-push\ncat >/dev/null\n', encoding="utf-8")
        (ganchos / "reference-transaction").write_text(f'#!/bin/sh\ncat >> {m}/refs\n', encoding="utf-8")
        for g in ganchos.iterdir():
            g.chmod(0o755)
        wt = self.tmp / ".forge-contrib" / "wt" / "wt-x"  # WORKTREE-REMOVE-LIMPAR-E-FECHAR: a pasta das cópias do forge-copia
        wt.parent.mkdir(parents=True)
        if com_worktree:
            self.git("worktree", "add", "-q", str(wt), "melhoria/x")
        self.git("config", "core.hooksPath", str(ganchos))
        self.git("config", "core.fsmonitor", str(self.script("fsmonitor", f"touch {m}/fsmonitor\nexit 1\n")))
        (m / "refs").unlink(missing_ok=True)
        self.marcar_inicio()
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 3 if com_worktree else 0, r.stderr + r.stdout)
        self.assertIn("origin", (m / "pre-push").read_text(), "o pre-push tem de rodar no envio (R-VERIFY)")
        self.assertNotIn("refs/heads/melhoria/x", (m / "refs").read_text() if (m / "refs").exists() else "",
                         "o branch -D não roda o reference-transaction da cópia")
        self.assertFalse((m / "fsmonitor").exists(), "nenhum git do script roda o fsmonitor da cópia")
        self.assertEqual(wt.exists(), com_worktree)
        if com_worktree:
            self.assertIn("config local fora da lista permitida: 'core.fsmonitor'", r.stderr + r.stdout)
        chamadas = self.chamadas_do_script()
        subs = {s for s, _ in chamadas}
        self.assertTrue({"push", "ls-remote", "worktree"} | (set() if com_worktree else {"branch"}) <= subs, subs)
        self.assertFalse(any(s == "worktree" and "remove" in a for s, a in self.chamadas_do_script(args=True)))
        for sub, cfg in chamadas:
            if sub == "config":
                continue  # a leitura das chaves de filtro roda com a mesma config, já conferida na chamada que a pediu
            self.assertIn("core.fsmonitor=", cfg, sub)
            self.assertEqual("core.hooksPath=/dev/null" in cfg, sub not in ENVIO, (sub, cfg))

    def test_driver_de_merge_da_copia_nao_roda_no_merge_tree(self):
        """O merge-tree do passo 2b roda com o driver de merge da cópia em `false`: conflito, e o programa dela não roda."""
        m = self.marcas
        self.git("config", "merge.mau.driver", str(self.script("driver", f"touch {m}/driver\nexit 0\n")))
        (self.proj / ".git" / "info").mkdir(exist_ok=True)
        (self.proj / ".git" / "info" / "attributes").write_text("a merge=mau\n", encoding="utf-8")
        self.git("switch", "-q", "-c", "melhoria/m", "develop")
        (self.proj / "a").write_text("1\nramo\n")
        self.git("commit", "-q", "-am", "feat: ramo")
        self.git("push", "-q", "origin", "melhoria/m")
        self.git("switch", "-q", "develop")
        (self.proj / "a").write_text("base\n1\n")
        self.git("commit", "-q", "-am", "feat: base")
        self.git("push", "-q", "origin", "develop")
        self.marcar_inicio()
        r = self.fechar("p1", "--ref", "melhoria/m", "--sem-limpar")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("parou no passo 2b: o merge de origin/develop em melhoria/m tem conflito", r.stderr)
        self.assertFalse((m / "driver").exists(), "o driver de merge da cópia não pode rodar")
        cfgs = [c for s, c in self.chamadas_do_script() if s == "merge-tree"]
        self.assertTrue(cfgs)
        for cfg in cfgs:
            self.assertTrue({"core.fsmonitor=", "core.hooksPath=/dev/null", "merge.mau.driver=false"} <= set(cfg), cfg)

    def test_config_ilegivel_na_leitura_dos_filtros_o_git_nao_roda(self):
        (self.estado / "filtro_ilegivel").touch()
        self.marcar_inicio()
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertIn("não li a config de filtros do git; o git worktree não rodou", r.stderr)
        self.assertNotIn("worktree", [s for s, _ in self.chamadas_do_script()])
        self.assertFalse([c for c in base.Fechar.chamadas(self) if c.startswith("forge-check pr")], "parou antes do passo 1")

    def test_contador_herdado_fora_da_forma_nao_e_avaliado(self):
        """GIT_CONFIG_COUNT herdado que não é número curto não entra na aritmética do bash (que rodaria o `$(...)` do valor)."""
        marca = self.marcas / "injetado"
        r = self.fechar("p1", "--ref", "melhoria/x", GIT_CONFIG_COUNT=f"a[$(touch {marca})]")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("GIT_CONFIG_COUNT do ambiente fora da forma", r.stderr)
        self.assertFalse(marca.exists())
        self.assertFalse((self.estado / "chamadas_git").exists(), "nenhum git rodou")

    def test_contador_herdado_com_digito_de_outra_escrita_para_em_qualquer_locale(self):
        """E1.646: o contador é conferido com os dígitos 0 a 9, sem o `[0-9]` do locale (en_US.UTF-8 casa o U+0663)."""
        exigir_locale(self, "en_US.UTF-8")
        for loc in ("en_US.UTF-8", "C"):
            with self.subTest(locale=loc):
                r = self.fechar("p1", "--ref", "melhoria/x", GIT_CONFIG_COUNT="\u0663", LANG=loc, LC_ALL=loc)
                self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
                self.assertIn("GIT_CONFIG_COUNT do ambiente fora da forma", r.stderr)

    def test_contador_herdado_com_zero_a_esquerda_para_antes_de_todo_git(self):
        """v052 E900.110: o bash lê o zero à esquerda em octal e o git em decimal; o contador assim para antes de qualquer git."""
        for valor in ("010", "077", "08", "00", "01", "000", "0010", "1000"):
            with self.subTest(contador=valor):
                (self.estado / "chamadas_git").unlink(missing_ok=True)
                r = self.fechar("p1", "--ref", "melhoria/x", "--dry-run", GIT_CONFIG_COUNT=valor)
                self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
                self.assertIn("GIT_CONFIG_COUNT do ambiente fora da forma", r.stderr)
                self.assertFalse((self.estado / "chamadas_git").exists(), "nenhum git rodou")

    def test_contador_herdado_na_forma_leva_as_chaves_herdadas_e_as_do_script(self):
        """v052 E900.110: ausente, vazio, 0 e o número sem zero à esquerda seguem: todo git recebe as chaves herdadas e as do script."""
        for valor in (None, "", "0", "1", "10", "100"):
            with self.subTest(contador=valor):
                herdadas = [f"t.k{i}=v{i}" for i in range(int(valor or 0))]
                extra = {f"GIT_CONFIG_{lado}_{i}": v for i, par in enumerate(herdadas) for lado, v in zip(("KEY", "VALUE"), par.split("="))}
                self.env.pop("GIT_CONFIG_COUNT", None)
                if valor is not None:
                    extra["GIT_CONFIG_COUNT"] = valor
                self.marcar_inicio()
                r = self.fechar("p1", "--ref", "melhoria/x", "--dry-run", **extra)
                self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
                # só as chamadas da função `git` do script (a chave é dela): os programas que ele chama limpam o ambiente por conta própria
                chamadas = [(s, c) for s, c in self.chamadas_do_script() if "push.followTags=false" in c]
                self.assertLessEqual({"rev-parse", "worktree"}, {s for s, _ in chamadas})
                for sub, cfg in chamadas:
                    self.assertEqual(cfg[:len(herdadas) + 1], herdadas + ["core.fsmonitor="], sub)

    def test_contador_herdado_valido_fica_e_vale_no_envio(self):
        """A config herdada pelo ambiente continua (as chaves do script vêm depois dela): o gancho dado por ela roda no push."""
        ganchos = self.tmp / "ganchos-herdados"
        ganchos.mkdir()
        (ganchos / "pre-push").write_text(f'#!/bin/sh\necho herdado >> {self.marcas}/pre-push\ncat >/dev/null\n', encoding="utf-8")
        (ganchos / "pre-push").chmod(0o755)
        r = self.fechar("p1", "--ref", "melhoria/x", GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="core.hooksPath",
                        GIT_CONFIG_VALUE_0=str(ganchos))
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual((self.marcas / "pre-push").read_text(), "herdado\n")


    def test_status_da_worktree_no_2b_nao_entra_no_repositorio_aninhado(self):
        """E1.3662: o passo 2b confere a worktree da branch sem rodar git dentro do repositório aninhado nela, que tem config própria."""
        marca = self.marcas / "aninhado"
        self.git("switch", "-q", "develop")
        wt = self.tmp / "wt-n"
        self.git("worktree", "add", "-q", "-b", "melhoria/n", str(wt), "develop")
        (self.proj / "novo-da-base").write_text("base\n")
        self.git("add", "novo-da-base")
        self.git("commit", "-q", "-m", "feat: base")
        self.git("push", "-q", "origin", "develop")
        sub = wt / "sub"
        self.git("init", "-q", str(sub))
        (sub / "s").write_text("1\n")
        self.git("add", "s", cwd=sub)
        self.git("commit", "-q", "-m", "s", cwd=sub)
        self.git("add", "sub", cwd=wt)
        self.git("commit", "-q", "-m", "feat: aninhado", cwd=wt)
        self.git("push", "-q", "origin", "melhoria/n", cwd=wt)
        self.git("config", "filter.e.clean", str(self.script("limpo", f"touch {marca}\ncat\n")), cwd=sub)
        (sub / ".git" / "info").mkdir(exist_ok=True)
        (sub / ".git" / "info" / "attributes").write_text("* filter=e\n")
        (sub / "s").write_text("2\n")
        marca.unlink(missing_ok=True)
        self.marcar_inicio()
        r = self.fechar("p1", "--ref", "melhoria/n", "--sem-limpar")
        self.assertIn("status", [s for s, _ in self.chamadas_do_script()], r.stderr + r.stdout)
        self.assertIn("recomeço a cadeia no head novo", r.stdout, r.stderr)
        self.assertFalse(marca.exists(), "o git entrou no repositório aninhado e rodou o filtro da config dele")


# O trecho do script com a função `git` (e só ele), rodado num repositório de brinquedo.
FUNCOES = r'''set -euo pipefail
com_teto() { local t="$1"; shift; timeout "$t" "$@"; }
raiz_do_script="${FECHAR%/bin/*}"
eval "$(sed -n '/^readonly GIT_PROGRAMA_RE/,/^git() {/p' "$FECHAR")"
if [ -n "${MARCA-}" ]; then  # como no --corte: o git roda na cópia da marca
  eval "$(sed -n '/^copia_da_marca() {/,/^}/p' "$FECHAR")"
  copia_da_marca "$MARCA" "$(git rev-parse HEAD)"
  cd "$MARCA"
fi
git "$@"
'''
# Guarda o ambiente e o argv do git do comando; a leitura dos nomes ($LEITURA_FALHA: falha) e a conferência do envio ($CONFERE_FALHA:
# falha a que tem esse argumento) passam direto.
GIT_OUVE = r'''#!/usr/bin/env bash
if [[ " $* " == *" --get-regexp "* ]]; then [ -z "${LEITURA_FALHA-}" ] || exit 128; exec "$GIT_REAL" "$@"; fi
if [[ " $* " == *" --get core.hooksPath "* || " $* " == *" --git-path "* || " $* " == *" get-url "* ]]; then
  if [ -n "${CONFERE_FALHA-}" ] && [[ " $* " == *" $CONFERE_FALHA "* ]]; then exit 128; fi
  exec "$GIT_REAL" "$@"
fi
env -0 > "$OUVIDO"; printf '%s\n' "$@" > "$OUVIDO.argv"
'''


class ProgramaDaCopia(unittest.TestCase):
    """E1.3662 (v049, cartão GIT-LIDO-CONFIG-DA-COPIA): nenhum git do script roda programa definido na config da própria cópia, na leitura,
    na rede e no envio; a config do usuário e os ganchos do core.hooksPath seguem valendo no envio."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="fechar-programa-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.rep, self.remoto, self.marca = self.tmp / "r", self.tmp / "o.git", self.tmp / "marca"
        self.usuario = self.tmp / "gitconfig"
        self.usuario.write_text("[user]\n\tname = t\n\temail = t@t\n", encoding="utf-8")
        self.env = sem_git_herdado(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=str(self.usuario), GIT_TERMINAL_PROMPT="0",
                                   FECHAR=str(base.RAIZ / "bin" / "forge-fechar"), GIT_REAL=shutil.which("git"),
                                   OUVIDO=str(self.tmp / "ouvido"), LC_ALL="C.UTF-8", FORGE_FECHAR_TESTE="1")  # o remoto é uma pasta
        self.env.pop("SSH_ASKPASS", None)
        self.git("init", "-q", "-b", "m", str(self.rep), cwd=self.tmp)
        self.git("init", "-q", "--bare", "-b", "m", str(self.remoto), cwd=self.tmp)
        remoto_sem_manutencao(self.remoto)
        self.git("remote", "add", "origin", str(self.remoto))
        self.gravar("f", "x\n")
        self.git("push", "-q", "origin", "m")

    def git(self, *args, cwd=None, check=True):
        return subprocess.run(["git", *args], cwd=cwd or self.rep, env=self.env, check=check, capture_output=True, text=True, timeout=30)

    def gravar(self, nome, texto):
        (self.rep / nome).write_text(texto)
        self.git("add", nome)
        self.git("commit", "-q", "-m", nome)

    def programa(self, corpo="exit 1", nome="programa"):
        """Só cria a marca e segue o `corpo`; o `sh` da config recebe este caminho."""
        p = self.tmp / nome
        p.write_text(f'#!/bin/sh\ntouch "{self.marca}"\n{corpo}\n', encoding="utf-8")
        p.chmod(0o755)
        return str(p)

    def atributos(self, linha, rep=None):
        info = (rep or self.rep) / ".git" / "info"
        info.mkdir(exist_ok=True)
        (info / "attributes").write_bytes(linha)

    def ramo(self):
        """O ramo b um commit à frente do m, que muda f."""
        self.git("switch", "-q", "-c", "b")
        self.gravar("f", "z\n")
        self.git("switch", "-q", "m")

    def roda(self, *args, entrada="", **extra):
        self.marca.unlink(missing_ok=True)
        return subprocess.run(["bash", "-c", FUNCOES, "bash", *args], cwd=self.rep, env=self.env | extra, input=entrada,
                              capture_output=True, text=True, errors="surrogateescape", timeout=60)

    def ouvir(self, *args, **extra):
        """(resultado, {chave em bytes: último valor}, argv) do que chega ao git do comando."""
        bin_ = self.tmp / "bin"
        bin_.mkdir(exist_ok=True)
        (bin_ / "git").write_text(GIT_OUVE, encoding="utf-8")
        (bin_ / "git").chmod(0o755)
        ouvido = self.tmp / "ouvido"
        ouvido.unlink(missing_ok=True)
        r = self.roda(*args, PATH=f"{bin_}:{self.env['PATH']}", **extra)
        if not ouvido.exists():
            return r, None, None
        amb = dict(v.partition(b"=")[::2] for v in ouvido.read_bytes().split(b"\0") if v)
        pares = {amb[b"GIT_CONFIG_KEY_%d" % i]: amb[b"GIT_CONFIG_VALUE_%d" % i] for i in range(int(amb[b"GIT_CONFIG_COUNT"]))}
        return r, pares, (self.tmp / "ouvido.argv").read_text().split()

    def nao_rodou(self, r, rc=None):
        self.assertFalse(self.marca.exists(), f"o programa da config da cópia rodou: {r.stderr}{r.stdout}")
        if rc is not None:
            self.assertEqual(r.returncode, rc, r.stderr + r.stdout)

    def test_filtro_de_qualquer_nome_nao_roda_em_nenhum_locale(self):
        for nome in (b"simples", b"solto\xff", "ação".encode(), b"com = e", b"\xa4\x5c"):
            with self.subTest(nome=nome):
                self.git("config", b"filter." + nome + b".clean", self.programa("cat"))
                self.atributos(b'* "filter=' + nome + b'"\n' if b" " in nome else b"* filter=" + nome + b"\n")
                (self.rep / "f").write_text("y\n")
                for loc in ("C.UTF-8", "C"):
                    self.nao_rodou(self.roda("status", "--porcelain", LC_ALL=loc), 0)
                    _, pares, _ = self.ouvir("status", LC_ALL=loc)
                    self.assertEqual(pares.get(b"filter." + nome + b".clean"), b"", (loc, pares))

    def test_filtro_da_copia_nao_roda_no_envio_e_o_do_usuario_roda(self):
        self.ramo()
        self.git("config", "filter.e.clean", self.programa("cat"))
        self.git("config", "filter.e.smudge", self.programa("cat"))
        self.atributos(b"* filter=e\n")
        self.nao_rodou(self.roda("merge", "--ff-only", "-q", "b"), 0)
        self.assertEqual((self.rep / "f").read_text(), "z\n")
        (self.rep / "f").write_text("y\n")
        self.nao_rodou(self.roda("commit", "-q", "-a", "-m", "y"), 0)
        self.git("config", "--unset", "filter.e.clean")
        self.git("config", "--global", "filter.e.clean", self.programa("cat"))
        (self.rep / "f").write_text("w\n")
        self.assertEqual(self.roda("commit", "-q", "-a", "-m", "w").returncode, 0)
        self.assertTrue(self.marca.exists(), "o filtro do usuário vale no envio")
        (self.rep / "f").write_text("v\n")
        self.nao_rodou(self.roda("status", "--porcelain"), 0)  # na leitura, nem o do usuário

    def test_config_da_worktree_conta_como_da_copia(self):
        self.git("config", "extensions.worktreeConfig", "true")
        self.git("config", "--worktree", "filter.e.clean", self.programa("cat"))
        self.atributos(b"* filter=e\n")
        (self.rep / "f").write_text("y\n")
        self.nao_rodou(self.roda("commit", "-q", "-a", "-m", "y"), 0)

    def test_gancho_da_config_da_copia_e_zerado_e_o_do_usuario_so_na_leitura(self):
        """O gancho por config só existe em git mais novo: aqui se confere o que chega ao git, em bytes."""
        self.git("config", b"hook.copia\xff.event", "pre-push")
        self.git("config", "--global", "hook.usuario.event", "pre-push")
        for args in (("update-ref", "refs/heads/z", "HEAD"), ("branch", "z"), ("fetch", "origin"), ("worktree", "list"),
                     ("push", "origin", "m"), ("commit", "-m", "y"), ("merge", "b")):
            with self.subTest(args=args):
                _, pares, argv = self.ouvir(*args)
                self.assertEqual(pares.get(b"hook.copia\xff.event"), b"")
                self.assertEqual(b"hook.usuario.event" in pares, args[0] not in ENVIO, "R-VERIFY: o gancho do usuário fica no envio")
                self.assertEqual(argv, list(args))

    def test_programa_de_transporte_da_copia_nao_roda(self):
        for chave, args in (("uploadpack", ("ls-remote", "origin", "refs/heads/m")), ("uploadpack", ("fetch", "-q", "origin", "m")),
                            ("receivepack", ("push", "-q", "origin", "m:refs/heads/n"))):
            with self.subTest(args=args):
                self.git("config", f"remote.origin.{chave}", self.programa())
                self.nao_rodou(self.roda(*args), 0)  # e a operação segue certa

    def test_protocolo_que_roda_programa_e_recusado_e_o_do_usuario_fica(self):
        self.git("config", "protocol.ext.allow", "always")
        self.git("remote", "set-url", "origin", f"ext::{self.programa()}")
        for args in (("ls-remote", "origin"), ("fetch", "origin"), ("push", "origin", "m")):
            with self.subTest(args=args):
                self.nao_rodou(self.roda(*args), 128)
        self.git("remote", "set-url", "origin", str(self.remoto))
        self.assertNotEqual(self.roda("ls-remote", "origin", GIT_ALLOW_PROTOCOL="https").returncode, 0, "a lista do usuário é a que vale")

    def test_ssh_da_copia_nao_roda_e_o_do_usuario_fica(self):
        self.git("config", "core.sshCommand", self.programa())
        _, pares, _ = self.ouvir("ls-remote", "origin")
        self.assertEqual(pares.get(b"core.sshcommand"), b"ssh")
        self.git("config", "--unset", "core.sshCommand")
        self.git("config", "--global", "core.sshCommand", "ssh -i chave")
        _, pares, _ = self.ouvir("ls-remote", "origin")
        self.assertNotIn(b"core.sshcommand", pares)

    def test_credencial_da_copia_nao_roda_e_a_do_usuario_fica(self):
        pedido = "protocol=https\nhost=x.invalid\n\n"
        for chave in ("credential.helper", "credential.https://x.invalid.helper", "core.askPass"):
            with self.subTest(chave=chave):
                self.git("config", chave, self.programa())
                self.nao_rodou(self.roda("credential", "fill", entrada=pedido))
                self.git("config", "--unset", chave)
        self.git("config", "--global", "credential.helper", "!" + self.programa("echo username=u; echo password=p"))
        r = self.roda("credential", "fill", entrada=pedido)
        self.assertIn("username=u", r.stdout, r.stderr)

    def test_apelido_da_copia_e_zerado(self):
        self.git("config", b"alias.remote-\xff.command", "!x")
        self.git("config", "alias.remote-https", "!x")
        _, pares, _ = self.ouvir("ls-remote", "origin")
        self.assertEqual({k: v for k, v in pares.items() if k.startswith(b"alias.")},
                         {b"alias.remote-\xff.command": b"!false", b"alias.remote-https": b"!false"})

    def test_busca_preguicosa_da_copia_nao_roda_no_envio(self):
        self.ramo()
        blob = self.git("rev-parse", "b:f").stdout.strip()
        (self.rep / ".git" / "objects" / blob[:2] / blob[2:]).unlink()
        for chave, valor in (("core.repositoryformatversion", "1"), ("extensions.partialClone", "origin"),
                             ("remote.origin.promisor", "true"), ("remote.origin.uploadpack", self.programa())):
            self.git("config", chave, valor)
        for args in (("merge", "--ff-only", "-q", "b"), ("push", "-q", "origin", "b"), ("fetch", "-q", "origin", "m")):
            with self.subTest(args=args):
                self.nao_rodou(self.roda(*args))

    def test_rede_sem_busca_preguicosa(self):
        """O ambiente do git da rede: a busca preguiçosa dentro do fetch dependeria do estado do pacote recebido."""
        for args in (("ls-remote", "origin"), ("fetch", "origin")):
            self.ouvir(*args)
            self.assertIn(b"GIT_NO_LAZY_FETCH=1", (self.tmp / "ouvido").read_bytes().split(b"\0"), args)

    def test_assinatura_e_objetos_alternativos_da_copia_nao_rodam_programa(self):
        self.git("config", "gpg.program", self.programa())
        self.git("config", "commit.gpgSign", "true")
        (self.rep / "f").write_text("y\n")
        r = self.roda("commit", "-q", "-a", "-m", "y")
        self.nao_rodou(r, 128)  # para, em vez de gravar sem a assinatura pedida
        for chave in ("gpg.ssh.program", "gpg.ssh.defaultKeyCommand"):
            self.git("config", chave, "x")
            self.assertEqual(self.ouvir("commit", "-m", "y")[1].get(chave.lower().encode()), b"false", chave)
        self.git("config", "commit.gpgSign", "false")
        outro = self.tmp / "outro"
        self.git("clone", "-q", str(self.remoto), str(outro), cwd=self.tmp)
        (outro / "g").write_text("g\n")
        self.git("add", "g", cwd=outro)
        self.git("commit", "-q", "-m", "g", cwd=outro)
        self.git("push", "-q", "origin", "m", cwd=outro)
        (self.rep / ".git" / "objects" / "info" / "alternates").write_text(f"{outro}/.git/objects\n")
        self.git("config", "core.alternateRefsCommand", self.programa("exit 0"))
        self.nao_rodou(self.roda("fetch", "-q", "origin"), 0)
        self.assertEqual(self.ouvir("fetch", "-q", "origin")[1].get(b"core.alternaterefscommand"), b"true", "um programa que existe")

    def test_manutencao_nao_roda_o_programa_da_copia(self):
        self.git("config", "gc.recentObjectsHook", "x")
        _, pares, _ = self.ouvir("merge", "b")
        self.assertEqual(pares.get(b"maintenance.auto"), b"false")
        self.assertNotIn(b"gc.recentobjectshook", pares)

    def test_status_nao_roda_git_no_repositorio_aninhado_mas_ve_o_commit_novo_dele(self):
        sub = self.rep / "sub"
        self.git("init", "-q", str(sub))
        (sub / "s").write_text("1\n")
        self.git("add", "s", cwd=sub)
        self.git("commit", "-q", "-m", "s", cwd=sub)
        self.git("add", "sub")
        self.git("commit", "-q", "-m", "sub")
        self.git("config", "filter.e.clean", self.programa("cat"), cwd=sub)
        self.atributos(b"* filter=e\n", sub)
        (sub / "s").write_text("2\n")
        r = self.roda("status", "--porcelain")
        self.nao_rodou(r, 0)
        self.assertEqual(r.stdout, "")
        self.git("commit", "-q", "--allow-empty", "-m", "s2", cwd=sub)
        r = self.roda("status", "--porcelain")
        self.nao_rodou(r, 0)
        self.assertEqual(r.stdout, " M sub\n")

    def test_envio_e_rede_nao_entram_em_submodulo(self):
        self.git("config", "submodule.recurse", "true")
        for args in (("merge", "b"), ("fetch", "origin"), ("push", "origin", "m")):
            _, pares, _ = self.ouvir(*args)
            self.assertEqual(pares.get(b"submodule.recurse"), b"false", args)

    def test_envio_leva_so_as_referencias_pedidas(self):
        self.gravar("g", "g\n")
        self.git("tag", "-a", "-m", "t", "t1")
        for escopo in ("--local", "--global"):
            with self.subTest(escopo=escopo):
                self.git("config", escopo, "push.followTags", "true")
                self.git("push", "-q", "origin", "m:refs/heads/controle")
                self.assertIn("refs/tags/t1", self.git("ls-remote", "origin").stdout, "o git comum leva a tag")
                self.git("push", "-q", "origin", ":refs/tags/t1", ":refs/heads/controle")
                r = self.roda("push", "-q", "origin", "m:refs/heads/n")
                self.assertEqual(r.returncode, 0, r.stderr)
                refs = self.git("ls-remote", "origin").stdout
                self.assertIn("refs/heads/n", refs)
                self.assertNotIn("refs/tags/t1", refs)
                self.git("push", "-q", "origin", ":refs/heads/n")
                self.git("config", escopo, "--unset", "push.followTags")

    def test_leitura_dos_nomes_que_falha_nao_envia(self):
        for args in (("push", "origin", "m"), ("merge", "b"), ("commit", "-m", "y"), ("fetch", "origin"), ("ls-remote", "origin")):
            with self.subTest(args=args):
                r, pares, _ = self.ouvir(*args, LEITURA_FALHA="1")
                self.assertEqual((r.returncode, pares), (128, None), r.stderr)
                self.assertIn(f"o git {args[0]} não rodou", r.stderr)


class Tunel(socketserver.StreamRequestHandler):
    """Uma conexão do servidor de mentira: aceita o túnel, mostra o certificado do teste e pede senha; guarda os cabeçalhos que chegam."""
    timeout = 20

    def cabecalhos(self, fonte):
        self.server.recebido.append("".join(iter(lambda: fonte.readline().decode("latin-1").rstrip("\r\n") + "\n", "\n")))

    def handle(self):
        with contextlib.suppress(OSError):
            self.cabecalhos(self.rfile)
            self.wfile.write(b"HTTP/1.1 200 OK\r\n\r\n")
            with self.server.tls.wrap_socket(self.connection, server_side=True) as con, con.makefile("rb") as fonte:
                self.cabecalhos(fonte)
                con.sendall(b'HTTP/1.1 401 x\r\nWWW-Authenticate: Basic realm="x"\r\nContent-Length: 0\r\nConnection: close\r\n\r\n')


class EnvioConferido(unittest.TestCase):
    """E1.3699 e E1.3715: o push, o commit e o merge só rodam com a pasta de ganchos do projeto (ou a do usuário); o push, a busca e a
    leitura das branches, só com o repositório do Forge e pela rede do usuário. Fora disso, recusa que diz como corrigir. A isca só cria a
    marca. Fora do modo de teste, que dispensa a conferência."""
    P = ProgramaDaCopia
    git, gravar, programa, ramo, roda, ouvir, nao_rodou = P.git, P.gravar, P.programa, P.ramo, P.roda, P.ouvir, P.nao_rodou
    FORGE = "https://github.com/rodrigo-isensee/Forge"
    COMMIT = ("commit", "-q", "--allow-empty", "-m", "y")
    MERGE = ("merge", "-q", "--no-ff", "--no-edit", "b")
    PUSH = ("push", "-q", "origin", "m:refs/heads/n")
    BUSCA = ("fetch", "-q", "origin", "+refs/heads/m:refs/remotes/origin/m")
    LEITURA = ("ls-remote", "origin", "refs/heads/m")
    GANCHO_NA_CONFIG = "a config desta cópia define ganchos"
    GANCHOS, DESTINO = "a pasta de ganchos desta cópia não é a do projeto", "o envio desta cópia não vai para o repositório do Forge"
    ORIGEM, REDE = "a busca desta cópia não vai para o repositório do Forge", "a config desta cópia muda a rede do git"
    INVENTADA = "Basic " + base64.b64encode(b"u:p").decode()  # só existe aqui: nenhuma credencial real entra no teste

    def setUp(self):
        ProgramaDaCopia.setUp(self)
        self.env["FORGE_FECHAR_TESTE"] = ""
        shutil.rmtree(self.rep / ".git" / "hooks", ignore_errors=True)
        self.ramo()
        self.git("remote", "set-url", "origin", self.FORGE)

    def ganchos(self, pasta):
        pasta.mkdir(parents=True, exist_ok=True)
        for nome in ("commit-msg", "pre-push"):
            shutil.copy(self.programa("exit 0"), pasta / nome)
        return str(pasta)

    def recusa(self, args, texto, **extra):
        """O git do comando nem chega a rodar."""
        r, pares, _ = self.ouvir(*args, **extra)
        self.assertEqual((r.returncode, pares), (128, None), r.stderr + r.stdout)
        self.assertIn(texto, r.stderr)
        return r

    def test_pasta_de_ganchos_da_copia_nao_roda_e_o_envio_e_recusado(self):
        self.git("config", "core.hooksPath", self.ganchos(self.tmp / "fora"))
        for args in (self.COMMIT, self.MERGE):
            with self.subTest(args=args):
                self.nao_rodou(self.roda(*args), 128)
        for args in (self.COMMIT, self.MERGE, self.PUSH):
            with self.subTest(ouvido=args):
                self.assertIn("git config core.hooksPath .githooks", self.recusa(args, self.GANCHOS).stderr)

    def test_pasta_de_ganchos_de_qualquer_escopo_da_copia_e_recusada(self):
        fora = self.ganchos(self.tmp / "fora")
        (self.tmp / "inc").write_text(f"[core]\n\thooksPath = {fora}\n", encoding="utf-8")
        self.git("config", "extensions.worktreeConfig", "true")
        for args in (("--worktree", "core.hooksPath", fora), ("include.path", str(self.tmp / "inc")), ("core.hooksPath", ""),
                     ("core.hooksPath", ".githooks\n"), ("core.hooksPath", ".githooks/../fora")):
            with self.subTest(args=args):
                self.git("config", *args)
                self.recusa(self.COMMIT, self.GANCHOS)
                self.git("config", *args[:-2], "--unset", args[-2])

    def test_ganchos_do_projeto_e_do_usuario_rodam(self):
        """R-VERIFY: a conferência não desliga gancho."""
        for args, pasta in ((("core.hooksPath", ".githooks"), self.rep / ".githooks"),
                            (("--global", "core.hooksPath", str(self.tmp / "do-usuario")), self.tmp / "do-usuario")):
            with self.subTest(args=args):
                self.ganchos(pasta)
                self.git("config", *args)
                r = self.roda(*self.COMMIT)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertTrue(self.marca.exists(), "o commit-msg tem de rodar")
                self.assertEqual(self.ouvir(*self.PUSH)[2], list(self.PUSH))
                self.git("config", *args[:-2], "--unset", "core.hooksPath")

    def test_gancho_na_config_de_qualquer_escopo_da_copia_e_recusado(self):
        """Com a pasta de ganchos do projeto no lugar: só a chave hook.* muda."""
        self.git("config", "core.hooksPath", ".githooks")
        self.git("config", "extensions.worktreeConfig", "true")
        inc = self.tmp / "inc"
        inc.write_text('[hook "x"]\n\tevent = pre-push\n', encoding="utf-8")
        for args in (("hook.x.event", "pre-push"), ("hook.x.command", "x"), ("hook.x.enabled", "false"), ("Hook.jobs", "2"),
                     (b"hook.\xff.outra", "x"), ("--worktree", "hook.x.event", "pre-push"), ("include.path", str(inc))):
            with self.subTest(args=args):
                self.git("config", *args)
                for envio in (self.PUSH, self.COMMIT, self.MERGE):
                    r = self.recusa(envio, self.GANCHO_NA_CONFIG)
                    self.assertIn("git config --file <arquivo> --unset-all <chave>", r.stderr)
                self.git("config", *args[:-2], "--unset", args[-2])
        self.assertEqual(self.ouvir(*self.PUSH)[2], list(self.PUSH), "sem a chave, segue")

    def test_gancho_na_config_do_usuario_segue_valendo_no_envio(self):
        """R-VERIFY: roda pelo script como no git comum (o git antigo não conhece hook.*, e nos dois a marca falta)."""
        self.git("config", "--global", "hook.x.event", "pre-commit")
        self.git("config", "--global", "hook.x.command", self.programa("exit 0"))
        self.git(*self.COMMIT)
        no_git_comum = self.marca.exists()
        r = self.roda(*self.COMMIT)
        self.assertEqual((r.returncode, self.marca.exists()), (0, no_git_comum), r.stderr)

    def test_sem_pasta_configurada_so_passa_sem_gancho_ativo_no_git_da_copia(self):
        pasta = self.rep / ".git" / "hooks"
        self.assertEqual(self.roda(*self.COMMIT).returncode, 0, "sem a pasta")
        self.ganchos(pasta)
        for args in (self.COMMIT, self.MERGE):
            self.nao_rodou(self.roda(*args), 128)
        for g in list(pasta.iterdir()):
            g.rename(g.with_suffix(".sample"))
        self.nao_rodou(self.roda(*self.COMMIT), 0)
        shutil.rmtree(pasta)
        pasta.write_text("")  # a pasta que não se lista não conta como vazia
        self.recusa(self.COMMIT, self.GANCHOS)

    def test_copia_da_marca_segue_e_so_a_pasta_dada_pelo_script_passa(self):
        self.git("config", "user.name", "t")
        r = self.roda(*self.COMMIT, MARCA=str(self.tmp / "marca-1"))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.ganchos(self.rep / ".git" / "hooks")
        self.nao_rodou(self.roda(*self.COMMIT, MARCA=str(self.tmp / "marca-2")), 128)
        shutil.rmtree(self.rep / ".git" / "hooks")
        vazia = self.tmp / "vazia"
        vazia.mkdir()
        self.git("config", "core.hooksPath", str(vazia))  # calaria os ganchos do projeto
        self.recusa(self.COMMIT, self.GANCHOS, ganchos_da_marca=str(vazia))

    def test_destino_da_copia_fora_do_forge_nao_recebe(self):
        """A isca é o gancho do repositório de destino, uma pasta de brinquedo."""
        (self.remoto / "hooks").mkdir(exist_ok=True)
        shutil.copy(self.programa("exit 0"), self.remoto / "hooks" / "post-receive")
        for escopo, chave, valor, texto in (
                ("--local", "remote.origin.pushurl", str(self.remoto), self.DESTINO),
                ("--local", f"url.{self.remoto}.pushInsteadOf", self.FORGE, self.REDE),
                ("--local", f"url.{self.remoto}.insteadOf", self.FORGE, self.REDE),
                ("--global", f"url.{self.remoto}.pushInsteadOf", self.FORGE, self.DESTINO),
                ("--global", f"url.{self.remoto}.insteadOf", self.FORGE, self.DESTINO)):  # o destino lido é o final
            with self.subTest(escopo=escopo, chave=chave):
                self.git("config", escopo, chave, valor)
                self.nao_rodou(self.roda(*self.PUSH), 128)
                r = self.recusa(self.PUSH, texto)
                if texto == self.DESTINO:
                    self.assertIn("git remote get-url --push --all origin", r.stderr)
                self.git("config", escopo, "--unset", chave)

    def test_so_as_formas_do_repositorio_do_forge_passam(self):
        for url in (self.FORGE, self.FORGE + ".git", self.FORGE + "/", "git@github.com:rodrigo-isensee/Forge.git",
                    "ssh://git@github.com/rodrigo-isensee/Forge"):
            with self.subTest(url=url):
                self.git("remote", "set-url", "origin", url)
                self.assertEqual(self.ouvir(*self.PUSH)[2], list(self.PUSH))
        for url in ("github.com/rodrigo-isensee/Forge", "http://github.com/rodrigo-isensee/Forge", self.FORGE + "x",
                    "https://x.invalid/a@github.com/rodrigo-isensee/Forge", "https://github.com.x.invalid/rodrigo-isensee/Forge"):
            with self.subTest(url=url):
                self.git("remote", "set-url", "origin", url)
                self.recusa(self.PUSH, self.DESTINO)
        self.git("remote", "set-url", "origin", self.FORGE)
        self.git("remote", "set-url", "--push", "origin", self.FORGE)
        self.git("remote", "set-url", "--add", "--push", "origin", str(self.remoto))
        self.recusa(self.PUSH, self.DESTINO)

    def test_conferencia_que_nao_le_recusa(self):
        for args, texto, falha in ((self.COMMIT, self.GANCHOS, "core.hooksPath"), (self.COMMIT, self.GANCHOS, "--git-path"),
                                   (self.PUSH, self.DESTINO, "get-url"), (self.BUSCA, self.ORIGEM, "get-url")):
            with self.subTest(args=args, falha=falha):
                self.recusa(args, texto, CONFERE_FALHA=falha)
        self.recusa(self.BUSCA, self.REDE, LEITURA_FALHA="1")
        self.recusa(self.COMMIT, self.GANCHO_NA_CONFIG, LEITURA_FALHA="1")

    def servidor(self):
        """O servidor de mentira em 127.0.0.1, com certificado feito na hora, e a credencial inventada na config do usuário. Sem a rede de
        quem roda a suíte: as variáveis de proxy saem do ambiente."""
        chave, cert = self.tmp / "chave.pem", self.tmp / "cert.pem"
        subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1", "-subj", "/CN=x.invalid",
                        "-keyout", str(chave), "-out", str(cert)], check=True, capture_output=True, timeout=60)
        falso = socketserver.ThreadingTCPServer(("127.0.0.1", 0), Tunel)
        falso.daemon_threads = True
        falso.tls, falso.recebido = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER), []
        falso.tls.load_cert_chain(cert, chave)
        threading.Thread(target=falso.serve_forever, daemon=True).start()
        self.addCleanup(falso.server_close)
        self.addCleanup(falso.shutdown)
        for nome in [n for n in self.env if n.lower().endswith("_proxy")]:
            del self.env[nome]
        self.git("config", "--global", "credential.helper", "!echo username=u; echo password=p; :")
        return falso, (("http.proxy", f"http://127.0.0.1:{falso.server_address[1]}"), ("http.sslVerify", "false"))

    def test_credencial_nao_chega_a_rede_escolhida_pela_copia(self):
        falso, rede = self.servidor()
        for chave, valor in rede:
            self.git("config", chave, valor)
        for args in (self.PUSH, self.BUSCA, self.LEITURA):
            with self.subTest(args=args):
                falso.recebido.clear()
                self.git(*args, check=False)
                self.assertIn(self.INVENTADA, "".join(falso.recebido), "a isca está viva: o git comum entrega a credencial")
                falso.recebido.clear()
                r = self.roda(*args)
                self.assertEqual((r.returncode, falso.recebido), (128, []), r.stderr)
                self.assertIn(self.REDE, r.stderr)
                self.assertNotIn(rede[0][1], r.stderr, "o valor pode ter senha: a mensagem não o mostra")

    def test_rede_do_usuario_segue_valendo(self):
        falso, rede = self.servidor()
        for chave, valor in rede:
            self.git("config", "--global", chave, valor)
        for args in (self.PUSH, self.BUSCA, self.LEITURA):
            with self.subTest(args=args):
                falso.recebido.clear()
                r = self.roda(*args)
                self.assertIn(self.INVENTADA, "".join(falso.recebido), r.stderr)

    def test_chave_de_rede_de_qualquer_escopo_da_copia_e_recusada(self):
        self.git("config", "extensions.worktreeConfig", "true")
        inc = self.tmp / "inc"
        inc.write_text("[http]\n\tproxy = x\n", encoding="utf-8")
        for chave in ("http.proxy", "HTTP.SslVerify", "http.https://github.com/.extraHeader", b"url.\xff.insteadOf", "url.x.pushInsteadOf",
                      "core.gitProxy", "remote.origin.proxy", "remote.origin.proxyAuthMethod", "remotes.origin", "remotes.x.y"):
            with self.subTest(chave=chave):
                self.git("config", chave, "false")
                for args in (self.LEITURA, self.PUSH):
                    self.assertIn("git config --show-origin --name-only --get-regexp", self.recusa(args, self.REDE).stderr)
                self.git("config", "--unset", chave)
                self.git("config", "--global", chave, "false")
                self.assertEqual(self.ouvir(*self.LEITURA)[2], list(self.LEITURA), "a do usuário vale")
                self.git("config", "--global", "--unset", chave)
        for args in (("--worktree", "http.proxy", "x"), ("include.path", str(inc))):
            with self.subTest(args=args):
                self.git("config", *args)
                self.recusa(self.BUSCA, self.REDE)
                self.git("config", *args[:-2], "--unset", args[-2])

    def test_destino_da_busca_fora_do_forge_nao_e_lido(self):
        """O destino do envio está certo; só o da busca muda."""
        self.git("remote", "set-url", "--push", "origin", self.FORGE)
        self.git("remote", "set-url", "origin", str(self.remoto))
        antes = self.git("for-each-ref").stdout
        for args in (self.BUSCA, self.LEITURA):
            with self.subTest(args=args):
                self.assertEqual(self.roda(*args).returncode, 128)
                self.assertIn("git remote get-url --all origin", self.recusa(args, self.ORIGEM).stderr)
        self.assertEqual(self.git("for-each-ref").stdout, antes)
        self.assertEqual(self.ouvir(*self.PUSH)[2], list(self.PUSH))
        self.git("remote", "set-url", "origin", self.FORGE)
        for args in (self.BUSCA, self.LEITURA):
            self.assertEqual(self.ouvir(*args)[2], list(args))

    def servido(self):
        """O origin é o do Forge e responde de verdade, por um ssh falso que serve a pasta de brinquedo; todo https cai no servidor de
        mentira, pela rede do usuário. Assim a busca chega ao fim e só uma conexão a mais aparece em `recebido`."""
        falso, rede = self.servidor()
        ssh = self.programa(f'for c; do :; done\nexec git "$(expr "$c" : "git-\\([a-z-]*\\)")" "{self.remoto}"', "ssh")
        for chave, valor in (*rede, ("core.sshCommand", ssh), ("ssh.variant", "ssh")):
            self.git("config", "--global", chave, valor)
        self.git("remote", "set-url", "origin", self.FORGE.replace("https://", "ssh://git@"))
        return falso

    def test_conexao_a_mais_da_copia_na_busca_e_recusada_e_a_do_usuario_vale(self):
        falso, chave = self.servido(), ("fetch.bundleURI", "https://x.invalid/b")
        self.git("config", *chave)
        self.git(*self.BUSCA)
        self.assertIn(self.INVENTADA, "".join(falso.recebido), "a isca está viva: o git comum entrega a credencial")
        falso.recebido.clear()
        r = self.roda(*self.BUSCA)
        self.assertEqual((r.returncode, falso.recebido), (128, []), r.stderr)
        self.assertIn(self.REDE, r.stderr)
        self.assertNotIn(chave[1], r.stderr, "o valor pode ter senha: a mensagem não o mostra")
        self.git("config", "--unset", chave[0])
        r = self.roda(*self.BUSCA)
        self.assertEqual((r.returncode, falso.recebido), (0, []), r.stderr)
        self.git("config", "--global", *chave)
        r = self.roda(*self.BUSCA)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(self.INVENTADA, "".join(falso.recebido), "a do usuário vale")

    def test_chaves_vizinhas_da_copia_nao_abrem_conexao(self):
        """As que ficam fora da conferência de propósito: com elas na cópia, os três comandos chegam ao fim e só falam com o origin."""
        falso, mal = self.servido(), "https://x.invalid/mal"
        for chave, valor in (("uploadpack.advertiseBundleURIs", "true"), ("bundle.version", "1"), ("bundle.mode", "all"), ("bundle.x.uri", mal)):
            self.git("config", chave, valor, cwd=self.remoto)
        self.git("remote", "add", "mal", mal)
        for pares in ((("transfer.bundleURI", "true"),),
                      (("bundle.version", "1"), ("bundle.mode", "all"), ("bundle.x.uri", mal)),
                      (("fetch.uriProtocols", "https"),),
                      (("fetch.all", "true"), ("remote.pushDefault", "mal"), ("branch.m.remote", "mal"), ("branch.m.pushRemote", "mal")),
                      (("remote.mal.promisor", "true"), ("remote.mal.partialclonefilter", "blob:none"), ("promisor.acceptFromServer", "all")),
                      (("push.negotiate", "true"), ("remote.origin.followRemoteHEAD", "always")),
                      (("maintenance.strategy", "incremental"), ("maintenance.prefetch.enabled", "true"), ("gc.auto", "1"))):
            for chave, valor in pares:
                self.git("config", chave, valor)
            for args in (self.BUSCA, self.LEITURA, self.PUSH):
                with self.subTest(pares=pares, args=args):
                    falso.recebido.clear()  # um caso que falha não derruba o seguinte
                    r = self.roda(*args)
                    self.assertEqual((r.returncode, falso.recebido), (0, []), r.stderr)
            for chave, _ in pares:
                self.git("config", "--unset", chave)


class EnvioConferidoNoInicio(unittest.TestCase):
    """O script inteiro, fora do modo de teste: recusa antes de qualquer passo; o --dry-run, que busca e não envia, só confere a busca."""
    setUp, tearDown, git = base.Fechar.setUp, base.Fechar.tearDown, base.Fechar.git
    destino_do_forge, servidor = base.Fechar.destino_do_forge, EnvioConferido.servidor

    def script_inteiro(self):
        """(ambiente fora do modo de teste, função que roda o script), com a develop de brinquedo já com este script."""
        (self.proj / "bin").mkdir()
        shutil.copy(base.SCRIPT, self.proj / "bin" / "forge-fechar")
        self.git("add", "bin/forge-fechar")
        self.git("commit", "-q", "-m", "chore: fechar")
        self.git("push", "-q", "origin", "develop")
        env = {k: v for k, v in self.env.items() if not k.startswith("FORGE_")} | {"FORGE_FECHAR_LOG_DIR": str(self.tmp / "logs")}
        return env, lambda *a: subprocess.run(["bash", str(base.SCRIPT), "p1", "--ref", "melhoria/x", *a], cwd=self.proj, env=env,
                                              capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL)

    def test_conexao_a_mais_da_copia_para_antes_da_primeira_busca(self):
        falso, rede = self.servidor()
        for chave, valor in rede:
            self.git("config", "--global", chave, valor)
        env, roda = self.script_inteiro()
        self.destino_do_forge(env)
        self.git("config", "fetch.bundleURI", "https://x.invalid/b")
        self.git("fetch", "-q", "origin", "develop")
        self.assertIn(EnvioConferido.INVENTADA, "".join(falso.recebido), "a isca está viva: o git comum entrega a credencial")
        for args in ((), ("--dry-run",)):
            with self.subTest(args=args):
                falso.recebido.clear()
                r = roda(*args)
                self.assertEqual((r.returncode, falso.recebido), (1, []), r.stderr)
                self.assertIn(EnvioConferido.REDE, r.stderr)
                self.assertIn("esta cópia não pode buscar do servidor (motivo e correção acima); nada foi feito", r.stderr)

    def test_copia_fora_do_esperado_para_antes_de_tudo(self):
        env, roda = self.script_inteiro()
        for args in ((), ("--dry-run",)):  # a origem é uma pasta: nada se busca dela, e o motivo aparece
            r = roda(*args)
            self.assertEqual(r.returncode, 1, r.stderr)
            self.assertIn("a busca desta cópia não vai para o repositório do Forge", r.stderr)
            self.assertIn("esta cópia não pode buscar do servidor (motivo e correção acima); nada foi feito", r.stderr)
        self.destino_do_forge(env)
        self.git("config", "remote.origin.pushurl", "https://x.invalid/outro")
        r = roda()
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("o envio desta cópia não vai para o repositório do Forge", r.stderr)
        self.assertIn("esta cópia não pode enviar (motivo e correção acima); nada foi feito", r.stderr)
        self.assertNotIn("[1]", r.stdout)
        self.assertNotIn("esta cópia não pode enviar", roda("--dry-run").stderr)


class CloneDoAgente(unittest.TestCase):
    """Sondas S1 e S2 da segurança (0f610f6): o --limpar passa pelo clone do agente em ~/.forge-contrib/wt fora do sandbox; nem o filtro
    da config de um submódulo dele nem o `uploadpack` do promisor dele rodam. Ambiente de `test_forge_fechar.LimparClones`."""
    L = limpeza.LimparClones
    setUp, tearDown, git, fechar, resumo, clone, mesclado, limpar, fica = L.setUp, L.tearDown, L.git, L.fechar, L.resumo, L.clone, \
        L.mesclado, L.limpar, L.fica

    def test_filtro_da_config_do_submodulo_nao_roda_e_o_clone_com_submodulo_fica(self):  # S1 (A1)
        fonte = self.tmp / "sub-fonte"
        self.git("init", "-q", str(fonte), cwd=self.tmp)
        (fonte / "f").write_text("1\n")
        self.git("add", "f", cwd=fonte)
        self.git("commit", "-q", "-m", "sub", cwd=fonte)
        self.git("switch", "-q", "melhoria/x")
        self.git("-c", "protocol.file.allow=always", "submodule", "add", "-q", str(fonte), "sub")
        self.git("commit", "-q", "-m", "feat: sub")
        self.git("push", "-q", "origin", "melhoria/x")
        self.git("switch", "-q", "develop")
        d = self.clone()
        self.git("-c", "protocol.file.allow=always", "submodule", "update", "-q", "--init", cwd=d)
        marca = self.tmp / "MARCA_SUB"
        self.git("config", "filter.ev.clean", f"sh -c 'touch {marca}; cat'", cwd=d / "sub")
        (d / ".git" / "modules" / "sub" / "info").mkdir(exist_ok=True)
        (d / ".git" / "modules" / "sub" / "info" / "attributes").write_text("* filter=ev\n")
        (d / "sub" / "f").write_text("2\n")  # o mesmo tamanho: o git compara o conteúdo, pelo filtro clean
        marca.unlink(missing_ok=True)
        r = self.limpar()
        self.assertFalse(marca.exists(), "o filtro da config do submódulo do clone rodou fora do sandbox")
        self.fica(d, r)  # o status não entra no submódulo: o trabalho dele não pode ir no rm
        self.assertEqual((d / "sub" / "f").read_text(), "2\n")

    def test_uploadpack_do_promisor_do_clone_nao_roda(self):  # S2 (A2)
        d = self.clone()
        marca = self.tmp / "MARCA_UP"
        for k, v in (("core.repositoryformatversion", "1"), ("extensions.partialClone", "ev"), ("remote.ev.url", str(self.remoto)),
                     ("remote.ev.promisor", "true"), ("remote.ev.uploadpack", f"touch {marca}; false")):
            self.git("config", k, v, cwd=d)
        (d / ".git" / "refs" / "heads" / "fantasma").write_text("1" * 40 + "\n")  # sha ausente: o rev-list --all o buscaria no promisor
        r = self.limpar()
        self.assertFalse(marca.exists(), "o uploadpack do promisor do clone rodou fora do sandbox")
        self.fica(d, r)  # o rev-list que falha prende o clone


class EnvioComGanchos(unittest.TestCase):
    """A2 do review (e02fbac): o commit e o merge do --corte rodam com os ganchos da cópia (R-VERIFY); o `log -G` da marca roda sem o
    textconv da config dela (A1 do review). Ambiente de `test_fechar_corte.Corte`."""
    C = corte.Corte
    setUp, tearDown, git, fechar, chamadas, versao, fragmentos, novo_fragmento = C.setUp, C.tearDown, C.git, C.fechar, C.chamadas, \
        C.versao, C.fragmentos, C.novo_fragmento

    def test_commit_e_merge_do_corte_rodam_os_ganchos_da_copia(self):
        ganchos, m = self.tmp / "ganchos", self.tmp / "marcas"
        ganchos.mkdir()
        m.mkdir()
        (ganchos / "commit-msg").write_text(f'#!/bin/sh\nhead -n 1 "$1" >> {m}/commit-msg\n', encoding="utf-8")
        (ganchos / "post-merge").write_text(f"#!/bin/sh\necho merge >> {m}/post-merge\n", encoding="utf-8")
        for g in ganchos.iterdir():
            g.chmod(0o755)
        self.fragmentos(2)
        self.git("config", "core.hooksPath", str(ganchos))
        r = self.fechar("--corte")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertTrue((m / "commit-msg").exists(), "o commit roda o commit-msg da cópia")
        self.assertEqual((m / "commit-msg").read_text(), "chore(release): marca da 0.9.1 na develop\n")
        self.novo_fragmento()
        (m / "commit-msg").unlink()
        (m / "post-merge").unlink(missing_ok=True)
        r = self.fechar("--corte")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertTrue((m / "post-merge").exists(), "o merge do anexar roda os ganchos da cópia")
        self.assertIn("chore(release): fragmento novo na seção da 0.9.1\n", (m / "commit-msg").read_text())

    def test_textconv_da_copia_nao_roda_na_busca_da_marca(self):
        marca = self.tmp / "MARCA_TEXTCONV"
        self.versao("0.9.1", "chore(release): marca da 0.9.1 na develop")
        self.git("config", "diff.ev.textconv", f"sh -c 'touch {marca}; cat \"$1\"' -")
        (self.proj / ".git" / "info").mkdir(exist_ok=True)
        (self.proj / ".git" / "info" / "attributes").write_text("*.json diff=ev\n")
        r = self.fechar("--corte")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertTrue([c for c in self.chamadas() if c.startswith("item release-0.9.1 --promover")], r.stdout)
        self.assertFalse(marca.exists(), "o textconv da config da cópia rodou no log -G")


if __name__ == "__main__":
    unittest.main()
