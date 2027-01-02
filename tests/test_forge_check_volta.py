"""E1.34 (VOLTA-ENTREGA-CIRCULAR): o `brief gerar --volta` exigia uma `entrega conferida` da branch, e a entrega recusava o bug do QA
em docs/qa/bugs/ e o arquivo fora do escopo que só a volta corrige: o item ficava preso. A volta nasce sem entrega conferida quando um
parecer `reprovado` da branch, lido na ref, é o do último `parecer conferido` do `## Histórico` (o registro do Jarvis); o Entregar não
diz "já conferido", lista o que está fora do brief anterior para o Jarvis decidir, e a prova da entrega lê o diff desde o Base-sha.
D6 (v052 E900.2029): a volta sobre PR já mesclado é recusada; o PR que não deu para ler só avisa.
D11 (v052 E900.2037): o `--parecer` repetido soma com a lista; nenhum caminho some sem aviso."""
import shutil
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_volta_por_delta  # noqa: E402
from apoio_forge_check_fork import rodar_forge_check  # noqa: E402
from gh_falso import com_gh_falso  # noqa: E402
from test_forge import ambiente_limpo  # noqa: E402
from test_volta_por_delta import conferida, git, no_historico, selar  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401


class _SemTestesHerdados(test_volta_por_delta.BriefDeVolta):
    """A base do `BriefDeVolta` (repositório, pedido, parecer reprovado em docs/reviews/p1.md), sem os testes dele."""


for _nome in [n for n in dir(test_volta_por_delta.BriefDeVolta) if n.startswith("test_")]:
    setattr(_SemTestesHerdados, _nome, None)

RECUSA = "nem parecer reprovado da branch com `parecer conferido <sha40>` no head"
SEM_CONFERIDA = "Escopo da entrega original sem entrega conferida da branch (VOLTA-ENTREGA-CIRCULAR)"


class VoltaSemEntregaConferida(_SemTestesHerdados):
    def setUp(self):
        super().setUp()
        self.p1 = self.head()  # o commit que grava docs/reviews/p1.md (reprovado, branch melhoria/x)

    def conferir_parecer(self, sha):
        no_historico(self.pedido, f"- 2026-10-19 16:06: parecer conferido {sha}\n")

    def gerar_volta(self, *extra):
        selar(self.pedido, self.brief_anterior)
        return self.check("brief", "gerar", "--pedido", self.pedido, "--destino", "forge:dev-exemplo",
                          "--volta", self.rel_anterior, "--ref", "melhoria/x", *extra)

    def test_reprovado_conferido_no_head_gera_a_volta_sem_entrega_conferida(self):
        self.commitar({"changelog.d/x.md": "- fragmento\n", "docs/qa/bugs/b1.md": "bug\n"}, "fragmento e bug do QA")
        self.conferir_parecer(self.p1)
        rc, saida = self.gerar_volta()
        self.assertEqual(rc, 0, saida)
        self.assertIn("## Entregar (volta 1)\n", saida)
        self.assertIn(SEM_CONFERIDA, saida)
        self.assertNotIn("já conferido", saida)  # sem entrega conferida, nada é dito conferido
        self.assertIn("etapas do brief anterior: [E1, E1.1, E2].\n", saida)  # o corte por IDs segue com as etapas do anterior
        self.assertIn("a função perde o erro de domínio [src/app.txt:3]", saida)
        fora = next(l for l in saida.splitlines() if "fora do brief anterior:" in l)
        self.assertTrue(fora.startswith("- PREENCHER: "), fora)  # o Jarvis decide; o gerado não declara nada sozinho
        self.assertIn("docs/qa/bugs/b1.md", fora)
        self.assertIn("src/app.txt", fora)
        self.assertNotIn("docs/reviews/p1.md", fora)  # o parecer do portão não é escopo do autor
        self.assertNotIn("changelog.d/x.md", fora)  # o fragmento da branch já é declarado

    def test_sem_conferida_a_prova_da_entrega_parte_do_base_sha(self):
        git("switch", "-q", "-c", "melhoria/outra", self.base, cwd=self.repo)
        outra = self.commitar({"src/outra.txt": "o\n"}, "entrega de outra branch")
        git("switch", "-q", "melhoria/x", cwd=self.repo)
        no_historico(self.pedido, f"- 2026-10-19 16:05: entrega conferida {outra}\n")
        self.conferir_parecer(self.p1)
        rc, saida = self.gerar_volta()
        self.assertEqual(rc, 0, saida)
        self.assertIn(f"--etapa codigo --desde {self.base}` · espera: rc=0", saida)

    def test_sem_parecer_conferido_recusa(self):
        rc, saida = self.gerar_volta()
        self.assertEqual(rc, 1, saida)
        self.assertIn(RECUSA, saida)
        self.assertNotIn("## Entregar", saida)

    def test_parecer_editado_depois_da_conferencia_recusa(self):
        self.conferir_parecer(self.p1)
        self.parecer("reprovado", self.ACHADOS + "- A4 (bloqueante) src/app.txt:9 · achado escrito depois da conferência\n")
        rc, saida = self.gerar_volta()
        self.assertEqual(rc, 1, saida)
        self.assertIn(RECUSA, saida)

    def test_parecer_conferido_aprovado_recusa(self):
        self.parecer("aprovado", "Sem achados.\n", nome="p2")
        self.conferir_parecer(self.head())
        rc, saida = self.gerar_volta("--parecer", "docs/reviews/p2.md")
        self.assertEqual(rc, 1, saida)
        self.assertIn(RECUSA, saida)

    def test_parecer_conferido_de_outra_branch_recusa(self):
        texto = self.REVIEW.format(c=self.c1[:7], p="reprovado", corpo=self.ACHADOS).replace("branch: melhoria/x", "branch: melhoria/outra")
        self.commitar({"docs/reviews/p1.md": texto}, "parecer de outra branch")
        self.conferir_parecer(self.head())
        rc, saida = self.gerar_volta()
        self.assertEqual(rc, 1, saida)
        self.assertIn(RECUSA, saida)


