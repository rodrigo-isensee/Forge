"""SEG-GIT-FORA-DO-SANDBOX (v048 E14.1001): todo `git` do `bin/forge-fechar` passa pela função `git` do script. Leitura e plumbing
rodam sem fsmonitor, sem ganchos e sem filtros nem drivers de merge da config da cópia; o envio (push, commit, merge) roda só sem
fsmonitor e com os ganchos ATIVOS (o pre-push roda, R-VERIFY). O `com_teto git ...` (push --delete, ls-remote) leva a mesma config.

Reaproveita o ambiente de `test_fechar.Fechar` (repositório temporário, `gh` e `forge-check` falsos) sem herdar os testes dele.
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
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
        """O push --delete da limpeza (com_teto) roda o pre-push da cópia; o branch -D e o forge-copia limpar (que tira a worktree)
        não rodam gancho nem o fsmonitor da cópia."""
        ganchos = self.tmp / "ganchos"
        ganchos.mkdir()
        m = self.marcas
        (ganchos / "pre-push").write_text(f'#!/bin/sh\necho "pre-push $*" >> {m}/pre-push\ncat >/dev/null\n', encoding="utf-8")
        (ganchos / "reference-transaction").write_text(f'#!/bin/sh\ncat >> {m}/refs\n', encoding="utf-8")
        for g in ganchos.iterdir():
            g.chmod(0o755)
        wt = self.tmp / ".forge-contrib" / "wt" / "wt-x"  # WORKTREE-REMOVE-LIMPAR-E-FECHAR: a pasta das cópias do forge-copia
        wt.parent.mkdir(parents=True)
        self.git("worktree", "add", "-q", str(wt), "melhoria/x")
        self.git("config", "core.hooksPath", str(ganchos))
        self.git("config", "core.fsmonitor", str(self.script("fsmonitor", f"touch {m}/fsmonitor\nexit 1\n")))
        (m / "refs").unlink(missing_ok=True)
        self.marcar_inicio()
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("origin", (m / "pre-push").read_text(), "o pre-push tem de rodar no envio (R-VERIFY)")
        self.assertNotIn("refs/heads/melhoria/x", (m / "refs").read_text() if (m / "refs").exists() else "",
                         "o branch -D não roda o reference-transaction da cópia")
        self.assertFalse((m / "fsmonitor").exists(), "nenhum git do script roda o fsmonitor da cópia")
        self.assertFalse(wt.exists())
        chamadas = self.chamadas_do_script()
        subs = {s for s, _ in chamadas}
        self.assertTrue({"push", "ls-remote", "branch", "worktree"} <= subs, subs)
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
        for loc in ("en_US.UTF-8", "C"):
            with self.subTest(locale=loc):
                r = self.fechar("p1", "--ref", "melhoria/x", GIT_CONFIG_COUNT="\u0663", LANG=loc, LC_ALL=loc)
                self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
                self.assertIn("GIT_CONFIG_COUNT do ambiente fora da forma", r.stderr)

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
