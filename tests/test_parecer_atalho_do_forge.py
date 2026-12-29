"""PARECER-ATALHO-DO-FORGE (v052 E900.563): o hook `parecer` só usa o resultado gravado como atalho no `gh pr ready` e no `gh pr merge`
quando a cópia, a sessão e o repositório de destino são do Forge. Nos outros casos, refaz a conferência.

O hook roda de verdade, num subprocesso, com a conferência trocada pela saída 97 (`REFEZ`): 0 é o atalho; 97, a conferência refeita.
Casa, clone, projeto e remotos são fictícios, em pasta temporária; nenhum `gh` roda."""
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_forge import git  # noqa: E402
import test_hooks  # noqa: E402
from test_hooks import modulos_dos_hooks, montar_proc, rodar  # noqa: E402
import test_pr_hook_prazo  # noqa: E402 - o módulo, não a classe: a classe importada rodaria de novo aqui
import test_pr_hook_rapido  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401

COBRE = ("hooks/parecer.py",)
REFEZ = test_pr_hook_prazo.REFEZ
FORGE = "rodrigo-isensee/Forge"
PROJETO = "dono/projeto"
URL = "https://github.com/{}.git"
MERGE = "gh pr merge feature/x --merge"
READY = "gh pr ready feature/x"
DO_FORGE = f"{MERGE} -R {FORGE}"
CONTORNO = "Corrigir: rode o gh de um clone em ~/.forge-contrib/wt/, numa sessão do Forge"


class Base(unittest.TestCase):
    _pasta_temporaria = test_hooks.Hooks._pasta_temporaria
    hook_so_lendo = test_pr_hook_prazo.PrHookPrazo.hook_so_lendo
    hook_lento = test_pr_hook_prazo.PrHookPrazo.hook_lento
    montar_na_area = test_pr_hook_rapido.AtalhoDoReadyEDoMerge.montar

    def montar(self, **remotos):
        """O clone do Forge na área, com os pareceres e o aprovado gravado; `remotos`: nome e `dono/repo` (sem nenhum, a cópia não
        tem remoto)."""
        raiz = self.montar_na_area("merge")
        for nome, repo in remotos.items():
            git("remote", "add", nome, URL.format(repo) if ":" not in repo else repo, cwd=raiz)
        return raiz

    def gravar(self, raiz, base="develop"):
        modulos_dos_hooks()[0].forge_check().gravar_resultado_do_pr(raiz, "p1", None, base, [])

    def commitar(self, raiz, arquivo):
        """Um commit só com `arquivo`, que não fica no disco: a cópia continua com a forma de um clone do Forge."""
        caminho = raiz / arquivo
        caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho.write_text("0.5.0\n", encoding="utf-8")
        git("add", "-f", arquivo, cwd=raiz)
        git("commit", "-q", "-m", f"chore: {arquivo}", cwd=raiz)
        caminho.unlink()

    def decide(self, raiz, comando, esperado):
        self.entrada = dict(self.entrada, tool_input={"command": comando})
        r, _ = self.hook_so_lendo(raiz)
        self.assertEqual(r.returncode, esperado, f"{comando}: {r.stderr}")


