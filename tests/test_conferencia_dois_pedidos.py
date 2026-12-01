"""CONFERENCIA-DOIS-PEDIDOS (v047, E1.277): a conferência numa branch cujos briefs citam dois pedidos.

1. `pedido_da_conferencia`: sem arquivo do pedido do argumento (a release) e com briefs de dois pedidos na branch, a conferência é do único
   pedido com brief de `Etapa: codigo` na branch; sem esse um só, segue a falha fechada.
2. `entrega --etapa codigo`: o parecer de portão gravado na branch é anexo quando um brief selado do portão (deste pedido ou de outro
   que cita a branch) manda gravá-lo: declara o arquivo, e o `pedido:` e o `commit:` do frontmatter são os do brief."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_selo_e_entrega as base  # noqa: E402
from ambiente_git import sem_manutencao  # noqa: E402

fc = base.fc
LIMPO = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "FORGE_"))}


class PedidoDaConferencia(unittest.TestCase):
    """O pedido da conferência pelos briefs da branch, com dois pedidos."""

    def setUp(self):
        self.raiz = Path(tempfile.mkdtemp(prefix="forge-dois-")).resolve()
        self.addCleanup(shutil.rmtree, self.raiz, True)
        subprocess.run(["git", "init", "-q", str(self.raiz)], check=True,
                       env=sem_manutencao(LIMPO | {"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull}))
        for pedido in ("a", "b"):
            self.gravar(f"docs/pedidos/{pedido}.md", f"---\nid: {pedido}\n---\n# {pedido}\n\n## Histórico\n- 2026-01-01 09:00: aberto\n")
        self.n = 0
        for trava in (mock.patch.object(fc, "RAIZES_DE_BRIEF", ()), mock.patch.dict(os.environ, LIMPO, clear=True)):  # AR-4: sem o GIT_ herdado
            trava.start()
            self.addCleanup(trava.stop)

    def gravar(self, rel, texto):
        arq = self.raiz / rel
        arq.parent.mkdir(parents=True, exist_ok=True)
        arq.write_text(texto, encoding="utf-8")

    def brief(self, pedido, etapa, branch="melhoria/x"):
        self.n += 1
        self.gravar(f"docs/briefs/{pedido}-{self.n}.md", f"Pedido: {pedido}\nBranch: {branch}   Base: develop\nEtapa: {etapa}\n\n## Objetivo\nx\n")

    def conferencia(self):
        caminho, texto, problema = fc.pedido_da_conferencia(self.raiz, "release-9.9.9", "melhoria/x")
        return (caminho.stem if caminho else None), problema

    def test_dois_pedidos_um_so_com_codigo_e_o_da_conferencia(self):
        self.brief("a", "review")
        self.brief("a", "qa")
        self.brief("b", "codigo")
        self.brief("b", "review")
        self.assertEqual(self.conferencia(), ("b", None))

    def test_dois_pedidos_com_codigo_falha_fechado(self):
        self.brief("a", "codigo")
        self.brief("b", "codigo")
        caminho, problema = self.conferencia()
        self.assertIsNone(caminho)
        self.assertIn('citam mais de um pedido ("a", "b")', problema)

    def test_dois_pedidos_sem_codigo_falha_fechado(self):
        self.brief("a", "review")
        self.brief("b", "qa")
        caminho, problema = self.conferencia()
        self.assertIsNone(caminho)
        self.assertIn('citam mais de um pedido ("a", "b")', problema)

    def test_um_pedido_sem_codigo_segue_valendo(self):
        self.brief("a", "review")
        self.brief("b", "codigo", branch="melhoria/y")
        self.assertEqual(self.conferencia(), ("a", None))

    def test_sem_brief_da_branch_nao_ha_pedido(self):
        self.brief("a", "codigo", branch="melhoria/y")
        self.assertEqual(self.conferencia(), (None, None))

    def test_sem_branch_nao_le_os_briefs(self):
        """Sem branch achada, nenhum brief vale, nem o que não tem linha `Branch:`."""
        self.gravar("docs/briefs/a-1.md", "Pedido: a\nEtapa: codigo\n\n## Objetivo\nx\n")
        self.assertEqual(fc.pedido_da_conferencia(self.raiz, "release-9.9.9", None), (None, None, None))

    def test_brief_ilegivel_e_pulado(self):
        self.brief("a", "codigo")
        (self.raiz / "docs/briefs/b-9.md").write_bytes(b"Pedido: b\nBranch: melhoria/x\n\xff\xfe\n")
        self.assertEqual(self.conferencia(), ("a", None))


class ParecerMandadoPeloPortao(base.Conferencia):
    """O parecer de portão da branch com `pedido:` da release e `commit:` fora do Revisar-sha, como na melhoria/mp1311-554-revalidacao."""

    RELEASE = "release-9.9.9"

    def setUp(self):
        super().setUp()
        self.brief()
        self.assertEqual(self.selar()[0], 0)
        self.entregar()
        self.revisado = self.git("rev-parse", "HEAD")
        self.n = 10

    def portao(self, pedido="exemplo", papel="tech-lead", etapa="review", arquivos="docs/reviews/x.md", manda=None, selar=True, selo_em=None,
               revisar=None):
        """Um brief do portão desta branch, copiado do brief 1, que manda gravar `docs/reviews/x.md` com o `manda` no Entregar; o
        Revisar-sha é o `revisar` (sem ele, o Base-sha)."""
        self.n += 1
        manda = manda if manda is not None else f"pedido: {self.RELEASE}, branch: melhoria/x, commit: {self.revisado}"
        texto = (self.proj / "docs/briefs/exemplo-node-backend-1.md").read_text(encoding="utf-8")
        for de, para in {"Etapa: codigo": f"Revisar-sha: {revisar or self.base}\nEtapa: {etapa}", "Agente destino: forge:node-backend":
                         f"Agente destino: forge:{papel}", "Pedido: exemplo": f"Pedido: {pedido}", "- arquivos: bin/app, docs/notas/":
                         f"- arquivos: {arquivos}", "- a função f em bin/app (E1.1)": f"- gravar docs/reviews/x.md: {manda}"}.items():
            self.assertIn(de, texto)
            texto = texto.replace(de, para)
        nome = f"{pedido}-portao-{self.n}.md"
        arq = self.gravar(f"docs/briefs/{nome}", texto)
        if selar:
            rel = f"docs/pedidos/{selo_em or pedido}.md"
            atual = (self.proj / rel).read_text(encoding="utf-8") if (self.proj / rel).exists() else \
                f"---\nid: {pedido}\n---\n# {pedido}\n\n## Histórico\n- 2026-01-01 09:00: aberto\n"
            sha = base.hashlib.sha256(arq.read_bytes()).hexdigest()
            self.gravar(rel, atual + f"- 2026-01-01 09:30: brief selado docs/briefs/{nome} {sha}\n")

    def parecer(self, pedido=None, commit=None, parecer="aprovado"):
        rel = "docs/reviews/x.md"
        self.gravar(rel, f"---\ntipo: review\ncontrato: 1\npedido: {pedido or self.RELEASE}\nbranch: melhoria/x\n"
                         f"commit: {commit or self.revisado}\nparecer: {parecer}\n---\n# parecer\n")
        self.git("add", rel)
        self.commit("docs(review): parecer")

    def assert_anexo(self):
        rc, saida = self.conferir()
        self.assertEqual(rc, 0, saida)
        self.assertIn('escopo: ok (anexo do portão: parecer de tech-lead mandado por brief selado do portão da branch) "docs/reviews/x.md"', saida)

    def assert_fora(self):
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        self.assertIn('escopo: fora do declarado no brief "docs/reviews/x.md"', saida)

    def test_mandado_pelo_portao_do_pedido_e_anexo(self):
        self.portao()
        self.parecer()
        self.assert_anexo()

    def test_mandado_pelo_portao_de_outro_pedido_da_branch_e_anexo(self):
        self.portao(pedido="outro", manda=f"commit: {self.revisado}")
        self.parecer(pedido="outro")
        self.assert_anexo()

    def test_brief_do_outro_pedido_sem_selo_nao_ancora(self):
        self.portao(pedido="outro", manda=f"commit: {self.revisado}", selar=False)
        self.parecer(pedido="outro")
        self.assert_fora()

    def test_brief_selado_no_pedido_errado_nao_ancora(self):
        """O selo no exemplo de um brief com `Pedido: outro` (e sem docs/pedidos/outro.md) não é registro de nenhum dos dois."""
        self.portao(pedido="outro", manda=f"commit: {self.revisado}", selo_em="exemplo")
        self.parecer(pedido="exemplo")
        self.assert_fora()

    def test_arquivo_nao_declarado_pelo_portao_segue_fora(self):
        self.portao(arquivos="docs/reviews/y.md")
        self.parecer()
        self.assert_fora()

    def test_pedido_que_o_portao_nao_mandou_segue_fora(self):
        self.portao()
        self.parecer(pedido="forjado")
        self.assert_fora()

    def test_commit_que_o_portao_nao_mandou_segue_fora(self):
        self.portao()
        self.parecer(commit="e" * 40)  # nem o Revisar-sha (o Base-sha) nem o commit: do Entregar
        self.assert_fora()

    def test_brief_de_outro_papel_nao_ancora(self):
        self.portao(papel="qa-engineer")
        self.parecer()
        self.assert_fora()

    def test_parecer_com_veredito_invalido_segue_fora(self):
        self.portao()
        self.parecer(parecer="pendente")
        self.assert_fora()

    def test_parecer_sem_frontmatter_segue_fora(self):
        self.portao()
        self.gravar("docs/reviews/x.md", "# parecer sem frontmatter\n")
        self.git("add", "docs/reviews/x.md")
        self.commit("docs(review): sem frontmatter")
        self.assert_fora()

    def test_veredito_trocado_no_mesmo_commit_segue_fora(self):
        self.portao()
        self.parecer(parecer="reprovado")
        self.parecer()
        self.assert_fora()

    def test_fora_da_etapa_de_codigo_nao_e_anexo(self):
        self.portao()
        self.parecer()
        self.selar_copia("exemplo-node-backend-2.md", {"Etapa: codigo": "Etapa: pr"}, selar=False)
        rc, saida = self.rodar("entrega", "--pedido", "exemplo", "--branch", "melhoria/x", "--etapa", "pr", "--so-leitura")
        self.assertIn("exemplo-node-backend-2.md", saida)
        self.assertIn('escopo: fora do declarado no brief "docs/reviews/x.md"', saida)


# v048 E14.1029 (grupo D1 do corte de 01/12): os pareceres de portão da própria branch na conferência da entrega.
ANCORADO = 'escopo: ok (anexo do portão: parecer de tech-lead da própria branch) "docs/reviews/x.md"'
SUPERADO = 'escopo: fora (parecer não conferido ou superado) "docs/reviews/x.md"'
SEM_PESO = 'escopo: ok (parecer de devops que a classe não exige: não é escopo do autor) "docs/devops/x.md"'


class PareceresDaBranch(base.Conferencia):
    """O cenário do ParecerMandadoPeloPortao (entrega de código e brief de portão selado), sem herdar os testes dele."""

    RELEASE = ParecerMandadoPeloPortao.RELEASE
    portao = ParecerMandadoPeloPortao.portao

    def setUp(self):
        super().setUp()
        self.brief()
        self.assertEqual(self.selar()[0], 0)
        self.entregar()
        self.revisado = self.git("rev-parse", "HEAD")
        self.n = 10

    def gravar_parecer(self, pasta="docs/reviews", tipo="review", pedido="exemplo", branch="melhoria/x", commit=None, parecer="reprovado",
                       nome="x"):
        rel = f"{pasta}/{nome}.md"
        self.gravar(rel, f"---\ntipo: {tipo}\ncontrato: 1\npedido: {pedido}\nbranch: {branch}\ncommit: {commit or self.base}\n"
                         f"parecer: {parecer}\n---\n# parecer\n")
        self.git("add", rel)
        self.commit("docs: parecer")

    def portao_sem_declarar(self, pedido="exemplo", papel="tech-lead", arquivos="docs/reviews/outro.md"):
        """Brief selado do portão cujo Revisar-sha é o Base-sha e cujo Entregar não declara o parecer x.md."""
        self.portao(pedido=pedido, papel=papel, arquivos=arquivos, manda="nada")

    def devops_chamado(self, revisar=None, **campos):
        """O portão de devops chamado pela release do par (brief selado, Revisar-sha no Base-sha ou no `revisar`) e um parecer dele com o
        `pedido:` do código (sem `commit`, o Revisar-sha): a âncora vem do par, e o `parecer_ancorado` (âncora do próprio pedido) não o pega."""
        self.portao_sem_declarar(pedido=self.RELEASE, papel="devops-engineer", arquivos="docs/devops/outro.md") if revisar is None else \
            self.portao(pedido=self.RELEASE, papel="devops-engineer", arquivos="docs/devops/outro.md", manda="nada", revisar=revisar)
        self.gravar_parecer("docs/devops", "revisao-devops", commit=revisar, **campos)

    def autoria(self, rel, papel):
        """O registro de autoria do hook conformidade (`.forge/run/autoria.jsonl`) para o texto atual de `rel`."""
        hash_ = base.hashlib.sha256((self.proj / rel).read_text(encoding="utf-8").strip().encode()).hexdigest()
        self.gravar(".forge/run/autoria.jsonl", json.dumps({"caminho": rel, "sha256": hash_, "papel": papel}) + "\n")

    def conferido_no_historico(self):
        """Uma linha `parecer conferido` no Histórico (de outra branch): liga o M2 na etapa codigo."""
        pedido = self.proj / "docs/pedidos/exemplo.md"
        pedido.write_text(pedido.read_text(encoding="utf-8") + f"- 2026-01-01 10:00: parecer conferido {self.base}\n", encoding="utf-8")

    def linhas(self):
        return self.conferir()[1].splitlines()


class VoltaParecerSuperado(PareceresDaBranch):
    """ENTREGA-VOLTA-PARECER-SUPERADO: com `parecer conferido` no Histórico (M2), o parecer ancorado num brief selado do portão não é
    "não conferido ou superado"; o sem âncora segue fora."""

    def test_parecer_ancorado_na_volta_nao_e_superado(self):
        self.portao_sem_declarar()
        self.gravar_parecer()
        self.autoria("docs/reviews/x.md", "tech-lead")
        self.conferido_no_historico()
        linhas = self.linhas()
        self.assertIn('escopo: ok (parecer de tech-lead) "docs/reviews/x.md"', linhas)
        self.assertNotIn(SUPERADO, linhas)

    def test_parecer_ancorado_sem_autoria_do_papel_segue_superado(self):
        """Sonda S3 (segurança A2): o autor grava o aprovado com o Revisar-sha do brief novo do portão, antes do revisor; o frontmatter
        ancora, mas sem o registro de autoria do tech-lead (aqui, o do autor) o M2 segue."""
        self.portao_sem_declarar()
        self.gravar_parecer()
        self.conferido_no_historico()
        head = self.git("rev-parse", "HEAD")
        self.portao(papel="tech-lead", arquivos="docs/reviews/outro.md", manda="nada", revisar=head)
        self.gravar_parecer(commit=head, parecer="aprovado")
        self.autoria("docs/reviews/x.md", "node-backend")
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        self.assertIn(SUPERADO, saida.splitlines())

    def test_parecer_sem_ancora_segue_superado(self):
        self.portao_sem_declarar()
        self.gravar_parecer(commit="e" * 40)
        self.conferido_no_historico()
        self.assertIn(SUPERADO, self.linhas())

    def test_fora_da_etapa_de_codigo_nem_ancorado_nem_sem_peso(self):
        self.portao_sem_declarar()
        self.gravar_parecer()
        self.devops_chamado()
        self.selar_copia("exemplo-node-backend-2.md", {"Etapa: codigo": "Etapa: pr"}, selar=False)
        rc, saida = self.rodar("entrega", "--pedido", "exemplo", "--branch", "melhoria/x", "--etapa", "pr", "--so-leitura")
        for nome in ("docs/reviews/x.md", "docs/devops/x.md"):
            self.assertIn(f'escopo: fora do declarado no brief "{nome}"', saida)


class ParecerForaDaClasse(PareceresDaBranch):
    """ENTREGA-PARECER-FORA-DA-CLASSE: o parecer de um portão chamado que a classe não exige, da branch e do pedido, não é escopo."""

    def test_parecer_de_portao_que_a_classe_nao_exige_nao_e_escopo(self):
        self.devops_chamado()
        rc, saida = self.conferir()
        self.assertIn(SEM_PESO, saida)
        self.assertEqual(rc, 0, saida)

    def test_aprovado_sem_reprovado_antes_nao_e_escopo(self):
        self.devops_chamado(parecer="aprovado")
        rc, saida = self.conferir()
        self.assertIn(SEM_PESO, saida)
        self.assertEqual(rc, 0, saida)

    def assert_devops_fora(self):
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        self.assertIn('escopo: fora do declarado no brief "docs/devops/x.md"', saida.splitlines())

    def test_reprovado_trocado_por_aprovado_segue_fora(self):
        """Sondas S1 e S2 (segurança A1): o autor troca o reprovado do devops por aprovado, no mesmo commit ou num sha sem brief."""
        for commit in (None, "e" * 40):
            with self.subTest(commit=commit):
                self.devops_chamado()
                self.gravar_parecer("docs/devops", "revisao-devops", commit=commit, parecer="aprovado")
                self.assert_devops_fora()

    def test_parecer_sem_ancora_trazido_por_merge_segue_fora(self):
        """Sonda S4 (segurança A1): o parecer da própria branch com `commit:` fora de todo Revisar-sha, trazido de um ramo lateral."""
        self.portao_sem_declarar(papel="devops-engineer", arquivos="docs/devops/outro.md")
        self.git("switch", "-q", "-c", "lateral")
        self.gravar_parecer("docs/devops", "revisao-devops", commit="e" * 40)
        self.git("switch", "-q", "melhoria/x")
        self.git("-c", "user.email=a@b", "-c", "user.name=a", "merge", "-q", "--no-ff", "-m", "merge lateral", "lateral")
        self.assert_devops_fora()

    def test_reprovado_sob_aprovado_de_outro_brief_segue_fora(self):
        """O reprovado tirado pelo autor com o Revisar-sha de outro brief selado do portão (o veredito_trocado não vê: outro commit)."""
        self.devops_chamado()
        self.devops_chamado(revisar=self.git("rev-parse", "HEAD"), parecer="aprovado")
        self.assert_devops_fora()

    def test_reprovado_em_outro_arquivo_da_pasta_segue_fora(self):
        """O veredito_trocado lê a pasta: o reprovado do revisor em y.md e o aprovado do mesmo commit em x.md."""
        self.devops_chamado(nome="y")
        self.gravar_parecer("docs/devops", "revisao-devops", parecer="aprovado")
        self.assert_devops_fora()

    def test_reprovado_apagado_sob_aprovado_de_outro_nome_segue_fora(self):
        """Sonda S6 (segurança A3, volta 2): o reprovado do devops em x.md (brief 1); o brief 2 do devops selado com o Revisar-sha no
        head; o autor apaga o x.md e grava z.md aprovado com o commit do brief 2. O reprovado_na_branch lê a pasta, não só o nome."""
        self.devops_chamado()
        head = self.git("rev-parse", "HEAD")
        self.git("rm", "-q", "docs/devops/x.md")
        self.devops_chamado(revisar=head, parecer="aprovado", nome="z")
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        self.assertIn('escopo: fora do declarado no brief "docs/devops/z.md"', saida.splitlines())

    def reprovado(self, de=None, head="HEAD", aceitos=("exemplo",), branch="melhoria/x"):
        return fc.reprovado_na_branch(self.proj, de or self.base, head, "revisao-devops", branch, set(aceitos))

    def test_git_que_falha_conta_como_reprovado(self):
        self.devops_chamado(parecer="aprovado")
        self.assertFalse(self.reprovado())
        self.assertTrue(self.reprovado(de="f" * 40))

    def test_git_grep_ou_show_que_falha_conta_como_reprovado(self):
        """Volta 2: o `git grep` (código acima de 1) ou o `git show` de uma versão que falha conta como reprovado."""
        self.devops_chamado()
        git = fc.git
        for comando in ("grep", "show"):
            with self.subTest(comando=comando), mock.patch.object(
                    fc, "git", lambda raiz, *a, c=comando, **k: (128, "") if a[0] == c else git(raiz, *a, **k)):
                self.assertTrue(self.reprovado(aceitos=("outro",)))

    def test_intervalo_sem_parecer_nao_e_reprovado(self):
        """Volta 2: sem commit na pasta em `de..head`, nada é reprovado, nem o reprovado commitado antes de `de`."""
        self.devops_chamado()
        self.assertFalse(self.reprovado(de="HEAD"))

    def test_texto_sem_frontmatter_que_cita_reprovado_nao_conta(self):
        """Volta 2: o arquivo da pasta sem frontmatter que cita a palavra não é parecer (nem derruba a leitura)."""
        self.gravar("docs/devops/nota.md", "o parecer foi reprovado\n")
        self.git("add", "docs/devops/nota.md")
        self.commit("docs: nota")
        self.assertFalse(self.reprovado())

    def test_reprovado_de_outra_branch_ou_de_outro_pedido_nao_conta(self):
        """Volta 2: o reprovado da pasta só conta com `branch:` igual e `pedido:` aceito."""
        self.devops_chamado()
        self.assertTrue(self.reprovado())
        self.assertFalse(self.reprovado(branch="melhoria/y"))
        self.assertFalse(self.reprovado(aceitos=("outro",)))

    def test_portao_nao_chamado_segue_fora(self):
        for papel, commit in ((None, "e" * 40), ("tech-lead", "f" * 40)):  # sem brief nenhum; com brief só de outro papel
            with self.subTest(papel=papel):
                if papel:
                    self.portao_sem_declarar(papel=papel, arquivos="docs/devops/outro.md")
                self.gravar_parecer("docs/devops", "revisao-devops", commit=commit)
                self.assertIn('escopo: fora do declarado no brief "docs/devops/x.md"', self.linhas())

    def test_parecer_de_portao_exigido_segue_fora(self):
        self.portao_sem_declarar()
        self.gravar_parecer(commit="e" * 40)
        self.assertIn('escopo: fora do declarado no brief "docs/reviews/x.md"', self.linhas())

    def test_parecer_de_outra_branch_ou_de_outro_pedido_segue_fora(self):
        for campos in ({"branch": "melhoria/y"}, {"pedido": "outro"}):
            with self.subTest(**campos):
                self.devops_chamado(**campos)
                self.assertIn('escopo: fora do declarado no brief "docs/devops/x.md"', self.linhas())

    def test_parecer_sem_frontmatter_segue_fora(self):
        self.devops_chamado()
        self.gravar("docs/devops/x.md", "# parecer sem frontmatter\n")
        self.git("add", "docs/devops/x.md")
        self.commit("docs: sem frontmatter")
        self.assertIn('escopo: fora do declarado no brief "docs/devops/x.md"', self.linhas())

    def test_classe_que_exige_o_portao_mantem_fora(self):
        self.devops_chamado()
        caminho = self.proj / "docs/pedidos/exemplo.md"
        pedidos = [("exemplo", caminho, caminho.read_text(encoding="utf-8")), *fc.pedidos_que_se_reconhecem(self.proj, "exemplo", "melhoria/x")]
        sem_peso = lambda exigidos: fc.parecer_sem_peso(self.proj, self.base, "HEAD", "docs/devops/x.md", "revisao-devops", "melhoria/x",  # noqa: E731
                                                        "x", pedidos, lambda: exigidos)
        self.assertTrue(sem_peso(["review"]))
        self.assertFalse(sem_peso(["review", "revisao-devops"]))


class ReconheceParecerDeRelease(PareceresDaBranch):
    """ENTREGA-RECONHECE-PARECER-DE-RELEASE (parte do forge-check): o parecer do `release-<versão>` ancorado num brief selado do portão
    dele na mesma branch vale na entrega do pedido do código; o de outro pedido de código e o de outra branch, não."""

    def test_parecer_da_release_ancorado_vale_na_entrega_do_codigo(self):
        self.portao_sem_declarar(pedido=self.RELEASE)
        self.gravar_parecer(pedido=self.RELEASE)
        self.assertIn(ANCORADO, self.linhas())

    def test_parecer_de_outro_pedido_de_codigo_segue_fora(self):
        self.portao_sem_declarar(pedido="outro")
        self.gravar_parecer(pedido="outro")
        self.assertIn('escopo: fora do declarado no brief "docs/reviews/x.md"', self.linhas())

    def test_parecer_da_release_de_outra_branch_segue_fora(self):
        self.portao_sem_declarar(pedido=self.RELEASE)
        self.gravar_parecer(pedido=self.RELEASE, branch="melhoria/y")
        self.assertIn('escopo: fora do declarado no brief "docs/reviews/x.md"', self.linhas())

    def test_entrega_da_release_reconhece_so_o_pedido_com_codigo_na_branch(self):
        for pedido, etapa, branch in ((self.RELEASE, "codigo", "melhoria/x"), ("so-portao", "review", "melhoria/x"),
                                      ("outra-branch", "codigo", "melhoria/y")):
            self.gravar(f"docs/briefs/{pedido}-b1.md", f"Pedido: {pedido}\nBranch: {branch}   Base: develop\nEtapa: {etapa}\n\n## Objetivo\nx\n")
            self.gravar(f"docs/pedidos/{pedido}.md", f"---\nid: {pedido}\n---\n# {pedido}\n\n## Histórico\n")
        self.assertEqual([p for p, _, _ in fc.pedidos_que_se_reconhecem(self.proj, self.RELEASE, "melhoria/x")], ["exemplo"])
        self.assertEqual([p for p, _, _ in fc.pedidos_que_se_reconhecem(self.proj, "exemplo", "melhoria/x")], [self.RELEASE])


if __name__ == "__main__":
    unittest.main()
