"""ENTREGA-RECONHECE-PARECER-DE-RELEASE (v048 E14.1080; juntas PARECER-CONFERIDO-SQUASH e CORTE-PARECER-PRE-SQUASH): o head de um
PR mesclado por squash só fica no origin em refs/pull/<n>/head. Antes do passo 1 (e do P2 do --promover), o forge-fechar busca por
leitura os refs/pull/<n>/head cujo sha é o `commit:` de um parecer do pedido na árvore conferida ou um `parecer conferido` do
`## Histórico`; leitura ou busca que falha avisa e segue pelo sha40.

Reaproveita o ambiente de `test_fechar` (repositório temporário, `gh`, `git` e `forge-check` falsos) e o do `--promover` de
`test_fechar_lote`, sem herdar os testes deles.
"""
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar as base  # noqa: E402  (o módulo, não a classe: a classe seria coletada de novo aqui)
import test_fechar_lote as lote  # noqa: E402

# anota cada fetch e ls-remote; FALHA_PULL_LSREMOTE e FALHA_PULL_FETCH fazem falhar a leitura e a busca dos refs/pull
EMBRULHO = r'''#!/usr/bin/env bash
case "$1" in fetch|ls-remote) echo "$*" >> "$FETCHES" ;; esac
[ "$1" = ls-remote ] && [[ "$*" == *refs/pull/* ]] && [ -n "${FALHA_PULL_LSREMOTE:-}" ] && exit 2
[ "$1" = fetch ] && [[ "$*" == *refs/pull/* ]] && [ -n "${FALHA_PULL_FETCH:-}" ] && exit 128
exec "$GIT_DE_BAIXO" "$@"
'''


class Comum:
    def preparar(self):
        self.fora = self.tmp / "fora"
        self.git("clone", "-q", str(self.remoto), str(self.fora), cwd=self.tmp)
        embrulho = self.tmp / "bin2"
        embrulho.mkdir()
        (embrulho / "git").write_text(EMBRULHO, encoding="utf-8")
        (embrulho / "git").chmod(0o755)
        self.fetches = self.tmp / "fetches"
        self.fetches.write_text("")
        self.extra = dict(FETCHES=str(self.fetches), GIT_DE_BAIXO=str(self.tmp / "bin" / "git"),
                          PATH=f"{embrulho}:{self.env['PATH']}")

    def so_no_pr(self, n):
        """Commit que o origin guarda só em refs/pull/<n>/head (a branch do PR mesclado por squash já foi apagada)."""
        self.git("-C", str(self.fora), "commit", "-q", "--allow-empty", "-m", f"docs: head do PR {n}")
        self.git("-C", str(self.fora), "push", "-q", "origin", f"HEAD:refs/pull/{n}/head")
        return self.git("-C", str(self.fora), "rev-parse", "HEAD")

    def le(self, sha):
        return base.subprocess.run(["git", "cat-file", "-e", f"{sha}^{{commit}}"], cwd=self.proj, env=self.env,
                              stderr=base.subprocess.DEVNULL).returncode == 0

    def buscas(self):
        return self.fetches.read_text().splitlines()


def parecer(commit, frontmatter=True):
    corpo = f"tipo: review\ncommit: {commit}\nparecer: aprovado\n"
    return f"---\n{corpo}---\n\n# Parecer\n" if frontmatter else f"# Parecer\n\n{corpo}"