class NoForge(Base):
    def test_clone_da_area_libera_so_lendo(self):
        raiz = self.montar(origin=FORGE)
        for comando in (READY, MERGE, DO_FORGE, f"{READY} --repo={FORGE.lower()}", f"cd {raiz} && {MERGE}",
                        f"GH_REPO={FORGE} {MERGE}", f"env GH_REPO={FORGE} {MERGE}", f"{DO_FORGE} --delete-branch=1",
                        f"{MERGE} -R{FORGE}", f"GH_PAGER=cat {DO_FORGE}", f"gh -R {FORGE} pr merge feature/x -dm", f"timeout 60 {DO_FORGE}",
                        f"{DO_FORGE} --match-head-commit={'a' * 40} --body 'texto {PROJETO}'",
                        f"{MERGE} -R https://github.com/{FORGE}"):
            with self.subTest(comando):
                self.decide(raiz, comando, 0)

    def test_origin_por_ssh_libera(self):
        self.decide(self.montar(origin=f"git@github.com:{FORGE}.git"), MERGE, 0)

    def test_area_por_link_libera(self):
        raiz = self.montar(origin=FORGE)
        contrib = raiz.parent.parent
        real = contrib.rename(self.tmp / "contrib-real")
        contrib.symlink_to(real)
        self.decide(raiz, MERGE, 0)

    def test_reprovado_gravado_segue_recusando(self):
        raiz = self.montar(origin=FORGE)
        fc = modulos_dos_hooks()[0].forge_check()
        fc.gravar_resultado_do_pr(raiz, "p1", None, "develop", ["docs/qa/p1.md: parecer: reprovado (R-QA)"])
        self.decide(raiz, DO_FORGE, 2)
        self.decide(raiz, f"{MERGE} -R {PROJETO}", 2)


class CopiaESessao(Base):
    def fora_da_area(self):
        raiz = self.montar(origin=FORGE).rename(self.tmp / "clone-fora")
        self.entrada["cwd"] = self.ambiente["CLAUDE_PROJECT_DIR"] = str(raiz)
        return raiz

    def test_clone_fora_da_area_refaz(self):
        raiz = self.fora_da_area()
        for comando in (DO_FORGE, f"{READY} -R {FORGE}"):
            with self.subTest(comando):
                self.decide(raiz, comando, REFEZ)

    def test_subpasta_da_area_refaz(self):
        """Só o filho direto da área é clone do Forge."""
        raiz = self.montar(origin=FORGE)
        (raiz.parent / "outra").mkdir()
        raiz = raiz.rename(raiz.parent / "outra" / "clone")
        self.entrada["cwd"] = self.ambiente["CLAUDE_PROJECT_DIR"] = str(raiz)
        self.decide(raiz, DO_FORGE, REFEZ)

    def test_sessao_que_nao_e_do_forge_refaz(self):
        raiz = self.montar(origin=FORGE)
        projeto, solta = self._pasta_temporaria(), self._pasta_temporaria()
        git("init", "-q", cwd=projeto)
        (projeto / ".forge").mkdir()
        (projeto / ".forge" / "versao").write_text("0.5.0\n", encoding="utf-8")
        for nome, sessao in (("projeto", projeto), ("sem repositório", solta), ("subpasta do clone", raiz / "docs"),
                             ("não declarada", "")):
            with self.subTest(nome):
                self.ambiente["CLAUDE_PROJECT_DIR"] = str(sessao)
                self.decide(raiz, DO_FORGE, REFEZ)

    def test_projeto_na_area_refaz(self):
        """A cópia com o `.forge/versao` no disco é projeto, mesmo na área e com a sessão num clone do Forge."""
        raiz = self.montar(origin=FORGE)
        sessao = self._pasta_temporaria()
        git("init", "-q", cwd=sessao)
        (sessao / ".claude-plugin").mkdir()
        (sessao / ".claude-plugin" / "plugin.json").write_text('{"name": "forge"}\n', encoding="utf-8")
        self.ambiente["CLAUDE_PROJECT_DIR"] = str(sessao)
        self.decide(raiz, MERGE, 0)
        (raiz / ".forge" / "versao").write_text("0.5.0\n", encoding="utf-8")
        self.decide(raiz, MERGE, REFEZ)

    def test_fora_da_area_a_conferencia_inteira_decide(self):
        """Sem o atalho, vale o que os documentos dizem, e não o gravado: o aprovado libera; o reprovado recusa."""
        raiz = self.fora_da_area()
        for parecer, esperado in (("aprovado", 0), ("reprovado", 2)):
            with self.subTest(parecer):
                review = raiz / "docs" / "reviews" / "p1-1.md"
                review.write_text(review.read_text(encoding="utf-8").replace("parecer: aprovado", f"parecer: {parecer}"),
                                  encoding="utf-8")
                git("commit", "-q", "--allow-empty", "-am", "docs: parecer", cwd=raiz)
                self.gravar(raiz)
                r = rodar("parecer", self.entrada, raiz, montar_proc(self._pasta_temporaria(), None), self.ambiente)
                self.assertEqual(r.returncode, esperado, r.stderr)

    def test_prazo_vencido_sem_o_atalho_diz_de_onde_rodar(self):
        raiz = self.fora_da_area()
        r = self.hook_lento(raiz)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn(CONTORNO, r.stderr)
        self.assertNotIn("rode antes", r.stderr)

    def test_prazo_vencido_com_outro_destino_diz_de_onde_rodar(self):
        raiz = self.montar(origin=FORGE)
        self.entrada = dict(self.entrada, tool_input={"command": f"{MERGE} -R {PROJETO}"})
        r = self.hook_lento(raiz)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn(CONTORNO, r.stderr)

    def test_prazo_vencido_no_projeto_segue_dizendo_o_comando(self):
        raiz = self.montar_na_area("merge", com_resultado=False)
        (raiz / ".forge" / "versao").write_text("0.5.0\n", encoding="utf-8")
        self.entrada = dict(self.entrada, tool_input={"command": MERGE})
        r = self.hook_lento(raiz)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("Corrigir: rode antes ", r.stderr)

    def test_pr_create_segue_exigindo_o_gravado(self):
        """O `gh pr create` não muda: no clone do Forge, sem o aprovado gravado, recusa mesmo sem violação."""
        raiz = self.montar_na_area("merge", com_resultado=False)
        self.entrada = dict(self.entrada, tool_input={"command": "gh pr create --base develop --title x --body y"})
        r = rodar("parecer", self.entrada, raiz, montar_proc(self._pasta_temporaria(), None), self.ambiente)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("sem resultado aprovado do forge-check pr", r.stderr)