class VoltaSobrePrMesclado(_SemTestesHerdados):
    """D6: o `gh` é sempre falso e grava em `chamadas` o que recebeu; a volta de referência é a do `gh` que responde `sem PR`."""
    PR = '{{"number": 7, "state": "{}", "isDraft": {}, "headRefOid": "abcdef0123456789abcdef0123456789abcdef01"}}'
    SEM_PR = "echo 'no pull requests found for branch \"melhoria/x\"' >&2\nexit 1\n"
    SEM_REDE = "echo 'error connecting to api.github.com' >&2\nexit 1\n"
    AVISO = "brief gerar: aviso: não deu para verificar se o PR de melhoria/x já foi mesclado"

    def setUp(self):
        super().setUp()
        git("remote", "add", "origin", "https://github.com/exemplo/projeto.git", cwd=self.repo)
        selar(self.pedido, self.brief_anterior)
        conferida(self.pedido, self.c1)
        self.chamadas = self.tmp / "chamadas.txt"

    def volta(self, script, env=None):
        """(rc, stdout, stderr) do `--volta` com o `gh` falso que roda `script`; `env`: o ambiente pronto, no lugar do falso."""
        self.chamadas.unlink(missing_ok=True)
        env = env or com_gh_falso(ambiente_limpo(), f"echo \"$@\" >> '{self.chamadas}'\n{script}")
        r = rodar_forge_check(["--raiz", self.repo, "brief", "gerar", "--pedido", self.pedido, "--destino", "forge:dev-exemplo",
                               "--volta", self.rel_anterior, "--ref", "melhoria/x"], dict(env, HOME=str(self.home)))
        return r.returncode, r.stdout, r.stderr

    def com_pr(self, estado, rascunho="false"):
        return self.volta(f"echo '{self.PR.format(estado, rascunho)}'\n")

    def test_pr_mesclado_recusa_com_o_motivo_e_o_que_fazer(self):
        rc, saida, _ = self.com_pr("MERGED")
        self.assertEqual(rc, 1, saida)
        self.assertIn("brief gerar --volta: recusado: o PR #7 de melhoria/x já foi mesclado", saida)
        self.assertIn("branch nova", saida)
        self.assertIn("etapa nova", saida)
        self.assertNotIn("## Entregar", saida)
        self.assertEqual(len(self.chamadas.read_text(encoding="utf-8").splitlines()), 1)  # uma consulta só

    def test_aberto_rascunho_fechado_e_sem_pr_geram_a_mesma_volta_sem_aviso(self):
        sem_pr = self.volta(self.SEM_PR)
        self.assertEqual(sem_pr[0], 0, sem_pr)
        self.assertIn("## Entregar (volta 1)\n", sem_pr[1])
        self.assertNotIn("não deu para verificar", sem_pr[2])
        for estado, rascunho in (("OPEN", "false"), ("OPEN", "true"), ("CLOSED", "false")):
            with self.subTest(estado=estado, rascunho=rascunho):
                self.assertEqual(self.com_pr(estado, rascunho), sem_pr)

    def test_gh_com_erro_ou_ausente_gera_a_volta_e_avisa(self):
        so_git = self.tmp / "so-git"
        so_git.mkdir()
        (so_git / "git").symlink_to(shutil.which("git"))
        sem_gh = dict(ambiente_limpo(), PATH=str(so_git))
        for nome, script, env, motivo in (("sem rede", self.SEM_REDE, None, "gh sem rede ou sem acesso"),
                                          ("ilegível", "echo nada\n", None, "resposta do gh ilegível"), ("sem gh", "", sem_gh, "sem gh")):
            with self.subTest(nome):
                rc, saida, erro = self.volta(script, env)
                self.assertEqual(rc, 0, saida + erro)
                self.assertIn("## Entregar (volta 1)\n", saida)
                self.assertIn(f"{self.AVISO} ({motivo})", erro)

    def test_projeto_sem_github_segue_sem_aviso(self):
        sem_pr = self.volta(self.SEM_PR)
        for url in ("https://git.exemplo.com/a/b.git", None):
            with self.subTest(url=url):
                git("remote", *(("set-url", "origin", url) if url else ("remove", "origin")), cwd=self.repo)
                git("update-ref", "refs/remotes/origin/develop", self.base, cwd=self.repo)  # o `remote remove` apaga a ref da base
                self.assertEqual(self.volta(self.SEM_REDE), sem_pr)

    def test_branch_fora_da_forma_nao_vai_ao_gh(self):
        texto = self.brief_anterior.read_text(encoding="utf-8").replace("Branch: melhoria/x", "Branch: --web")
        self.brief_anterior.write_text(texto, encoding="utf-8")
        selar(self.pedido, self.brief_anterior)
        _, _, erro = self.com_pr("MERGED")
        self.assertFalse(self.chamadas.exists(), erro)
        self.assertIn("(Branch inválida)", erro)