class FecharPareceresRelease(Comum, base.AmbienteFechar, unittest.TestCase):
    fechar = base.Fechar.fechar

    def setUp(self):
        base.AmbienteFechar.setUp(self)
        self.preparar()

    def na_branch(self, arquivos):
        self.git("switch", "-q", "melhoria/x")
        for caminho, texto in arquivos.items():
            (self.proj / caminho).parent.mkdir(parents=True, exist_ok=True)
            (self.proj / caminho).write_text(texto, encoding="utf-8")
            self.git("add", caminho)
        self.git("commit", "-q", "-m", "docs: pareceres")
        self.git("push", "-q", "origin", "melhoria/x")
        self.git("switch", "-q", "develop")

    def test_commit_do_parecer_vem_do_refs_pull_sem_ref_nova(self):
        s, t = self.so_no_pr(5), self.so_no_pr(6)
        self.na_branch({"docs/qa/p1.md": parecer(s), "docs/security/p1.md": parecer(t)})  # sem docs/reviews/p1.md
        self.assertFalse(self.le(s) or self.le(t))
        r = self.fechar("p1", "--ref", "melhoria/x", **self.extra)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertTrue(self.le(s) and self.le(t), r.stderr)
        self.assertTrue(any("refs/pull/5/head" in c and "refs/pull/6/head" in c for c in self.buscas() if c.startswith("fetch")),
                        self.buscas())
        self.assertEqual(self.git("for-each-ref", "--contains", s), "")
        self.assertNotIn("sem commit aqui", r.stderr)

    def test_parecer_conferido_do_historico_vem_do_refs_pull(self):
        u = self.so_no_pr(7)
        (self.tmp / ".forge-contrib" / "docs" / "pedidos").mkdir(parents=True)
        (self.tmp / ".forge-contrib" / "docs" / "pedidos" / "p1.md").write_text(
            f"# Pedido p1\n\n## Histórico\n- 2026-12-01 10:00: docs/reviews/x.md aprovado: parecer conferido {u}\n", encoding="utf-8")
        r = self.fechar("p1", "--ref", "melhoria/x", **self.extra)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertTrue(self.le(u), r.stderr)
        self.assertTrue(any(c.startswith("fetch") and "refs/pull/7/head" in c for c in self.buscas()), self.buscas())

    def test_commit_fora_do_frontmatter_nao_conta_e_nada_le_os_prs(self):
        s = self.so_no_pr(5)
        self.na_branch({"docs/security/p1.md": parecer(s, frontmatter=False)})
        r = self.fechar("p1", "--ref", "melhoria/x", **self.extra)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertFalse(self.le(s))
        self.assertFalse([c for c in self.buscas() if "refs/pull" in c])

    def test_commit_no_corpo_depois_do_frontmatter_nao_e_buscado(self):
        s, t = self.so_no_pr(5), self.so_no_pr(6)  # t é filho de s: buscar s não traz t
        self.na_branch({"docs/qa/p1.md": f"{parecer(s)}\ncommit: {t}\n"})
        r = self.fechar("p1", "--ref", "melhoria/x", **self.extra)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertTrue(self.le(s), r.stderr)
        self.assertFalse(self.le(t), self.buscas())
        self.assertFalse([c for c in self.buscas() if "refs/pull/6/head" in c], self.buscas())

    def test_sha_sem_pr_nao_busca_a_refspec_padrao(self):
        self.git("-C", str(self.fora), "switch", "-q", "-c", "parecer/a")
        self.git("-C", str(self.fora), "commit", "-q", "--allow-empty", "-m", "docs: parecer A")
        self.git("-C", str(self.fora), "push", "-q", "origin", "parecer/a")
        a = self.git("-C", str(self.fora), "rev-parse", "HEAD")
        self.na_branch({"docs/reviews/p1.md": parecer(a)})
        r = self.fechar("p1", "--ref", "melhoria/x", **self.extra)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertTrue(self.le(a), r.stderr)  # pelo sha40
        self.assertEqual(self.git("for-each-ref", "refs/remotes/origin/parecer"), "")

    def test_leitura_dos_prs_que_falha_avisa_e_segue_pelo_sha(self):
        s = self.so_no_pr(5)
        self.na_branch({"docs/reviews/p1.md": parecer(s)})
        r = self.fechar("p1", "--ref", "melhoria/x", FALHA_PULL_LSREMOTE="1", **self.extra)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("aviso: não li os refs/pull/*/head do origin; busco os pareceres pelo sha40.", r.stderr)
        self.assertTrue(self.le(s), r.stderr)

    def test_busca_dos_prs_que_falha_avisa_e_segue_pelo_sha(self):
        s = self.so_no_pr(5)
        self.na_branch({"docs/reviews/p1.md": parecer(s)})
        r = self.fechar("p1", "--ref", "melhoria/x", FALHA_PULL_FETCH="1", **self.extra)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("aviso: não busquei do origin refs/pull/5/head; busco os pareceres pelo sha40.", r.stderr)
        self.assertTrue(self.le(s), r.stderr)


class PromoverComParecerPreSquash(Comum, lote.Ambiente):
    """CORTE-PARECER-PRE-SQUASH: o parecer release-<versão> da marca aponta o head do PR dela, que só o refs/pull guarda."""

    def setUp(self):
        lote.Ambiente.setUp(self)
        self.preparar()
        self.s = self.so_no_pr(9)
        (self.proj / ".claude-plugin" / "plugin.json").write_text('{\n  "name": "forge",\n  "version": "0.9.0"\n}\n')
        os.makedirs(self.proj / "docs" / "reviews")
        (self.proj / "docs" / "reviews" / "release-0.9.0.md").write_text(parecer(self.s), encoding="utf-8")
        self.git("add", "-A", ".claude-plugin", "docs")
        self.git("commit", "-q", "-m", "chore(release): 0.9.0")
        self.marca = self.git("rev-parse", "HEAD")
        self.git("push", "-q", "origin", "develop")
        (self.estado / "base_final").write_text("homolog")

    def test_p2_busca_o_head_do_pr_da_marca(self):
        self.assertFalse(self.le(self.s))
        r = self.fechar("release-0.9.0", "--promover", self.marca, **self.extra)
        self.assertIn("[P3]", r.stdout, r.stderr)  # o P2 passou; o resto da promoção é de test_fechar_lote.Promover
        self.assertTrue(self.le(self.s), r.stderr)
        self.assertTrue(any(c.startswith("fetch") and "refs/pull/9/head" in c for c in self.buscas()), self.buscas())


if __name__ == "__main__":
    unittest.main()