class VersaoNoGit(Base):
    def test_versao_so_no_commit_conferido_refaz(self):
        raiz = self.montar(origin=FORGE)
        self.commitar(raiz, ".forge/versao")
        self.gravar(raiz)
        self.decide(raiz, DO_FORGE, REFEZ)

    def test_versao_so_na_base_refaz(self):
        raiz = self.montar(origin=FORGE)
        git("switch", "-q", "develop", cwd=raiz)
        self.commitar(raiz, ".forge/versao")
        git("switch", "-q", "-f", "feature/x", cwd=raiz)
        self.gravar(raiz)
        self.decide(raiz, DO_FORGE, REFEZ)

    def test_commit_substituido_e_lido_como_o_remoto_o_tem(self):
        raiz = self.montar(origin=FORGE)
        antes = git("rev-parse", "HEAD", cwd=raiz).stdout.strip()
        self.commitar(raiz, ".forge/versao")
        self.gravar(raiz)
        git("replace", "HEAD", git("commit-tree", f"{antes}^{{tree}}", "-p", antes, "-m", "x", cwd=raiz).stdout.strip(), cwd=raiz)
        self.assertEqual(git("ls-tree", "HEAD", "--", ".forge/versao", cwd=raiz).stdout, "", "a substituição vale no git comum")
        self.decide(raiz, DO_FORGE, REFEZ)

    def test_git_que_falha_refaz(self):
        raiz = self.montar(origin=FORGE)
        arvore = git("rev-parse", "HEAD^{tree}", cwd=raiz).stdout.strip()
        (raiz / ".git" / "objects" / arvore[:2] / arvore[2:]).unlink()
        self.decide(raiz, DO_FORGE, REFEZ)

    def test_base_que_nao_se_resolve_refaz(self):
        raiz = self.montar(origin=FORGE)
        git("config", "branch.feature/x.gh-merge-base", "nao-existe", cwd=raiz)
        self.gravar(raiz, base=None)
        self.decide(raiz, DO_FORGE, REFEZ)