class VoltaComParecerRepetido(_SemTestesHerdados):
    """D11: a referência é a opção usada uma vez com a lista inteira."""
    P1, P2, AUSENTE = "docs/reviews/p1.md", "docs/reviews/p2.md", "docs/reviews/nao-existe.md"

    def setUp(self):
        super().setUp()
        self.parecer("reprovado", "## Achados\n- A1 (bloqueante) src/b.txt:1 · achado do segundo parecer\n", nome="p2")

    def test_repetida_soma_na_ordem_dada_como_a_lista(self):
        for primeiro, segundo in ((self.P1, self.P2), (self.P2, self.P1)):
            with self.subTest(primeiro=primeiro):
                lista = self.gerar("--parecer", primeiro, segundo)
                self.assertEqual(lista[0], 0, lista[1])
                self.assertEqual(self.gerar("--parecer", primeiro, "--parecer", segundo), lista)
                do_p1, do_p2 = (lista[1].index(f"[{posicao}]") for posicao in ("src/app.txt:3", "src/b.txt:1"))
                self.assertEqual(do_p1 < do_p2, primeiro == self.P1)

    def test_o_mesmo_arquivo_entra_uma_vez(self):
        uma = self.gerar("--parecer", self.P1, self.P2)
        self.assertEqual(uma[0], 0, uma[1])
        self.assertEqual(self.gerar("--parecer", self.P1, "--parecer", self.P2, "--parecer", f"./{self.P1}"), uma)

    def test_caminho_que_nao_existe_recusa_em_qualquer_posicao(self):
        so_o_ausente = self.gerar("--parecer", self.AUSENTE)
        self.assertEqual(so_o_ausente[0], 2, so_o_ausente[1])
        for caminhos in ((self.AUSENTE, self.P1, self.P2), (self.P1, self.AUSENTE, self.P2), (self.P1, self.P2, self.AUSENTE)):
            with self.subTest(caminhos=caminhos):
                self.assertEqual(self.gerar(*(x for caminho in caminhos for x in ("--parecer", caminho))), so_o_ausente)


if __name__ == "__main__":
    unittest.main()
