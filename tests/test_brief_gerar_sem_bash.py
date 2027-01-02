"""BRIEF-PASSOS-DE-COMANDO-A-PAPEL-SEM-BASH (v049 E1.3096): o `brief gerar` a um destino cujo `tools:` não tem `Bash`
(software-architect, ux-designer) só leva a prova de leitura de arquivo, nunca PQ-N (cmd), (push) ou (pr), que ele não roda;
ao destino com Bash o bloco de provas sai como antes. Medida antes do código: 202 de 385 briefs a papel sem Bash no repositório
de controle traziam PQ (cmd). Sem rede."""
import io
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_manutencao  # noqa: E402
import test_estado_da_branch as eb  # noqa: E402  (os módulos, não as classes: os testes deles não rodariam de novo aqui)
import test_pre_envio_brief as pre  # noqa: E402
import test_pq_entrega_do_head as pq  # noqa: E402
from test_selo_e_entrega import PEDIDO, fc  # noqa: E402

BRANCH = "melhoria/exemplo-x"


class BriefSemBash(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="forge-sem-bash-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.env = sem_manutencao({"PATH": "/usr/bin:/bin", "HOME": str(self.tmp), "GIT_CONFIG_NOSYSTEM": "1"})
        subprocess.run(["git", "init", "-q", "-b", "develop", str(self.tmp)], check=True, env=self.env, timeout=60)
        (self.tmp / "docs" / "pedidos").mkdir(parents=True)
        (self.tmp / "docs" / "pedidos" / "exemplo.md").write_text(PEDIDO, encoding="utf-8")
        sem_host = mock.patch.object(fc, "RAIZES_DE_BRIEF", ())
        sem_host.start()
        self.addCleanup(sem_host.stop)

    def provas(self, destino):
        with redirect_stderr(io.StringIO()):
            texto, rc, erros = fc.montar_brief(self.tmp, "exemplo", destino, BRANCH, "develop", "codigo")
        self.assertEqual(rc, 0, erros)
        bloco = texto[texto.index("## Pronto quando"):texto.index("## Relatório")]
        return [linha for linha in bloco.splitlines() if linha.startswith("- PQ-")]

    def test_destino_sem_bash_so_leva_prova_de_arquivo(self):
        for destino in ("forge:software-architect", "forge:ux-designer"):
            with self.subTest(destino=destino):
                provas = self.provas(destino)
                self.assertTrue(provas)
                self.assertEqual([p for p in provas if not p.startswith("- PQ-N (arquivo): ")], [])

    def test_destino_com_bash_mantem_as_provas_de_comando(self):
        provas = self.provas("forge:node-backend")
        self.assertIn("- PQ-N (arquivo): `test -e <caminho>`", "\n".join(provas))
        self.assertTrue(any(p.startswith("- PQ-N (cmd): `<comando>`") for p in provas))
        self.assertTrue(any(p.startswith(f"- PQ-N (push): `git ls-remote origin refs/heads/{BRANCH}`") for p in provas))

    def montar(self, destino, etapa, branch=BRANCH):
        with redirect_stderr(io.StringIO()):
            return fc.montar_brief(self.tmp, "exemplo", destino, branch, "develop", etapa)

    def test_etapa_de_comando_nao_vai_a_papel_sem_bash(self):
        """BRIEF-PAPEL-SEM-BASH (v052 E900.1243): parecer, PR e merge rodam git, forge-check ou envio."""
        for etapa in ("review", "seguranca", "qa", "pr", "merge-integracao", "pedido-de-merge-ao-dono"):
            with self.subTest(etapa=etapa):
                texto, rc, erros = self.montar("forge:software-architect", etapa)
                self.assertEqual((texto, rc), (None, 1))
                self.assertIn(f"forge:software-architect não tem Bash em `tools:` e a etapa {etapa} roda git", "\n".join(erros))
        self.assertEqual(self.montar("forge:tech-lead", "review")[1:], (0, []), "com Bash, o parecer segue")

    def test_codigo_a_papel_sem_bash_diz_quem_roda_os_comandos(self):
        texto, rc, erros = self.montar("forge:software-architect", "codigo")
        self.assertEqual(rc, 0, erros)
        self.assertIn(f"## Ler\n{fc.LINHA_SEM_BASH}\n", texto)
        self.assertNotIn(f"## {fc.SECAO_DAS_FORMAS}", texto)
        texto, rc, erros = self.montar("forge:node-backend", "codigo")
        self.assertEqual(rc, 0, erros)
        self.assertNotIn(fc.LINHA_SEM_BASH, texto)
        self.assertIn(f"## {fc.SECAO_DAS_FORMAS}", texto)

    def test_o_brief_traz_a_folga_do_arquivo_citado_medida_no_commit_da_base(self):
        """BRIEF-SEM-PR-PROVA-PENDENTE: a folga sai do commit do Base-sha, não da árvore de quem gera (que pode estar atrasada)."""
        git = lambda *a: subprocess.run(["git", "-C", str(self.tmp), "-c", "user.name=t", "-c", "user.email=t@example.com", *a],  # noqa: E731
                                        check=True, env=self.env, capture_output=True, timeout=60)
        for rel, texto in (("tests/fixtures/metricas-texto.json", '{"agents/x.md": {"caracteres": 10}}'), ("agents/x.md", "ação\n")):
            (self.tmp / rel).parent.mkdir(parents=True, exist_ok=True)
            (self.tmp / rel).write_text(texto, encoding="utf-8")
        pedido = self.tmp / "docs" / "pedidos" / "exemplo.md"
        pedido.write_text(PEDIDO.replace("implementação do recurso X.", "implementação em agents/x.md."), encoding="utf-8")
        git("add", "tests", "agents")
        git("commit", "-q", "-m", "base")
        git("update-ref", "refs/remotes/origin/develop", "HEAD")
        (self.tmp / "agents" / "x.md").write_text("mudado fora do commit", encoding="utf-8")
        texto, rc, erros = self.montar("forge:node-backend", "codigo", None)
        self.assertEqual(rc, 0, erros)
        decisoes = texto[texto.index("## Decisões e restrições"):texto.index("## Fora do escopo")]
        self.assertIn("\n- folga do teto (na Base-sha): agents/x.md: cabem 5 caracteres\n", decisoes)

    def test_quem_tem_bash_pelo_tools_do_agente(self):
        self.assertTrue(fc.destino_sem_bash("forge:software-architect"))
        self.assertTrue(fc.destino_sem_bash("forge:ux-designer"))
        self.assertFalse(fc.destino_sem_bash("forge:tech-lead"))
        self.assertFalse(fc.destino_sem_bash("forge:nao-existe"))

    def test_agente_sem_tools_herda_o_bash(self):
        agente = self.tmp / "agente.md"
        agente.write_text("---\nname: x\nmodel: opus\n---\ntools: Read\n", encoding="utf-8")  # tools fora do cabeçalho não vale
        with mock.patch.object(fc, "agente_no_plugin", return_value=agente):
            self.assertFalse(fc.destino_sem_bash("forge:x"))
        agente.write_text("---\nname: x\ntools: Read, Bash(git:*)\n---\n", encoding="utf-8")
        with mock.patch.object(fc, "agente_no_plugin", return_value=agente):
            self.assertFalse(fc.destino_sem_bash("forge:x"))
        agente.write_bytes(b"---\ntools: Read\xff\n---\n")
        with mock.patch.object(fc, "agente_no_plugin", return_value=agente):
            self.assertFalse(fc.destino_sem_bash("forge:x"))

    def test_grafia_fora_de_nomes_nus_mantem_as_provas(self):
        """Review ea53623 A1: só nomes nus por vírgula dão True; o resto fica com as provas de comando (falha fechada).
        S1: agente com `tools:` vazio no cabeçalho, `destino_sem_bash("forge:x")` · espera: False.
        S2: agente com `tools:` em lista YAML (`- Read`, `- Bash`), em `[Read, Bash]` e em `"Read, Bash"` · espera: False."""
        agente = self.tmp / "agente.md"
        grafias = {
            "vazio": "tools:\n",
            "lista YAML": "tools:\n  - Read\n  - Bash\n",
            "colchetes": "tools: [Read, Bash]\n",
            "aspas": 'tools: "Read, Bash"\n',
            "colchetes sem Bash": "tools: [Read, Grep]\n",
        }
        for nome, tools in grafias.items():
            with self.subTest(grafia=nome):
                agente.write_text(f"---\nname: x\n{tools}---\n", encoding="utf-8")
                with mock.patch.object(fc, "agente_no_plugin", return_value=agente):
                    self.assertFalse(fc.destino_sem_bash("forge:x"))
        agente.write_text("---\nname: x\ntools: Read, Grep, WebFetch, mcp__srv__ler\n---\n", encoding="utf-8")
        with mock.patch.object(fc, "agente_no_plugin", return_value=agente):
            self.assertTrue(fc.destino_sem_bash("forge:x"))


ARQUITETO = "forge:software-architect"
DE_COMANDO = ("forge-check proximo", "forge-copia", "pgrep", "Código de saída:", "- logs do PQ da entrega: ", "- grave a rodada")
DE_QUEM_CONDUZ = "- prova de quem conduz a sessão, não deste papel (cmd): "


def comandos_em(texto):
    """Os `DE_COMANDO` que o brief traz fora do aviso `LINHA_SEM_BASH`, que os nomeia para dizer de quem são."""
    return [c for c in DE_COMANDO if c in texto.replace(fc.LINHA_SEM_BASH, "")]


def provas_de_comando(texto):
    """As linhas do `Pronto quando` que abrem com PQ e não são de arquivo: as que o papel do brief teria de rodar."""
    bloco = texto[texto.index("## Pronto quando"):texto.index("## Relatório")]
    return [linha for linha in bloco.splitlines() if linha.startswith("- PQ-") and "(arquivo)" not in linha]


class BriefComumSemComando(unittest.TestCase):
    """BRIEF-GERAR-PAPEL-CONTRA-O-HOOK, caso 2b (v052 E900.1883): o brief comum avisava que o papel não tem Bash e, logo abaixo, mandava
    rodar `forge-check proximo`, `forge-copia clone`, `pgrep` e ler o código de saída."""
    setUp, gerar = pre.Gerar.setUp, pre.Gerar.gerar

    def test_nao_manda_rodar_comando_e_diz_de_quem_e_a_prova(self):
        for forge in (True, False):
            with self.subTest(forge=forge):
                texto = self.gerar("codigo", None, forge=forge, destino=ARQUITETO)
                self.assertEqual(comandos_em(texto), [])
                self.assertEqual(provas_de_comando(texto), [])
                self.assertRegex(texto, "(?m)^" + re.escape(DE_QUEM_CONDUZ) + r"`forge-check entrega [^`]+` · espera: rc=0$")
                self.assertIn("quem conduz a sessão, não deste papel (push): `git ls-remote origin refs/heads/melhoria/x` igual ao head local\n", texto)
                self.assertNotIn("`<comando>`", texto)
                self.assertRegex(texto, r"(?m)^- cópia só sua [^`]*`/[^`]+`, que quem conduz a sessão cria e limpa; ")
                self.assertRegex(texto, r"(?m)^- scratchpad: use só a pasta exemplo-codigo-x-software-architect dentro do scratchpad da sessão$")
                self.assertEqual("- os logs do PQ da entrega são de quem conduz a sessão" in texto, not forge)

    def test_no_forge_a_prova_do_ci_fica_sem_a_ordem_ao_autor(self):
        texto = self.gerar("codigo", None, destino=ARQUITETO)
        ci = [linha for linha in texto.splitlines() if "`gh pr checks <n>`" in linha]
        self.assertEqual(len(ci), 1, texto)
        self.assertIn("espera: concluídos e verdes", ci[0])
        self.assertNotIn("rode só o teste do próprio item", texto)
        self.assertNotIn("não espere o CI", texto)

    def test_com_bash_o_brief_segue_com_os_comandos(self):
        for forge in (True, False):
            with self.subTest(forge=forge):
                texto = self.gerar("codigo", "E1.1", forge=forge)
                self.assertEqual(comandos_em(texto)[:4], list(DE_COMANDO[:4]))
                self.assertTrue(provas_de_comando(texto))
                self.assertNotIn("quem conduz a sessão", texto)


class VoltaSemComando(eb.Repo):
    """BRIEF-GERAR-PAPEL-CONTRA-O-HOOK, caso 2a (v052 E900.1883): a volta nunca olhava se o papel tem Bash e mandava a ele as provas de
    comando, as novas e as copiadas do brief anterior, sem avisar."""
    LER = ("- comece por `forge-check proximo exemplo --etapa E1.1` (passo)\n- cópia só sua (novo) (CLONE-NOME-UNICO): `/x/copia`, criada com "
           "`forge-copia clone /x/copia`\n- scratchpad: use só a pasta exemplo-codigo dentro do scratchpad da sessão e pgrep só pelo seu caminho\n")
    PROVA = "- PQ-2 (cmd): `python3 -m unittest tests.test_x` · na raiz · espera: contém 'OK'\n"
    ANTERIOR = pq.Volta.ANTERIOR.replace("- o pedido.\n", "- o pedido.\n" + LER).replace("head local.\n", "head local.\n" + PROVA)

    def volta(self, destino, forge=False, ler=""):
        self.ANTERIOR = type(self).ANTERIOR.replace("## Ler\n", "## Ler\n" + ler)
        pq.Volta.volta(self, "src/app.py", forge)
        rc, saida, erro = self.rodar("brief", "gerar", "--pedido", "exemplo", "--destino", destino,
                                     "--volta", "docs/briefs/exemplo-dev-exemplo-1.md", "--ref", "melhoria/x")
        self.assertEqual(rc, 0, saida + erro)
        return saida

    def conferir(self, saida):
        self.assertEqual(comandos_em(saida), [])
        self.assertEqual(provas_de_comando(saida), [])
        self.assertEqual(saida.count(fc.LINHA_SEM_BASH), 1)
        self.assertIn("- o pedido.\n", saida)
        self.assertIn("- cópia só sua (novo) (CLONE-NOME-UNICO): `/x/copia`, que quem conduz a sessão cria e limpa; ", saida)
        self.assertIn(DE_QUEM_CONDUZ + "`python3 -m unittest tests.test_x` · espera: contém 'OK'\n", saida)
        self.assertIn("não deste papel (push): `git ls-remote origin refs/heads/melhoria/x` igual ao head local.\n", saida)
        self.assertIn(DE_QUEM_CONDUZ + "`bin/forge-mutante --cobertura --base ", saida)
        self.assertRegex(saida, "(?m)^" + re.escape(DE_QUEM_CONDUZ) + r"`forge-check entrega [^`]+` · espera: rc=0$")
        self.assertRegex(saida, r"(?m)^- PQ-\d+ \(arquivo\): `test -e <caminho>` · PREENCHER$")

    def test_volta_a_papel_sem_bash_no_forge(self):
        self.conferir(self.volta(ARQUITETO, forge=True))

    def test_volta_a_papel_sem_bash_fora_do_forge_diz_de_quem_sao_os_logs(self):
        saida = self.volta(ARQUITETO)
        self.conferir(saida)
        self.assertIn("- quem conduz a sessão grava a rodada de mutantes em /", saida)

    def test_o_aviso_e_a_prova_de_arquivo_do_anterior_nao_se_repetem(self):
        with mock.patch.object(type(self), "ANTERIOR", self.ANTERIOR.replace(self.PROVA, "- PQ-2 (arquivo): `test -e src/app.py`\n")):
            saida = self.volta(ARQUITETO, ler=fc.LINHA_SEM_BASH + "\n")
        self.assertEqual(saida.count(fc.LINHA_SEM_BASH), 1)
        self.assertEqual(re.findall(r"(?m)^- PQ-\d+ \(.*$", saida), ["- PQ-2 (arquivo): `test -e src/app.py`",
                                                                         "- PQ-5 (arquivo): `test -e <caminho>` · PREENCHER"])

    def test_volta_a_papel_com_bash_segue_igual(self):
        saida = self.volta("forge:tech-lead")
        self.assertIn(self.LER, saida)
        self.assertIn(self.PROVA, saida)
        self.assertIn("- grave a rodada de mutantes em ", saida)
        self.assertNotIn("quem conduz a sessão", saida)
        self.assertNotIn(fc.LINHA_SEM_BASH, saida)


if __name__ == "__main__":
    unittest.main()