class Destino(Base):
    def refaz(self, raiz, *comandos):
        for comando in comandos:
            with self.subTest(comando):
                self.decide(raiz, comando, REFEZ)

    def test_outro_repositorio_indicado_refaz(self):
        self.refaz(self.montar(origin=FORGE), f"{MERGE} -R {PROJETO}", f"{READY} --repo {PROJETO}", f"GH_REPO={PROJETO} {MERGE}",
                   f"env GH_REPO={PROJETO} {MERGE}", f"{MERGE} https://github.com/{PROJETO}/pull/5", f"{MERGE} -R {FORGE}-site",
                   f"{MERGE} -R 'https://github.com/{PROJETO}#/{FORGE}'")

    def test_todo_repositorio_citado_tem_de_ser_o_forge(self):
        self.refaz(self.montar(origin=FORGE), f"{DO_FORGE} -R {PROJETO}", f"{DO_FORGE} -dR {PROJETO}", f"{DO_FORGE} -dR{PROJETO}",
                   f"{DO_FORGE} --repo={PROJETO}", f"gh -R {FORGE} pr -R {PROJETO} merge feature/x --merge",
                   f"{DO_FORGE} https://github.com/{PROJETO}/pull/5", f"GH_REPO={PROJETO} {DO_FORGE}")

    def test_repositorio_no_valor_de_outra_opcao_nao_e_o_destino(self):
        self.refaz(self.montar(origin=PROJETO), f"{MERGE} --body -R{FORGE}", f"{MERGE} -b --repo={FORGE}", f"{MERGE} -db -R{FORGE}")

    def test_sem_repositorio_indicado_todos_os_remotos_sao_o_forge(self):
        for nome, remotos in (("do projeto", {"origin": PROJETO}), ("fork", {"origin": "alguem/Forge", "upstream": FORGE}),
                              ("nenhum", {})):
            with self.subTest(nome):
                raiz = self.montar(**remotos)
                self.decide(raiz, MERGE, REFEZ)
                self.decide(raiz, DO_FORGE, 0)

    def test_linha_que_pode_mudar_os_remotos_refaz(self):
        raiz = self.montar(origin=FORGE)
        self.refaz(raiz, f"git remote set-url origin {URL.format(PROJETO)} && {MERGE}", f"git fetch && {MERGE}",
                   f"export GH_REPO={PROJETO}; {MERGE}")
        self.decide(raiz, f"git fetch && {DO_FORGE}", 0)

    def test_pasta_que_o_hook_nao_resolve_refaz(self):
        """Sem `-R`, o destino vem dos remotos da pasta do `gh`: a que o hook não resolve não o dá."""
        raiz = self.montar(origin=FORGE)
        self.refaz(raiz, f"cd \"$PWD\" && {MERGE}")

    def test_palavra_que_o_hook_nao_le_refaz(self):
        self.refaz(self.montar(origin=FORGE), f"{DO_FORGE} $EXTRA", f"{DO_FORGE} --body {{a,-R{PROJETO}}}", f"{DO_FORGE} --opcao-nova x",
                   f"{DO_FORGE} -z", f"{DO_FORGE} -- x", f"echo x | xargs {READY} -R {FORGE}")

    def test_alias_do_gh_refaz(self):
        raiz = self.montar(origin=FORGE)
        pasta = Path(self.ambiente["HOME"]) / ".config" / "gh"
        pasta.mkdir(parents=True)
        (pasta / "config.yml").write_text(f"aliases:\n    junta: pr merge -R {PROJETO}\n", encoding="utf-8")
        self.refaz(raiz, "gh junta feature/x --merge", f"gh junta feature/x --merge -R {FORGE}")

    def test_verificar_sem_o_destino_nao_usa_o_atalho(self):
        """O valor padrão não libera: quem chama tem de dizer o destino."""
        _, _, parecer = modulos_dos_hooks()
        padrao = getattr(parecer.verificar, "__defaults__", ())[-1]
        self.assertTrue(callable(padrao), "o último parâmetro é o destino")
        self.assertNotEqual(padrao(), parecer.DESTINO_FORGE)


if __name__ == "__main__":
    unittest.main()
