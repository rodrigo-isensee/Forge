"""v049 E1.2648 (REPO-CODIGO-SEGUNDO-REPO-FERRAMENTAS C2, issues 1524 e 1529), sobre os ataques A1-A8 e B1-B6 do commit 09b6649f
(docs/security/ameacas/v049-codigo-em-selo-base.md). (1) O `brief selar` confere o Revisar-sha da linha canônica da cópia do parecer
no repositório do código declarado (antes: `citação: sha ... não existe` no brief legítimo); o sha que não está nos dois segue recusado.
(2) O `brief gerar --codigo-em` e o selo leem a base em `refs/remotes/origin/<base>` do código, e na local só sem ela (antes: o clone
sem a develop local dava `Base-sha: PREENCHER`). Os testes passam pela conferência das citações (`selar` e `brief <arquivo>`), não
só pelo `--sem-selar`."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from test_selo_repositorio import Base, ZEROS, commit, fc, git, repositorio  # noqa: E402

FALSO = "f" * 40
CITACAO_DA_COPIA = "da cópia do parecer não existe ou não está na base nem na branch do repositório do código"


class Preenchido(Base):
    """O brief gerado com os PREENCHER resolvidos: só as checagens deste pedido decidem o selo."""

    def setUp(self):
        super().setUp()
        (self.controle / "docs/economia-de-tokens.md").write_text("x\n", encoding="utf-8")
        self.brief = self.controle / "docs/briefs/exemplo-revisor-exemplo-1.md"

    def preenchido(self, *extra):
        texto = self.gerar("--codigo-em", self.codigo, *extra)
        texto = "".join(l for l in texto.splitlines(True) if "PREENCHER" not in l and "## Marca de corte" not in l and not l.startswith("<!--"))
        texto = texto.replace("\n## Entregar", "\n## Objetivo\nRevisar o recurso X.\n\n## Entregar", 1)
        texto = texto.replace("- aprova só", "- PQ-1 (cmd): `git log -1` · espera: rc=0\n- aprova só", 1)
        self.brief.write_text(texto, encoding="utf-8")
        return texto

    def selar_completo(self):
        return self.forge_check("brief", "selar", "--pedido", "exemplo", "--arquivo", f"docs/briefs/{self.brief.name}")

    def conferir(self):  # a conferência sem a correção dos campos calculados: a citação editada chega a ela
        return self.forge_check("brief", str(self.brief), "--pedido", "exemplo")

    def trocar_o_revisar(self, sha):  # o cabeçalho, a cópia e o sufixo juntos: a linha segue a canônica (o A4 de 6f043e3 não pega)
        texto = self.brief.read_text(encoding="utf-8")
        self.assertEqual(texto.count(self.head[:12]), 4, texto)
        self.brief.write_text(texto.replace(self.head, sha).replace(self.head[:12], sha[:12]), encoding="utf-8")


class Citacao(Preenchido):
    def test_sha_so_no_codigo_sela(self):  # A1, o caso da issue 1524
        self.preenchido()
        rc, saida = self.selar_completo()
        self.assertEqual(rc, 0, saida)
        self.assertNotIn("citação: sha", saida)
        self.assertIn("resultado: selado", saida)

    def test_sha_inexistente_nos_dois_reprova(self):  # A2: falha fechada, sem sugerir a marca de fora
        self.preenchido()
        self.trocar_o_revisar(FALSO)
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        self.assertIn(f"citação: sha {FALSO[:7]} {CITACAO_DA_COPIA}", saida)
        self.assertNotIn(f"sha {FALSO[:7]} não existe ou não está na base nem na branch; de outro", saida)

    def test_sha_de_branch_solta_do_codigo_reprova(self):  # A3: existir no código não basta
        git(self.codigo, "switch", "-q", "--no-track", "-c", "solta")
        solto = commit(self.codigo, "solto.txt")
        self.preenchido()
        self.trocar_o_revisar(solto)
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        self.assertIn(f"citação: sha {solto[:7]} {CITACAO_DA_COPIA}", saida)

    def test_sha_de_terceiro_repositorio_reprova(self):  # A3
        terceiro = repositorio(self.tmp / "terceiro", {"t.txt": "t\n"})
        self.preenchido()
        self.trocar_o_revisar(git(terceiro, "rev-parse", "HEAD"))
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        self.assertIn(CITACAO_DA_COPIA, saida)

    def declarar_no_pedido(self, pasta):
        pedido = self.controle / "docs/pedidos/exemplo.md"
        pedido.write_text(pedido.read_text(encoding="utf-8").replace("## Escopo", f"Repositório de código: {pasta}\n\n## Escopo", 1),
                          encoding="utf-8")

    def test_repositorio_do_pedido_igual_sela(self):  # A4, o lado legítimo
        self.declarar_no_pedido(self.codigo)
        self.preenchido()
        rc, saida = self.selar_completo()
        self.assertEqual(rc, 0, saida)

    def test_repositorio_do_cabecalho_diferente_do_pedido_reprova(self):  # A4: o cabeçalho e o `git -C` trocados juntos
        outro = repositorio(self.tmp / "outro", {"leia.txt": "código\n"})
        git(outro, "fetch", "-q", str(self.codigo), "melhoria/x:melhoria/x")  # o outro tem o sha citado
        self.preenchido()
        self.declarar_no_pedido(self.codigo)
        self.brief.write_text(self.brief.read_text(encoding="utf-8").replace(str(self.codigo), str(outro)), encoding="utf-8")
        antes = self.brief.read_text(encoding="utf-8")
        rc, saida = self.selar_completo()
        self.assertEqual(rc, 1, saida)
        self.assertIn("não é o `Repositório de código:` do pedido", saida)
        self.assertIn(f"citação: sha {self.head[:7]} não existe ou não está na base nem na branch; de outro", saida)  # a regra da raiz
        self.assertEqual(self.brief.read_text(encoding="utf-8"), antes)

    def test_caminho_invalido_nao_dispensa_o_sha(self):  # A5: o motivo do `repositorio_do_brief` vale, sem segundo parser
        (self.codigo / "sub").mkdir()
        (self.tmp / "solta").mkdir()
        worktree = self.tmp / "wt-controle"
        git(self.controle, "worktree", "add", "-q", "--detach", str(worktree))
        for valor in ("codigo", f"{self.codigo}/../controle", self.codigo / "sub", self.controle, worktree, self.tmp / "solta"):
            with self.subTest(valor=str(valor)):
                self.preenchido()
                self.trocar(f"Repositório: {self.codigo}", f"Repositório: {valor}")
                rc, saida = self.conferir()
                self.assertEqual(rc, 1, saida)
                self.assertRegex(saida, r"(?m)^base: .*`Repositório:`")
                self.assertIn(f"citação: sha {self.head[:7]} não existe ou não está na base nem na branch; de outro", saida)

    def test_link_para_o_controle_reprova(self):  # A6
        link = self.tmp / "link"
        link.symlink_to(self.controle)
        self.preenchido()
        self.trocar(f"Repositório: {self.codigo}", f"Repositório: {link}")
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        self.assertIn(f"citação: sha {self.head[:7]} não existe", saida)

    def test_link_trocado_depois_da_validacao_nao_muda_o_repositorio(self):  # A6: o caminho real resolvido uma vez vai ao git
        link = self.tmp / "link"
        link.symlink_to(self.codigo)
        texto = self.preenchido().replace(str(self.codigo), str(link))
        pedido = self.controle / "docs/pedidos/exemplo.md"
        codigo = fc.repositorio_conferido(str(self.controle), texto, pedido)[0]
        self.assertEqual(codigo, str(self.codigo))
        link.unlink()
        link.symlink_to(repositorio(self.tmp / "vazio", {"v.txt": "v\n"}))  # a troca entre a validação e a consulta do sha
        corpo = texto[len(fc.cabecalho_do_brief(texto)):].splitlines()
        self.assertEqual(fc.shas_fora_da_base(str(self.controle), texto, corpo, codigo=codigo), [])
        self.assertEqual(len(fc.shas_fora_da_base(str(self.controle), texto, corpo)), 1)  # sem o código, a raiz recusa

    def test_sha_do_codigo_fora_da_linha_da_copia_reprova(self):  # A7: só a linha canônica, mesmo depois dela
        self.preenchido()
        self.trocar("- paralelo na mesma branch", f"- o código revisado é o {self.head}\n- paralelo na mesma branch")
        rc, saida = self.selar_completo()
        self.assertEqual(rc, 1, saida)
        self.assertIn(f"citação: sha {self.head[:7]} não existe ou não está na base nem na branch; de outro", saida)

    def test_o_mesmo_sha_reprova_uma_vez(self):
        texto = self.preenchido()
        self.assertEqual(len(fc.shas_fora_da_base(str(self.controle), texto, [f"- a {FALSO}", f"- b {FALSO}"])), 1)

    def test_sem_a_linha_no_brief_vale_a_raiz_mesmo_com_o_pedido(self):  # A4: sem `Repositório:`, como hoje
        self.declarar_no_pedido(self.codigo)
        texto = "Pedido: exemplo\nBranch: melhoria/x   Base: develop\n\n## Entregar\n"
        self.assertEqual(fc.repositorio_conferido(str(self.controle), texto, self.controle / "docs/pedidos/exemplo.md"),
                         (str(self.controle), "refs/remotes/origin/", None))

    def test_pedido_ilegivel_reprova(self):  # A4: a declaração que não se lê não vale como ausente
        self.declarar_no_pedido("relativo/codigo")
        texto = f"Pedido: exemplo\nBranch: melhoria/x   Base: develop\nRepositório: {self.codigo}\n\n## Entregar\n"
        repo, _, motivo = fc.repositorio_conferido(str(self.controle), texto, self.controle / "docs/pedidos/exemplo.md")
        self.assertIsNone(repo)
        self.assertIn("não é o `Repositório de código:` do pedido", motivo)

    def test_fsmonitor_do_codigo_nao_executa(self):  # A8: só leitura de objetos e refs no repositório de outro dono
        marca = self.tmp / "marca"
        script = self.tmp / "fsmonitor.sh"
        script.write_text(f"#!/bin/sh\ntouch {marca}\n", encoding="utf-8")
        script.chmod(0o755)
        git(self.codigo, "config", "core.fsmonitor", str(script))
        self.preenchido()
        rc, saida = self.selar_completo()
        self.assertEqual(rc, 0, saida)
        self.assertFalse(marca.exists())


class BaseNoRemoto(Preenchido):
    """O clone do código com a base só em `refs/remotes/origin/<base>` (issue 1529)."""

    def so_no_remoto(self, sha):
        git(self.codigo, "update-ref", "refs/remotes/origin/develop", sha)
        git(self.codigo, "switch", "-q", "--detach")
        git(self.codigo, "update-ref", "-d", "refs/heads/develop")

    def gerar_novo(self, *extra):  # branch que ainda vai nascer: o Base-sha é a ponta da base, sem merge-base que o esconda
        rc, saida = self.forge_check("brief", "gerar", "--pedido", "exemplo", "--destino", "forge:dev-exemplo", "--branch", "melhoria/novo",
                                     "--etapa", "codigo", "--cobre", "E1.1", "--codigo-em", self.codigo, *extra)
        self.assertEqual(rc, 0, saida)
        self.brief.write_text(saida[saida.index("<!--"):], encoding="utf-8")

    def test_base_sha_do_remoto_do_codigo(self):  # B1
        self.so_no_remoto(self.base)
        self.preenchido()
        self.assertEqual(self.cabecalho("Base-sha"), self.base)
        rc, saida = self.selar_completo()
        self.assertEqual(rc, 0, saida)
        self.assertNotIn("corrigido: Base-sha", saida)

    def test_sem_base_no_codigo_nao_usa_a_do_controle(self):  # B2: sem fallback para a raiz
        git(self.controle, "update-ref", "refs/remotes/origin/develop", commit(self.controle, "servidor.txt"))
        git(self.codigo, "switch", "-q", "--detach")
        git(self.codigo, "update-ref", "-d", "refs/heads/develop")
        self.gerar_novo()
        self.assertEqual(self.cabecalho("Base-sha"), "PREENCHER")
        rc, saida = self.selar()
        self.assertNotIn("corrigido: Base-sha", saida)
        self.assertEqual(self.cabecalho("Base-sha"), "PREENCHER")

    def test_ref_homonima_nao_sombreia_o_remoto(self):  # B3: a tag e a branch `origin/develop` não valem
        self.so_no_remoto(self.base)
        git(self.codigo, "tag", "origin/develop", self.head)
        git(self.codigo, "update-ref", "refs/heads/origin/develop", self.head)
        self.gerar_novo()
        self.assertEqual(self.cabecalho("Base-sha"), self.base)
        rc, saida = self.selar()
        self.assertEqual(rc, 0, saida)
        self.assertNotIn("corrigido: Base-sha", saida)

    def test_base_sha_editado_e_recalculado_pelo_remoto(self):  # B3: o digitado nunca vale
        self.so_no_remoto(self.base)
        self.gerar_novo()
        self.trocar(f"Base-sha: {self.base}", f"Base-sha: {ZEROS}")
        rc, saida = self.selar()
        self.assertEqual(rc, 0, saida)
        self.assertIn(f"corrigido: Base-sha {ZEROS} -> {self.base}", saida)

    def test_codigo_com_origin_do_controle_recusa(self):  # B4: outro clone do controle, com a normalização do E166.1
        git(self.controle, "remote", "add", "origin", "https://exemplo.invalid/r.git")
        git(self.codigo, "remote", "add", "origin", "https://exemplo.invalid/r/")
        rc, saida = self.forge_check("brief", "gerar", "--pedido", "exemplo", "--destino", "forge:dev-exemplo", "--branch", "melhoria/x",
                                     "--etapa", "codigo", "--cobre", "E1.1", "--codigo-em", self.codigo)
        self.assertEqual(rc, 1, saida)
        self.assertIn("tem o origin do repositório de controle", saida)
        git(self.codigo, "remote", "set-url", "origin", "https://exemplo.invalid/outro.git")
        self.gerar_novo()

    def test_local_atrasada_e_remoto_dao_o_mesmo_no_gerar_e_no_selo(self):  # B5: o remoto primeiro, nos dois
        git(self.codigo, "update-ref", "refs/remotes/origin/develop", commit(self.codigo, "servidor.txt"))
        remota = git(self.codigo, "rev-parse", "HEAD")
        git(self.codigo, "update-ref", "refs/heads/develop", self.base)
        self.gerar_novo()
        self.assertEqual(self.cabecalho("Base-sha"), remota)
        rc, saida = self.selar()
        self.assertEqual(rc, 0, saida)
        self.assertNotIn("corrigido: Base-sha", saida)

    def test_codigo_em_por_link_grava_o_caminho_real(self):  # B6
        link = self.tmp / "link"
        link.symlink_to(self.codigo)
        self.gerar("--codigo-em", link)
        self.assertEqual(self.cabecalho("Repositório"), str(self.codigo))
        link.unlink()
        link.symlink_to(self.controle)
        rc, saida = self.forge_check("brief", "gerar", "--pedido", "exemplo", "--destino", "forge:dev-exemplo", "--branch", "melhoria/x",
                                     "--etapa", "codigo", "--cobre", "E1.1", "--codigo-em", link)
        self.assertEqual(rc, 1, saida)
        self.assertIn("é o repositório de controle do pedido", saida)


if __name__ == "__main__":
    unittest.main()
