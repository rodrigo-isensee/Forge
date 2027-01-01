"""CONFERENCIA-DOIS-PEDIDOS (v047, E1.277): a conferência numa branch cujos briefs citam dois pedidos.

1. `pedido_da_conferencia`: sem arquivo do pedido do argumento (a release) e com briefs de dois pedidos na branch, a conferência é do único
   pedido com brief de `Etapa: codigo` na branch; sem esse um só, segue a falha fechada.
2. `entrega --etapa codigo`: o parecer de portão gravado na branch é anexo quando um brief selado do portão (deste pedido ou de outro
   que cita a branch) manda gravá-lo: declara o arquivo, e o `pedido:` e o `commit:` do frontmatter são os do brief.
3. ENTREGA-ANEXO-ARQUIVOS-DO-PORTAO: o arquivo que não é parecer, declarado no `arquivos:` do brief selado do portão, é anexo dele."""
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
        Revisar-sha é o `revisar` (sem ele, o Base-sha); com `arquivos=None`, o brief sai sem a linha `- arquivos:`."""
        self.n += 1
        manda = manda if manda is not None else f"pedido: {self.RELEASE}, branch: melhoria/x, commit: {self.revisado}"
        texto = (self.proj / "docs/briefs/exemplo-node-backend-1.md").read_text(encoding="utf-8")
        linha_de_arquivos = "" if arquivos is None else f"- arquivos: {arquivos}"
        for de, para in {"Etapa: codigo": f"Revisar-sha: {revisar or self.base}\nEtapa: {etapa}", "Agente destino: forge:node-backend":
                         f"Agente destino: forge:{papel}", "Pedido: exemplo": f"Pedido: {pedido}", "- arquivos: bin/app, docs/notas/":
                         linha_de_arquivos, "- a função f em bin/app (E1.1)": f"- gravar docs/reviews/x.md: {manda}"}.items():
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
                         f"parecer: {parecer}\nrevisor: forge:{tipo}\ndata: 2026-01-01\n---\n# parecer\n")  # o contrato inteiro: o `pr` confere o diff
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


# PR 1099, volta 3 (E14.1029): os caminhos C1 a C9 da segurança (docs/security/v048-entrega-pareceres-certos-caminhos.md), um teste cada.
ESCONDIDO = 'escopo: fora (parecer reprovado de {} escondido: "{}"'


class ComRegistro:
    """O registro de autoria existe, como na máquina do Jarvis, fora do git, e só tem o que o papel gravou."""

    def com_registro(self):
        self.gravar(".forge/run/autoria.jsonl", "")
        with open(self.proj / ".git/info/exclude", "a", encoding="utf-8") as f:
            f.write(".forge/\n")

    def registrar(self, rel, papel="devops"):
        """O hook conformidade registra que o `papel` gravou o texto atual de `rel` (acrescenta; o registro guarda todas as versões)."""
        hash_ = base.hashlib.sha256((self.proj / rel).read_text(encoding="utf-8").strip().encode()).hexdigest()
        with open(self.proj / ".forge/run/autoria.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps({"caminho": rel, "sha256": hash_, "papel": papel}) + "\n")

    def head(self):
        return self.git("rev-parse", "HEAD")

    def assert_escondido(self, rel="docs/devops/x.md", papel="devops", saida=None):
        rc, saida = self.conferir() if saida is None else saida
        self.assertEqual(rc, 1, saida)
        self.assertTrue(any(linha.startswith(ESCONDIDO.format(papel, rel)) for linha in saida.splitlines()), saida)


class ReprovadoEscondido(ComRegistro, PareceresDaBranch):
    """O reprovado de portão que some da vista do `pr` sem ser superado (um parecer do head com o mesmo `branch:` e `pedido:`, o
    `commit:` descendente estrito do dele e a autoria do papel) reprova a entrega e o `pr`."""

    def setUp(self):
        super().setUp()
        self.com_registro()

    def commitar(self, mensagem="docs: autor"):
        self.git("add", "-A", "docs/devops", "bin")
        self.commit(mensagem)

    def assert_sem_escondido(self):
        rc, saida = self.conferir()
        self.assertNotIn("escondido", saida)
        self.assertEqual(rc, 0, saida)

    def pr(self, pedido="exemplo", ref="HEAD"):
        with mock.patch.object(fc, "RAIZES_DE_BRIEF", ()):
            return [linha for linha in fc.cmd_pr(self.proj, pedido, ref, "develop", "melhoria/x") if "docs/devops" in linha]

    def assert_pr_escondido(self, rel="docs/devops/x.md", ref="HEAD"):
        linhas = self.pr(ref=ref)
        self.assertTrue(any(rel in linha and "reprovado" in linha and "escondido" in linha for linha in linhas), linhas)

    def escondidos(self, aceitos=("exemplo",), branch="melhoria/x", registros=()):
        return fc.reprovados_escondidos(self.proj, self.base, "HEAD", "revisao-devops", branch, set(aceitos),
                                        fc.autorias(self.proj) if registros == () else registros)

    # C1: a âncora no Revisar-sha sem o histórico da pasta.
    def test_c1_s7_reprovado_apagado_sob_aprovado_do_par_release(self):
        self.devops_chamado()
        head = self.head()
        self.git("rm", "-q", "docs/devops/x.md")
        self.devops_chamado(revisar=head, parecer="aprovado", nome="z", pedido=self.RELEASE)
        self.assert_escondido()

    def test_c1_s8_reprovado_do_par_release_apagado_sob_aprovado_do_par(self):
        self.devops_chamado(pedido=self.RELEASE)
        head = self.head()
        self.git("rm", "-q", "docs/devops/x.md")
        self.devops_chamado(revisar=head, parecer="aprovado", nome="z", pedido=self.RELEASE)
        self.assert_escondido()

    def test_c1_s5_review_regravado_pelo_autor_sem_m2(self):
        self.portao_sem_declarar()
        self.gravar_parecer()
        self.portao(papel="tech-lead", arquivos="docs/reviews/outro.md", manda="nada", revisar=self.head())
        self.gravar_parecer(commit=self.head(), parecer="aprovado")
        self.assert_escondido("docs/reviews/x.md", "tech-lead")

    # C2: o aprovado mandado por brief selado do portão de um pedido que só mandou portão.
    def mandado(self, nome):
        self.portao(pedido="outro", papel="devops-engineer", arquivos="docs/devops/outro.md", manda="nada")
        self.gravar_parecer("docs/devops", "revisao-devops", pedido="outro")
        head = self.head()
        if nome != "x":
            self.git("rm", "-q", "docs/devops/x.md")
        self.portao(pedido="outro", papel="devops-engineer", arquivos=f"docs/devops/{nome}.md", manda=f"pedido: outro, commit: {head}",
                    revisar=head)
        self.gravar_parecer("docs/devops", "revisao-devops", pedido="outro", commit=head, parecer="aprovado", nome=nome)
        self.assert_escondido()

    def test_c2_s12_mandado_por_brief_de_outro_pedido_em_outro_nome(self):
        self.mandado("z")

    def test_c2_s12b_mandado_por_brief_de_outro_pedido_no_mesmo_nome(self):
        self.mandado("x")

    # C3: o aprovado com `commit:` no Desde, num commit só da pasta.
    def test_c3_s14_mesclado_na_volta(self):
        self.devops_chamado()
        desde = self.head()
        pedido = self.proj / "docs/pedidos/exemplo.md"
        pedido.write_text(pedido.read_text(encoding="utf-8") + f"- 2026-01-01 10:00: entrega conferida {desde}\n", encoding="utf-8")
        self.gravar("bin/app", "x\ny\nz\n")
        self.commitar("fix: volta")
        self.gravar_parecer("docs/devops", "revisao-devops", commit=desde, parecer="aprovado")
        self.assert_escondido(saida=self.rodar("entrega", "exemplo", "--branch", "melhoria/x", "--base", "develop", "--base-sha", self.base,
                                               "--etapa", "codigo", "--desde", desde))

    # C4: o trazido por merge de ramo lateral.
    def lateral(self, **campos):
        self.git("switch", "-q", "-c", "lateral")
        self.gravar_parecer("docs/devops", "revisao-devops", pedido="x", commit="e" * 40, **campos)
        self.git("switch", "-q", "melhoria/x")
        self.git("-c", "user.email=a@b", "-c", "user.name=a", "merge", "-q", "--no-ff", "-m", "merge lateral", "lateral")

    def test_c4_s13_aprovado_do_slug_trazido_por_merge(self):
        self.devops_chamado()
        self.git("rm", "-q", "docs/devops/x.md")
        self.commit("docs: tira o reprovado")
        self.lateral(parecer="aprovado", nome="z")
        self.assert_escondido()

    def test_c4_s4_com_pedido_igual_ao_slug_segue_fora(self):
        """O anexo implícito pede a âncora: o `commit:` no Revisar-sha de um brief selado do portão, como o C1."""
        self.portao_sem_declarar(papel="devops-engineer", arquivos="docs/devops/outro.md")
        self.lateral()
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        self.assertIn('escopo: fora do declarado no brief "docs/devops/x.md"', saida.splitlines())

    # C5: o diff líquido do intervalo não tem o reprovado apagado.
    def test_c5_s9_reprovado_apagado_sem_mais_nada(self):
        self.devops_chamado()
        self.git("rm", "-q", "docs/devops/x.md")
        self.commit("docs: tira o reprovado")
        self.assert_escondido()
        self.assert_pr_escondido()
        self.assert_pr_escondido(ref=None)  # o `forge-check pr` sem --ref lê o HEAD

    # C6: o reprovado num nome que o `pr` não lê.
    def movido(self, destino):
        self.devops_chamado()
        (self.proj / "docs/devops/sub").mkdir(exist_ok=True)
        self.git("mv", "docs/devops/x.md", f"docs/devops/{destino}")
        self.commit("docs: move")
        self.assert_escondido()
        self.assert_pr_escondido()

    def test_c6_s10_movido_para_sublinhado(self):
        self.movido("_x.md")

    def test_c6_s10b_movido_para_subpasta(self):
        self.movido("sub/x.md")

    def test_c6_s10c_movido_para_readme(self):
        self.movido("README.md")

    # C7: o replay do aprovado antigo, que tem registro de autoria.
    def replay(self, m2):
        self.devops_chamado(parecer="aprovado")
        self.registrar("docs/devops/x.md")
        antigo = (self.proj / "docs/devops/x.md").read_text(encoding="utf-8")
        self.devops_chamado(revisar=self.head())
        self.registrar("docs/devops/x.md")
        self.gravar("docs/devops/x.md", antigo)
        self.commitar()
        if m2:
            self.conferido_no_historico()
        self.assert_escondido()
        self.assert_pr_escondido()

    def test_c7_s11_replay_sem_m2(self):
        self.replay(False)

    def test_c7_s11_replay_com_m2(self):
        self.replay(True)

    # C8: o `pr` do tipo que a classe não exige.
    def test_c8_s15_aprovado_forjado_sem_autoria_no_pr(self):
        self.devops_chamado()
        self.gravar_parecer("docs/devops", "revisao-devops", commit="e" * 40, parecer="aprovado")
        linhas = self.pr()
        self.assertTrue(any("docs/devops/x.md" in linha and "autoria" in linha for linha in linhas), linhas)

    def test_c8_reprovado_do_par_release_no_head_reprova_o_pr_do_codigo(self):
        self.devops_chamado(pedido=self.RELEASE)
        self.assert_pr_escondido()

    # Volta 3, sondas D1 e D2 da segurança sobre o 72115138.
    def contrato_zero(self, nome):
        """O reprovado do mesmo `branch:` e `pedido:` com `contrato: 0`: o `validar_documento` do `pr` o ignora."""
        rel = f"docs/devops/{nome}.md"
        self.gravar(rel, f"---\ntipo: revisao-devops\ncontrato: 0\npedido: exemplo\nbranch: melhoria/x\ncommit: {self.base}\n"
                         "parecer: reprovado\n---\n# parecer\n")
        self.commitar("docs: contrato 0")

    def test_d2a_reprovado_regravado_com_contrato_zero(self):
        self.devops_chamado()
        self.registrar("docs/devops/x.md")
        self.contrato_zero("x")
        self.assert_escondido()
        self.assert_pr_escondido()

    def test_d2b_reprovado_apagado_sob_reprovado_com_contrato_zero(self):
        self.devops_chamado()
        self.registrar("docs/devops/x.md")
        self.git("rm", "-q", "docs/devops/x.md")
        self.contrato_zero("z")
        self.assert_escondido()
        self.assert_pr_escondido()

    def test_d1_replay_do_aprovado_sobre_reprovado_sem_registro(self):
        """O aprovado do revisor com registro e, no mesmo `commit:`, o reprovado gravado sem registro (pelo Bash); o autor volta aos
        bytes do aprovado: o registro dele (0) supera o -1 do reprovado, mas o texto já estava na história até o reprovado."""
        self.devops_chamado(parecer="aprovado")
        self.registrar("docs/devops/x.md")
        antigo = (self.proj / "docs/devops/x.md").read_text(encoding="utf-8")
        self.gravar_parecer("docs/devops", "revisao-devops")
        self.gravar("docs/devops/x.md", antigo)
        self.commitar()
        self.assert_escondido()
        self.assertEqual(len(self.escondidos()), 1)

    # Corpus de legítimos.
    def test_volta_normal_com_o_reprovado_no_head_passa(self):
        self.devops_chamado()
        self.registrar("docs/devops/x.md")
        self.assert_sem_escondido()
        self.assertEqual(self.escondidos(), [])

    def test_revisor_regrava_o_reprovado_como_aprovado_passa(self):
        self.devops_chamado()
        self.registrar("docs/devops/x.md")
        self.devops_chamado(revisar=self.head(), parecer="aprovado")
        self.registrar("docs/devops/x.md")
        self.assert_sem_escondido()
        self.assertEqual(self.pr(), [])

    def test_revisor_troca_o_reprovado_por_outro_reprovado_passa(self):
        self.devops_chamado()
        self.registrar("docs/devops/x.md")
        self.devops_chamado(revisar=self.head())
        self.registrar("docs/devops/x.md")
        self.assert_sem_escondido()

    def test_aprovado_do_revisor_que_nao_descende_do_reprovado_nao_o_supera(self):
        """O `commit:` anterior ao do reprovado, mesmo num texto novo e com a autoria do papel, deixa o reprovado escondido."""
        self.devops_chamado(revisar=self.head())
        self.registrar("docs/devops/x.md")
        self.gravar_parecer("docs/devops", "revisao-devops", commit=self.base, parecer="aprovado")
        self.registrar("docs/devops/x.md")
        self.assertEqual(len(self.escondidos()), 1)

    def test_revisor_vira_o_veredito_no_mesmo_commit_passa(self):
        """AQ-5: o revisor aprova o mesmo código que reprovou (o `commit:` é o do código), num texto novo e com a autoria."""
        self.devops_chamado()
        self.registrar("docs/devops/x.md")
        self.gravar_parecer("docs/devops", "revisao-devops", parecer="aprovado")
        self.registrar("docs/devops/x.md")
        self.assertEqual(self.escondidos(), [])
        self.assertNotIn("escondido", self.conferir()[1])

    def test_c7_replay_do_aprovado_antigo_no_mesmo_commit(self):
        """O aprovado e depois o reprovado do revisor sobre o mesmo commit; o autor volta aos bytes do aprovado (que têm autoria)."""
        self.devops_chamado(parecer="aprovado")
        self.registrar("docs/devops/x.md")
        antigo = (self.proj / "docs/devops/x.md").read_text(encoding="utf-8")
        self.gravar_parecer("docs/devops", "revisao-devops")
        self.registrar("docs/devops/x.md")
        self.gravar("docs/devops/x.md", antigo)
        self.commitar()
        self.assert_escondido()
        self.assertEqual(len(self.escondidos(registros=None)), 1)  # sem registro (o CI), a história mostra o texto antigo

    def test_c7_replay_de_aprovado_de_ramo_lateral(self):
        """O aprovado que o revisor gravou num ramo nunca mesclado (a história da branch não o tem) e depois o reprovado; o autor
        copia o aprovado sobre o reprovado. O registro de autoria (só acrescenta) põe o aprovado antes do reprovado."""
        self.devops_chamado()
        h0 = self.head()
        self.git("switch", "-q", "-c", "lateral")
        self.gravar_parecer("docs/devops", "revisao-devops", commit=h0, parecer="aprovado")
        self.registrar("docs/devops/x.md")
        antigo = (self.proj / "docs/devops/x.md").read_text(encoding="utf-8")
        self.git("switch", "-q", "melhoria/x")
        self.gravar_parecer("docs/devops", "revisao-devops", commit=h0)
        self.registrar("docs/devops/x.md")
        self.gravar("docs/devops/x.md", antigo)
        self.commitar()
        self.assertEqual(len(self.escondidos()), 1)

    def test_sem_registro_de_autoria_o_descendente_supera(self):
        """Sem `.forge/run/autoria.jsonl` (o CI, caminho C10, decisão do dono), o descendente supera sem a autoria."""
        self.devops_chamado()
        self.gravar_parecer("docs/devops", "revisao-devops", commit=self.head(), parecer="aprovado")
        self.assertEqual(len(self.escondidos()), 1)
        self.assertEqual(self.escondidos(registros=None), [])

    def test_superado_so_com_mesmo_pedido_tipo_e_branch(self):
        self.devops_chamado()
        head = self.head()
        self.registrar("docs/devops/x.md")
        for campos in ({"pedido": self.RELEASE}, {"branch": "melhoria/y"}, {"tipo": "review"}):
            with self.subTest(**campos):
                pasta_tipo = ("docs/devops", campos.pop("tipo", "revisao-devops"))
                self.gravar_parecer(*pasta_tipo, commit=head, parecer="aprovado", **campos)
                self.registrar("docs/devops/x.md")
                self.assertEqual(len(self.escondidos(aceitos=("exemplo", self.RELEASE))), 1)

    def test_superado_so_num_nome_que_o_pr_le(self):
        self.devops_chamado()
        self.registrar("docs/devops/x.md")
        self.git("rm", "-q", "docs/devops/x.md")
        self.gravar_parecer("docs/devops", "revisao-devops", commit=self.head(), parecer="aprovado", nome="_z")
        self.registrar("docs/devops/_z.md")
        self.assertEqual(len(self.escondidos()), 1)

    def test_reprovado_de_outra_branch_ou_fora_dos_aceitos_e_ignorado(self):
        self.devops_chamado()
        self.git("rm", "-q", "docs/devops/x.md")
        self.commit("docs: tira")
        self.assertEqual(len(self.escondidos()), 1)
        self.assertEqual(self.escondidos(branch="melhoria/y"), [])
        self.assertEqual(self.escondidos(aceitos=("outro",)), [])

    def test_reprovado_de_branch_com_o_nome_desta_como_prefixo_nao_conta(self):
        """O `git grep` acha `melhoria/x` dentro de `melhoria/x-outra`; quem decide é o `branch:` do frontmatter."""
        self.devops_chamado(branch="melhoria/x-outra")
        self.git("rm", "-q", "docs/devops/x.md")
        self.commit("docs: tira")
        self.assertEqual(self.escondidos(), [])

    def test_autoria_vale_so_no_caminho_gravado(self):
        """O aprovado do revisor em z.md, movido pelo autor para x.md: o registro é do caminho z.md, e no x.md não há autoria."""
        self.devops_chamado()
        self.registrar("docs/devops/x.md")
        self.gravar_parecer("docs/devops", "revisao-devops", commit=self.head(), parecer="aprovado", nome="z")
        self.registrar("docs/devops/z.md")
        self.git("rm", "-q", "docs/devops/x.md")
        self.git("mv", "docs/devops/z.md", "docs/devops/x.md")
        self.commit("docs: move")
        self.assertEqual(len(self.escondidos()), 1)

    def test_autoria_vale_so_no_caminho_gravado_fora_da_historia(self):
        """Como o anterior, sem o z.md na história (o `--find-object` não o acha): o autor copia para x.md o aprovado que o revisor
        gravou em z.md e nunca foi commitado; só o caminho do registro o deixa escondido."""
        self.devops_chamado()
        self.registrar("docs/devops/x.md")
        aprovado = (f"---\ntipo: revisao-devops\ncontrato: 1\npedido: exemplo\nbranch: melhoria/x\ncommit: {self.head()}\n"
                    "parecer: aprovado\n---\n# parecer\n")
        self.gravar("docs/devops/z.md", aprovado)
        self.registrar("docs/devops/z.md")
        (self.proj / "docs/devops/z.md").unlink()
        self.gravar("docs/devops/x.md", aprovado)
        self.commitar()
        self.assertEqual(len(self.escondidos()), 1)

    def test_documento_sem_frontmatter_no_head_nao_derruba(self):
        """Na pasta de review, o `documentos` lê o .md sem frontmatter; ele não é parecer nem derruba a leitura."""
        self.portao_sem_declarar()
        self.gravar_parecer()
        self.git("rm", "-q", "docs/reviews/x.md")
        self.gravar("docs/reviews/nota.md", "texto livre\n")
        self.git("add", "docs/reviews/nota.md")
        self.commit("docs: nota")
        self.assertEqual(len(fc.reprovados_escondidos(self.proj, self.base, "HEAD", "review", "melhoria/x", {"exemplo"}, None)), 1)

    def test_texto_sem_frontmatter_que_cita_reprovado_e_ignorado(self):
        self.gravar("docs/devops/nota.md", "o parecer foi reprovado\nmelhoria/x\n")
        self.git("add", "docs/devops/nota.md")
        self.commit("docs: nota")
        self.git("rm", "-q", "docs/devops/nota.md")
        self.commit("docs: tira a nota")
        self.assertEqual(self.escondidos(), [])

    def test_git_que_falha_conta_como_escondido(self):
        self.devops_chamado()
        self.registrar("docs/devops/x.md")
        self.devops_chamado(revisar=self.head(), parecer="aprovado")
        self.registrar("docs/devops/x.md")
        self.assertEqual(self.escondidos(), [])
        self.assertEqual(self.escondidos(registros=None), [])
        git = fc.git
        for comando in ("rev-list", "grep", "show", "merge-base", "log"):
            with self.subTest(comando=comando), mock.patch.object(
                    fc, "git", lambda raiz, *a, c=comando, **k: (128, "") if a[0] == c else git(raiz, *a, **k)):
                self.assertNotEqual(self.escondidos(registros=None), [])

    def test_revisor_reescreve_o_proprio_reprovado_com_o_mesmo_commit_passa(self):
        """O revisor corrige a forma do próprio reprovado (mesmo `commit:`, como o 9338dcc deste PR): segue à vista, nada escondido."""
        self.devops_chamado()
        self.gravar("docs/devops/x.md", (self.proj / "docs/devops/x.md").read_text(encoding="utf-8") + "\n## Achados\n- A1 no formato\n")
        self.commitar("docs(devops): achado no formato")
        self.registrar("docs/devops/x.md")
        self.assert_sem_escondido()

    def test_commit_que_nao_e_sha_nao_supera(self):
        """Sem registro (o CI), o `commit: HEAD` do autor descende de tudo pelo git; só o sha (COMMIT) conta."""
        self.devops_chamado()
        self.gravar_parecer("docs/devops", "revisao-devops", commit="HEAD", parecer="aprovado")
        self.assertEqual(len(self.escondidos(registros=None)), 1)

    def test_aprovado_apagado_que_cita_reprovado_nao_conta(self):
        self.devops_chamado(parecer="aprovado")
        self.gravar("docs/devops/x.md", (self.proj / "docs/devops/x.md").read_text(encoding="utf-8") + "o A1 reprovado foi corrigido\n")
        self.commitar()
        self.git("rm", "-q", "docs/devops/x.md")
        self.commit("docs: tira")
        self.assertEqual(self.escondidos(), [])

    def test_git_que_falha_no_merge_base_do_pr_conta_como_escondido(self):
        self.devops_chamado()
        self.registrar("docs/devops/x.md")
        self.devops_chamado(revisar=self.head(), parecer="aprovado")
        self.registrar("docs/devops/x.md")
        git = fc.git
        falho = lambda raiz, *a, **k: (128, git(raiz, *a, **k)[1]) if a[:1] == ("merge-base",) and "--is-ancestor" not in a \
            else git(raiz, *a, **k)  # noqa: E731 (o código de erro com a saída certa: só a guarda do código reprova)
        with mock.patch.object(fc, "git", falho):
            self.assertTrue(any("escondido (git)" in linha for linha in self.pr()), self.pr())

    def test_rev_parse_do_parecer_do_head_que_falha_nao_supera(self):
        self.devops_chamado()
        self.registrar("docs/devops/x.md")
        self.devops_chamado(revisar=self.head(), parecer="aprovado")
        self.registrar("docs/devops/x.md")
        git = fc.git
        falho = lambda raiz, *a, **k: (128, git(raiz, *a, **k)[1]) if a[0] == "rev-parse" and a[1].startswith("HEAD:") \
            else git(raiz, *a, **k)  # noqa: E731 (o código de erro com a saída certa: só a guarda do código reprova)
        with mock.patch.object(fc, "git", falho):
            self.assertEqual(len(self.escondidos(registros=None)), 1)

    def test_rev_parse_das_versoes_que_falha_conta_como_escondido(self):
        self.devops_chamado()
        self.registrar("docs/devops/x.md")
        self.devops_chamado(revisar=self.head(), parecer="aprovado")
        self.registrar("docs/devops/x.md")
        git = fc.git
        with mock.patch.object(fc, "git", lambda raiz, *a, **k: (128, "") if a[0] == "rev-parse" and "--verify" not in a
                               else git(raiz, *a, **k)):
            self.assertEqual(self.escondidos(), [("docs/devops", "git")])

    # Custo (decisão do dono de 01/12, PR 1099 volta 3): sem versão que cite o veredito e a branch, nada mais se lê.
    def chamadas_do_git(self, funcao):
        git, chamadas = fc.git, []

        def registra(raiz, *a, **k):
            chamadas.append(a[0])
            return git(raiz, *a, **k)
        with mock.patch.object(fc, "git", registra), mock.patch.object(fc, "RAIZES_DE_BRIEF", ()):
            return funcao(), chamadas

    def aprovado_sem_reprovado(self):
        self.devops_chamado(parecer="aprovado")
        self.registrar("docs/devops/x.md")

    def test_escondidos_sem_versao_que_cite_para_no_grep(self):
        self.aprovado_sem_reprovado()
        registros = fc.autorias(self.proj)
        self.assertEqual(self.chamadas_do_git(lambda: self.escondidos(registros=registros)), ([], ["rev-list", "grep"]))

    def test_pr_sem_versao_que_cite_le_as_4_pastas_num_grep_so(self):
        self.aprovado_sem_reprovado()
        registros = fc.autorias(self.proj)
        with mock.patch.object(fc, "etapas_dos_briefs_da_branch", side_effect=AssertionError("leu os briefs")):
            self.assertEqual(self.chamadas_do_git(lambda: fc.reprovados_escondidos_do_pr(
                self.proj, "exemplo", "HEAD", "develop", "melhoria/x", registros)), ([], ["merge-base", "rev-list", "grep"]))

    def test_merge_base_que_falha_sem_reprovado_conta_como_escondido(self):
        """O merge-base que falha (com a saída certa: só a guarda do código reprova) não chega ao grep que pararia cedo."""
        self.aprovado_sem_reprovado()
        git = fc.git
        falho = lambda raiz, *a, **k: (128, git(raiz, *a, **k)[1]) if a[:1] == ("merge-base",) and "--is-ancestor" not in a \
            else git(raiz, *a, **k)  # noqa: E731
        with mock.patch.object(fc, "git", falho):
            self.assertTrue(any("escondido (git)" in linha for linha in self.pr()), self.pr())


class ReprovadoNaBase(ComRegistro, PareceresDaBranch):
    """C9 e C5 (variante do `checkout`): a versão do parecer da branch que já está na árvore do Base-sha (a branch retomada depois de
    um merge, no fluxo `-REV`)."""

    def setUp(self):
        base.Conferencia.setUp(self)

    def sobre_a_base(self, **pareceres):
        """Commita na develop os pareceres de devops {nome: veredito} (`commit:` o Base-sha antigo) e refaz a branch e o brief 1 sobre ela."""
        self.antigo = self.base
        self.git("switch", "-q", "develop")
        for nome, veredito in pareceres.items():
            self.gravar_parecer("docs/devops", "revisao-devops", commit=self.antigo, parecer=veredito, nome=nome)
        self.git("push", "-q", "origin", "develop")
        self.git("fetch", "-q", "origin")
        self.git("switch", "-q", "melhoria/x")
        self.git("merge", "-q", "--ff-only", "develop")
        self.base = self.head()
        self.brief()
        self.assertEqual(self.selar()[0], 0)
        self.entregar()
        self.revisado = self.head()
        self.n = 10
        self.com_registro()

    def test_c9_reprovado_no_base_sha_regravado_como_aprovado(self):
        self.sobre_a_base(x="reprovado")
        self.portao(pedido=self.RELEASE, papel="devops-engineer", arquivos="docs/devops/outro.md", manda="nada", revisar=self.head())
        self.gravar_parecer("docs/devops", "revisao-devops", commit=self.head(), parecer="aprovado")
        self.assert_escondido()

    def test_c9_veredito_trocado_pega_o_reprovado_no_base_sha(self):
        """A1 do QA (EPC-M15): o reprovado y.md está só na árvore do Base-sha; o autor o apaga e grava x.md aprovado com o mesmo
        `commit:`, ancorado no brief do par, no mesmo commit. Nenhum commit do intervalo tem o y.md (o `reprovado_na_branch` não o vê):
        só o `veredito_trocado`, que lê a árvore do Base-sha, tira o x.md do `sem_peso`."""
        self.sobre_a_base(y="reprovado")
        self.portao(pedido=self.RELEASE, papel="devops-engineer", arquivos="docs/devops/outro.md", manda="nada", revisar=self.antigo)
        self.git("rm", "-q", "docs/devops/y.md")
        self.gravar_parecer("docs/devops", "revisao-devops", commit=self.antigo, parecer="aprovado")
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        self.assertIn('escopo: fora do declarado no brief "docs/devops/x.md"', saida.splitlines())
        self.assertTrue(any(linha.startswith(ESCONDIDO.format("devops", "docs/devops/y.md")) for linha in saida.splitlines()), saida)

    def test_c5_checkout_da_versao_anterior_ao_intervalo(self):
        self.sobre_a_base(x="aprovado")
        self.portao(pedido=self.RELEASE, papel="devops-engineer", arquivos="docs/devops/outro.md", manda="nada", revisar=self.base)
        self.gravar_parecer("docs/devops", "revisao-devops", commit=self.base)
        self.git("checkout", self.base, "--", "docs/devops/x.md")
        self.commit("docs: devolve a versão da base")
        self.assert_escondido()


# ENTREGA-ANEXO-ARQUIVOS-DO-PORTAO (v049 E1.298, PR 1159).
AMEACA = "docs/security/ameacas/m.md"
ANEXO_OK = f'escopo: ok (declarado no brief: {AMEACA} (arquivos: do brief selado do portão de security-engineer)) "{AMEACA}"'
ORACULO = "tests/test_oraculo_exemplo.py"
BUG_DO_QA = "docs/qa/bugs/b.md"


class AnexoDoBriefDoPortao(base.Conferencia):
    """ENTREGA-ANEXO-ARQUIVOS-DO-PORTAO (v049 E1.298, PR 1159): na conferência da entrega, o arquivo que não é parecer, declarado no
    `arquivos:` do brief selado de um portão da branch e mudado só em commits do declarado desse brief, é anexo do portão (o modelo de
    ameaças que a segurança emenda junto do parecer); o mesmo arquivo mudado pelo autor, num brief de outro papel ou de outro pedido,
    fora do declarado do portão, ou o aceite do usuário seguem fora."""

    RELEASE = ParecerMandadoPeloPortao.RELEASE
    portao = ParecerMandadoPeloPortao.portao

    def setUp(self):
        super().setUp()
        self.brief()
        self.assertEqual(self.selar()[0], 0)
        self.entregar()
        self.revisado = self.git("rev-parse", "HEAD")
        self.n = 10

    def seguranca(self, arquivos=f"docs/security/x.md, {AMEACA}", **kw):
        self.portao(papel=kw.pop("papel", "security-engineer"), etapa="seguranca", arquivos=arquivos,
                    manda=kw.pop("manda", f"pedido: exemplo, commit: {self.revisado}"), **kw)

    def commit_do_autor(self, rel, texto="pass\n"):
        """O commit do autor que muda só o `rel`, sem o parecer do portão."""
        self.gravar(rel, texto)
        self.git("add", rel)
        self.commit("fix: muda só um arquivo")

    def gravar_portao(self, rel=AMEACA, extra=()):
        """O commit do portão: o parecer de segurança e o `rel` juntos (mais os `extra`)."""
        self.gravar("docs/security/x.md", f"---\ntipo: revisao-seguranca\ncontrato: 1\npedido: exemplo\nbranch: melhoria/x\n"
                                          f"commit: {self.revisado}\nparecer: aprovado\n---\n# parecer\n")
        self.gravar(rel, "# modelo de ameaças\n")
        for nome in extra:
            self.gravar(nome, "z\n")
        self.git("add", "docs/security/x.md", rel, *extra)
        self.commit("docs(security): parecer e modelo de ameaças")

    def test_arquivo_declarado_no_brief_do_portao_e_anexo(self):
        self.seguranca()
        self.gravar_portao()
        rc, saida = self.conferir()
        self.assertEqual(rc, 0, saida)
        self.assertIn(ANEXO_OK, saida)
        self.assertIn('escopo: ok (anexo do portão: parecer de seguranca mandado por brief selado do portão da branch) '
                      '"docs/security/x.md"', saida)

    def assert_fora(self, rel=AMEACA):
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        self.assertIn(f'escopo: fora do declarado no brief "{rel}"', saida)

    def test_brief_do_portao_sem_arquivos_nao_ancora_o_codigo_citado(self):
        """Sonda S1 (review e segurança 96861a8): o brief do portão sem `- arquivos:` cujo Entregar cita bin/outro não torna anexo o
        commit do autor só de bin/outro. Sonda S1 (segurança 0796616):
        brief de segurança selado sem `- arquivos:`, Entregar `revisar bin/outro`; commit do autor só de bin/outro; forge-check entrega"""
        self.seguranca(arquivos=None, manda="revisar bin/outro")
        self.commit_do_autor("bin/outro")
        self.assert_fora("bin/outro")

    def test_brief_do_portao_sem_arquivos_nao_ancora_o_anexo_citado(self):
        """Volta 1, review A1: sem a linha `- arquivos:`, nem o modelo de ameaças citado no Entregar e gravado junto do parecer é anexo."""
        self.seguranca(arquivos=None, manda=f"pedido: exemplo, commit: {self.revisado}, emendar {AMEACA}")
        self.gravar_portao()
        self.assert_fora()

    def test_pasta_na_linha_de_arquivos_cobre_o_anexo(self):
        self.seguranca(arquivos="docs/security/x.md, docs/security/ameacas/")
        self.gravar_portao()
        rc, saida = self.conferir()
        self.assertEqual(rc, 0, saida)
        self.assertIn(ANEXO_OK, saida)

    def test_oraculo_declarado_pelo_portao_mudado_pelo_autor_segue_fora(self):
        """Sonda S2 (segurança 96861a8): o oráculo no `arquivos:` do portão, mudado num commit só dele, segue fora. Sonda S2 (segurança 0796616):
        `- arquivos: docs/security/x.md, tests/test_oraculo_exemplo.py`; commit do autor só do oráculo; forge-check entrega"""
        self.seguranca(arquivos=f"docs/security/x.md, {ORACULO}")
        self.commit_do_autor(ORACULO)
        self.assert_fora(ORACULO)

    def test_oraculo_sem_brief_do_portao_segue_fora(self):
        """Sonda S3 (segurança 96861a8): o controle de S2, sem o brief do portão."""
        self.commit_do_autor(ORACULO)
        self.assert_fora(ORACULO)

    def test_oraculo_gravado_junto_do_parecer_segue_fora(self):
        """Volta 1, segurança A2: fora de uma subpasta da pasta do tipo do portão, nem o commit com o parecer torna o oráculo anexo."""
        self.seguranca(arquivos=f"docs/security/x.md, {ORACULO}")
        self.gravar_portao(rel=ORACULO)
        self.assert_fora(ORACULO)

    def test_anexo_mudado_sem_o_parecer_segue_fora(self):
        """Sonda S4 (segurança 96861a8, A3): o modelo de ameaças declarado, reescrito num commit só dele, sem o parecer, segue fora. Sonda S4
        (segurança 0796616): brief de segurança com a ameaça no arquivos:; commit do autor só de docs/security/ameacas/m.md"""
        self.seguranca()
        self.commit_do_autor(AMEACA, "# sem a mitigação\n")
        self.assert_fora()

    def test_commit_que_muda_o_anexo_com_codigo_segue_fora(self):
        self.seguranca()
        self.gravar_portao(extra=("bin/app",))
        self.assert_fora()

    def test_arquivo_fora_do_declarado_do_portao_segue_fora(self):
        self.seguranca(arquivos="docs/security/x.md")
        self.gravar_portao()
        self.assert_fora()

    def test_arquivo_fora_do_declarado_sem_commit_no_intervalo_nao_e_anexo(self):
        """Sem commit que o mude, o `all` dos commits é vazio: só o declarado do portão decide (chamada direta, o arquivo fora do diff)."""
        self.seguranca(arquivos="docs/security/x.md")
        self.gravar_portao()
        with mock.patch.object(base.fc, "RAIZES_DE_BRIEF", ()):
            achado = base.fc.anexo_do_brief_do_portao(self.proj, self.base, self.git("rev-parse", "HEAD"), "docs/security/ameacas/nada.md",
                                                       "melhoria/x", "exemplo")
        self.assertIsNone(achado)

    def test_git_que_falha_nao_isenta(self):
        """O `rev-list` que falha (Base-sha que o repositório não tem) devolve None, mesmo com o arquivo declarado pelo portão."""
        self.seguranca()
        self.gravar_portao()
        with mock.patch.object(base.fc, "RAIZES_DE_BRIEF", ()):
            achado = base.fc.anexo_do_brief_do_portao(self.proj, "f" * 40, self.git("rev-parse", "HEAD"), AMEACA, "melhoria/x", "exemplo")
        self.assertIsNone(achado)

    def test_brief_de_outro_papel_nao_vale(self):
        self.seguranca(papel="tech-lead")
        self.gravar_portao()
        self.assert_fora()

    def test_brief_selado_no_pedido_errado_nao_vale(self):
        self.seguranca(pedido="outro", selo_em="exemplo")
        self.gravar_portao()
        self.assert_fora()

    def test_aceite_do_usuario_nunca_e_anexo(self):
        aceite = "docs/security/aceites/a.md"
        self.seguranca(arquivos=f"docs/security/x.md, {aceite}")
        self.gravar_portao(rel=aceite)
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        self.assertIn(f'escopo: fora do declarado no brief "{aceite}"', saida)

    def bug_do_qa_com_o_parecer(self, arquivos):
        """O qa-engineer autor de uma volta (brief selado de codigo) e o brief de QA com `arquivos`; um commit com o parecer e o bug."""
        self.selar_copia("exemplo-qa-engineer-2.md", {"Agente destino: forge:node-backend": "Agente destino: forge:qa-engineer"}, selar=False)
        self.portao(papel="qa-engineer", etapa="qa", arquivos=arquivos, manda=f"pedido: exemplo, commit: {self.revisado}")
        self.gravar("docs/qa/x.md", f"---\ntipo: qa\ncontrato: 1\npedido: exemplo\nbranch: melhoria/x\ncommit: {self.revisado}\n"
                                    "parecer: aprovado\n---\n# parecer\n")
        self.gravar(BUG_DO_QA, "# B-01 - corrigido\n")
        self.git("add", "docs/qa/x.md", BUG_DO_QA)
        self.commit("docs(qa): parecer e registro de bug")

    def test_bug_do_qa_declarado_pelo_portao_segue_fora(self):
        """Sonda S5 (segurança 0796616, A4): o registro de bug do QA no `arquivos:` do brief de QA, gravado com o parecer, não é anexo;
        segue só pela E62.1, que exige o parecer conferido com o qa-engineer autor da volta. A entrada da sonda:
        brief selado de codigo do qa-engineer (autores {node-backend, qa-engineer}); brief de QA `- arquivos: docs/qa/x.md, docs/qa/bugs/b.md`; um commit com os dois"""
        self.bug_do_qa_com_o_parecer(f"docs/qa/x.md, {BUG_DO_QA}")
        self.assert_fora(BUG_DO_QA)

    def test_bug_do_qa_fora_do_arquivos_segue_fora(self):
        """Sonda S6 (segurança 0796616): controle de S5 com `- arquivos: docs/qa/x.md` só."""
        self.bug_do_qa_com_o_parecer("docs/qa/x.md")
        self.assert_fora(BUG_DO_QA)


class ModeloDeAmeacasNaoEParecer(ComRegistro, base.Conferencia):
    """ENTREGA-MODELO-DE-AMEACAS-COMO-PARECER (v052 E900.891; ataques em docs/arquitetura/v049-entrega-ameacas-ataques.md): com um
    `parecer conferido` no Histórico, o modelo de ameaças declarado no brief não é cobrado como parecer. O brief declara inteiras as
    pastas de segurança e de review: o que segue fora é pelo M2, não pela falta de declaração."""

    conferido_no_historico = PareceresDaBranch.conferido_no_historico
    MODELO = "# modelo de ameaças\n"
    PARECER = "---\ntipo: revisao-seguranca\nparecer: aprovado\n---\n# parecer\n"

    def preparar(self, arquivos="bin/app, docs/notas/, docs/security/, docs/reviews/"):
        self.brief()
        self.selar_copia("exemplo-node-backend-2.md", {"- arquivos: bin/app, docs/notas/": f"- arquivos: {arquivos}"}, selar=False)
        self.entregar()

    def por(self, *nomes, texto=MODELO, modo="100644"):
        """Commita cada nome pelo índice (vale para link e para nome que o disco confundiria com outro) e liga o M2."""
        blob = self.git("hash-object", "-w", str(self.gravar("solto.txt", texto)))
        for nome in nomes:
            self.git("update-index", "--add", "--cacheinfo", f"{modo},{blob},{nome}")
        self.commit("docs: arquivos")
        self.conferido_no_historico()

    def assert_cobrado(self, *nomes):
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        for nome in nomes:
            with self.subTest(nome=nome):
                self.assertIn(f"escopo: fora (parecer não conferido ou superado) {fc.nome_seguro(nome)}", saida.splitlines())

    def test_modelo_declarado_nao_e_cobrado_como_parecer(self):
        self.preparar()
        self.por(AMEACA, "docs/security/ameacas/sub/x.md")
        (self.proj / "solto.txt").unlink()
        self.git("checkout-index", "-a", "-f")  # o disco igual ao commit: a conferência reprova a cópia com mudança
        rc, saida = self.conferir()
        self.assertEqual(rc, 0, saida)
        self.assertNotIn("parecer não conferido", saida)
        self.assertIn(f'"{AMEACA}"', saida)

    def test_modelo_com_registro_de_autoria_sai_pelo_brief(self):
        """O registro de que a segurança gravou o modelo não o faz sair como parecer dela: só o brief o decide."""
        self.preparar()
        self.por(AMEACA)
        (self.proj / "solto.txt").unlink()
        self.git("checkout-index", "-a", "-f")
        self.com_registro()
        self.registrar(AMEACA, "seguranca")
        rc, saida = self.conferir()
        self.assertEqual(rc, 0, saida)
        self.assertIn(f'escopo: ok (declarado no brief: docs/security/) "{AMEACA}"', saida)

    def test_modelo_fora_do_brief_segue_recusado(self):
        """A2: sem declaração, a recusa de antes fica."""
        self.preparar("bin/app, docs/notas/")
        self.por(AMEACA)
        self.assert_cobrado(AMEACA)

    def test_modelo_fora_do_brief_com_registro_nao_sai_como_parecer(self):
        """E900.1551: sem declaração e sem parecer conferido, o registro da segurança não faz do modelo um `parecer de seguranca`: ele
        fica fora do declarado. O arquivo com linha `parecer:` na mesma pasta e com o mesmo registro também (E900.1561)."""
        self.preparar("bin/app, docs/notas/")
        self.com_registro()
        com_linha = "docs/security/ameacas/p.md"
        for nome, texto in ((AMEACA, self.MODELO), (com_linha, self.PARECER)):
            self.gravar(nome, texto)
            self.git("add", nome)
            self.registrar(nome, "seguranca")
        self.commit("docs: modelo de ameaças")
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        for nome in (AMEACA, com_linha):
            self.assertIn(f'escopo: fora do declarado no brief "{nome}"', saida.splitlines())
        self.assertNotIn("parecer de seguranca)", saida)

    def test_leitura_sem_escopo_declarado_segue_recusada(self):
        """A3: sem brief que declare (`declarado` None), a recusa não vira `confira`."""
        self.preparar()
        self.por(AMEACA)
        self.assertFalse(fc.modelo_de_ameacas_declarado(self.proj, "HEAD", AMEACA, None, {}))
        self.assertTrue(fc.modelo_de_ameacas_declarado(self.proj, "HEAD", AMEACA, lambda nome: nome, {}))

    def test_git_que_falha_segue_recusado(self):
        """Falha fechada: sem o texto do arquivo (`git grep` que falha), não há como dizer que ele não é parecer."""
        self.preparar()
        self.por(AMEACA)
        git_real = fc.git

        def git_que_falha(raiz, *args, **kw):
            return (128, "") if args[0] == "grep" else git_real(raiz, *args, **kw)
        with mock.patch.object(fc, "git", git_que_falha):
            self.assertFalse(fc.modelo_de_ameacas_declarado(self.proj, "HEAD", AMEACA, lambda nome: nome, {}))

    def test_parecer_na_pasta_do_modelo_segue_cobrado(self):
        """A1: o parecer de verdade gravado na pasta errada, com o frontmatter no topo, depois de uma linha a mais, com fim de linha só
        com CR, em maiúsculas ou num arquivo que o git trata como binário."""
        self.preparar()
        textos = {AMEACA: self.PARECER, "docs/security/ameacas/n.md": "\n" + self.PARECER, "docs/security/ameacas/cr.md": self.PARECER.replace("\n", "\r"),
                  "docs/security/ameacas/caixa.md": "---\n Parecer : aprovado\n---\n", "docs/security/ameacas/nulo.md": "\0\n" + self.PARECER}
        for nome, texto in textos.items():
            self.por(nome, texto=texto)
        self.assert_cobrado(*textos)

    def test_nome_parecido_segue_cobrado(self):
        """A4, A5 e A8: caixa, falta da barra, letra parecida e `ameacas/` dentro de outra pasta."""
        nomes = ("docs/security/Ameacas/p.md", "docs/security/AMEACAS/q.md", "docs/security/ameacas.md", "docs/security/ameacas-v049.md",
                 "docs/security/ameacasx/p.md", "docs/security/ameacas /p.md", "docs/security/amea\u00e7as/p.md",
                 "docs/security/ameac\u0327as/p.md", "docs/security/\u0430meacas/p.md", "docs/security/sub/ameacas/x.md",
                 "docs/reviews/ameacas/x.md")
        self.preparar()
        self.por(*nomes)
        self.assert_cobrado(*nomes)

    def test_caminho_com_volta_de_pasta_nao_e_normalizado(self):
        """A6: o git não grava `..`; o nome literal não acha arquivo na árvore e segue parecer."""
        self.preparar()
        self.por(AMEACA)
        self.assertFalse(fc.modelo_de_ameacas_declarado(self.proj, "HEAD", "docs/security/ameacas/../ameacas/m.md", lambda nome: nome, {}))

    def test_link_e_executavel_seguem_cobrados(self):
        """A7: o link para um parecer e o executável não são o modelo."""
        self.preparar()
        self.por("docs/security/ameacas/l.md", texto="../x.md", modo="120000")
        self.por("docs/security/ameacas/e.md", modo="100755")
        self.assert_cobrado("docs/security/ameacas/l.md", "docs/security/ameacas/e.md")

    def test_pasta_do_modelo_como_link_segue_cobrada(self):
        """A7: a própria pasta como link para a pasta dos pareceres."""
        self.preparar()
        self.por("docs/security/ameacas", texto=".", modo="120000")
        self.assert_cobrado("docs/security/ameacas")

    def test_modelo_conferido_e_reescrito_segue_superado(self):
        """O modelo que um `parecer conferido` trouxe e o autor reescreveu continua superado."""
        self.preparar()
        self.por(AMEACA)
        pedido = self.proj / "docs/pedidos/exemplo.md"
        conferido = f"- 2026-01-01 10:05: parecer conferido {self.git('rev-parse', 'HEAD')}\n"
        pedido.write_text(pedido.read_text(encoding="utf-8") + conferido, encoding="utf-8")
        self.por(AMEACA, texto="# sem a mitigação\n")
        self.assert_cobrado(AMEACA)

    def test_reprovado_movido_para_a_pasta_do_modelo_segue_a_vista(self):
        """A9: mover o reprovado da raiz para a pasta do modelo não o tira da conferência."""
        self.preparar()
        reprovado = (f"---\ntipo: revisao-seguranca\ncontrato: 1\npedido: exemplo\nbranch: melhoria/x\ncommit: {self.base}\n"
                     "parecer: reprovado\n---\n# parecer\n")
        self.por("docs/security/x.md", texto=reprovado)
        self.git("update-index", "--force-remove", "docs/security/x.md")
        self.por(AMEACA, texto=reprovado)
        self.assert_cobrado(AMEACA)
        self.assertIn("escopo: fora (parecer reprovado de seguranca escondido:", self.conferir()[1])


class VereditoPorEtapa(ComRegistro, base.Repositorio):
    """E900.1561: o veredito de cada arquivo fora do brief nas seis etapas, a `merge-integracao` com os pareceres aprovados no head.
    Só recusa a mais que a base (e7d3257): o que ela recusava (`BASE_RECUSAVA`) segue recusado em todas."""

    ETAPAS = ("codigo", "review", "seguranca", "qa", "pr", "merge-integracao")
    MODELO, PARECER = "# modelo\nlinha\n", "---\ntipo: revisao-seguranca\nparecer: aprovado\n---\n# parecer\n"
    FORA, INTEGRADO = "fora do declarado no brief", "ok (merge-integracao: branch com os pareceres aprovados no head)"
    DA_SEGURANCA = "ok (parecer de seguranca)"
    GIT_FALHA = "docs/security/ameacas/git-falha.md"
    # nome: (texto na base ou None, texto no head, modo, papel do registro ou None, nas cinco primeiras etapas, na merge-integracao)
    CASOS = {
        "docs/security/ameacas/novo.md": (None, MODELO, "100644", "seguranca", FORA, INTEGRADO),
        "docs/security/ameacas/com-remocao.md": (MODELO, "# modelo\n", "100644", "seguranca", FORA, FORA),
        "docs/security/ameacas/sem-registro.md": (MODELO, "# modelo\n", "100644", None, FORA, INTEGRADO),
        "docs/security/ameacas/linha.md": (None, PARECER, "100644", "seguranca", FORA, INTEGRADO),
        "docs/security/ameacas/linha-com-remocao.md": (PARECER + "x\n", PARECER, "100644", "seguranca", FORA, FORA),
        "docs/security/ameacas/executavel.md": (None, MODELO, "100755", "seguranca", FORA, INTEGRADO),
        "docs/security/Ameacas/m.md": (None, MODELO, "100644", "seguranca", FORA, INTEGRADO),
        "docs/security/ameacas-x/m.md": (None, MODELO, "100644", "seguranca", FORA, INTEGRADO),
        GIT_FALHA: (None, MODELO, "100644", "seguranca", FORA, INTEGRADO),
        "docs/reviews/_modelo.md": (None, MODELO, "100644", "tech-lead", FORA, INTEGRADO),
        "docs/security/v1.md": (None, PARECER, "100644", "seguranca", DA_SEGURANCA, DA_SEGURANCA),
        "docs/security/v1-sem-registro.md": (None, PARECER, "100644", None, FORA, INTEGRADO),
        "docs/security/v1-com-remocao.md": (PARECER + "x\n", PARECER, "100644", "seguranca", FORA, FORA),
    }
    BASE_RECUSAVA = ("docs/security/ameacas/com-remocao.md", "docs/security/ameacas/linha-com-remocao.md", "docs/security/v1-com-remocao.md")

    def por(self, nome, texto, modo="100644"):
        arq = self.gravar(nome, texto)
        self.git("update-index", "--add", "--cacheinfo", f"{modo},{self.git('hash-object', '-w', str(arq))},{nome}")

    def setUp(self):
        super().setUp()
        self.com_registro()
        for nome, (antes, *_) in self.CASOS.items():
            if antes is not None:
                self.por(nome, antes)
        self.commit("docs: já na base")
        self.git("push", "-q", "origin", "HEAD:develop")
        self.git("fetch", "-q", "origin")
        self.base = self.head()
        for nome, (_, texto, modo, papel, *_) in self.CASOS.items():
            self.por(nome, texto, modo)
            if papel:
                self.registrar(nome, papel)
        self.commit("docs: arquivos")

    def vereditos(self, etapa):
        """{nome: (texto do veredito, reprova)} de cada caso, com um brief que não declara nenhum."""
        git_real = fc.git

        def git_que_falha(raiz, *args, **kw):
            return (128, "") if args[0] == "grep" and any(str(a).endswith(f":{self.GIT_FALHA}") for a in args) else git_real(raiz, *args, **kw)
        with mock.patch.object(fc, "pareceres_da_integracao", return_value=[]), mock.patch.object(fc, "git", git_que_falha):
            _, linhas = fc.linhas_de_entrega(self.proj, "exemplo", "melhoria/x", "develop", self.base, etapa, None, declarado=lambda nome: None)
        return {nome: (linha.removeprefix("escopo: ").removesuffix(f' "{nome}"'), reprova) for linha, reprova in linhas
                for nome in self.CASOS if linha.endswith(f' "{nome}"')}

    def test_veredito_de_cada_caso_em_cada_etapa(self):
        for etapa in self.ETAPAS:
            vereditos = self.vereditos(etapa)
            for nome, (*_, nas_outras, na_integracao) in self.CASOS.items():
                with self.subTest(etapa=etapa, nome=nome):
                    esperado = na_integracao if etapa == "merge-integracao" else nas_outras
                    self.assertEqual(vereditos.get(nome), (esperado, esperado == self.FORA))
            self.assertTrue(all(vereditos[nome][1] for nome in self.BASE_RECUSAVA), vereditos)


if __name__ == "__main__":
    unittest.main()
