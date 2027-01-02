"""v052 E900.753 (BRIEF-GERAR-DEFEITOS, corte 1A): a linha `- envio:` do brief de parecer diz os passos da skill (envio-de-parecer.md, itens
2 a 4), na ordem dela: a cópia, publicar, um commit só do parecer, sem push solto, e o `git pull --rebase` com origin e a branch. Sem rede."""
import hashlib
import io
import re
import sys
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_brief_repo_fora_gerador as fora  # noqa: E402
import test_trilha_forge_check as trilha  # noqa: E402
from test_pre_envio_brief import fc  # noqa: E402

COBRE = ("bin/forge-check",)
SKILL = Path(__file__).resolve().parent.parent / "skills" / "briefs-e-conferencia" / "envio-de-parecer.md"
TIPOS = {"review": "review", "qa": "qa", "seguranca": "revisao-seguranca"}  # etapa do brief -> `tipo:` do frontmatter
ANEXO = "mais `docs/engineering/achados-recorrentes.md` só se a classe do achado se repete"


def linha_de_envio(saida):
    return next((linha for linha in saida.splitlines() if linha.startswith("- envio: ")), "")


class EnvioComoNaSkill(trilha.Base):
    def linhas(self):
        return [(tipo, linha_de_envio(self.gerar(etapa, "E1.2", "forge:revisor-exemplo"))) for etapa, tipo in TIPOS.items()]

    def test_passos_na_ordem_da_skill(self):
        for tipo, linha in self.linhas():
            copia = f".forge/pareceres/trilha/{tipo}.md"
            passos = ("na sua cópia", f"grave pelo Write o mesmo texto em `{copia}`", f"`forge-check parecer publicar {copia}`",
                      "se ele recusar, não commite", "um commit só do parecer (`git add <caminho>`)", ANEXO, "pare no commit, sem push",
                      "relate a cópia", "também o parecer sozinho", "só com a junção recusada", "a pedido de quem fecha a rodada", "`git push origin melhoria/x`",
                      "`git pull --rebase origin melhoria/x`")
            self.assertEqual([passo for passo in passos if passo not in linha], [])
            posicoes = [linha.index(passo) for passo in passos]
            self.assertEqual(posicoes, sorted(posicoes))

    def test_comandos_sao_os_da_skill(self):  # a skill manda: mudou lá, o brief acompanha
        skill = SKILL.read_text(encoding="utf-8")
        for tipo, linha in self.linhas():
            self.assertIn(f"`{tipo}`", skill)
            generica = linha.replace(f"/trilha/{tipo}.md", "/<pedido>/<tipo>.md").replace("melhoria/x", "<branch>")
            for comando in ("`forge-check parecer publicar .forge/pareceres/<pedido>/<tipo>.md`", "`git pull --rebase origin <branch>`",
                            "`git push origin <branch>`"):
                self.assertIn(comando, generica)
                self.assertIn(comando, skill)


class EnvioComOCodigoFora(fora.Base):
    def test_nao_manda_publicar_e_diz_o_motivo(self):
        rc, saida, erro = self.gerar("revisor-exemplo", "review", "E1.2", "--codigo-em", self.codigo)
        self.assertEqual(rc, 0, saida + erro)
        linha = linha_de_envio(saida)
        for trecho in ("na sua cópia", "um commit local só do parecer", ANEXO, "sem envio ao remoto",
                       "sem `forge-check parecer publicar`, que recusa sem PR aberto da branch"):
            self.assertIn(trecho, linha)


PORTOES = ("review", "seguranca", "qa")
DO_PAPEL = {"tech-lead": "review", "qa-engineer": "qa", "security-engineer": "revisao-seguranca", "devops-engineer": "revisao-devops"}
PARECER = ("---\ntipo: {tipo}\ncontrato: 1\npedido: trilha\nbranch: melhoria/x\ncommit: " + "a" * 40 + "\nparecer: aprovado\n"
           "revisor: x\ndata: 2026-01-01\n---\n# Parecer\n")


class TipoDoDestino(trilha.Base):
    """v052 E900.2012 (BRIEF-GERAR-DEFEITOS, D2): o brief de portão manda publicar o tipo que o `publicar` aceita do destino."""

    def recusa_de_autoria(self, papel, rel):
        """A recusa de autoria do `parecer publicar` para o `rel` gravado por `forge:<papel>`, com o papel que a política do hook lhe dá."""
        arquivo = self.tmp / rel
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        texto = PARECER.format(tipo=arquivo.stem)
        arquivo.write_text(texto, encoding="utf-8")
        registro = {"caminho": rel, "sha256": hashlib.sha256(texto.strip().encode()).hexdigest(),
                    "papel": fc.papel_do_ator(f"forge:{papel}", fc.carregar_politica())}
        with mock.patch.object(fc, "autorias_do_publicar", return_value=[registro]):
            return [v for v in fc.recusa_do_publicar(self.tmp, rel)[3] if "autoria:" in v or "use .forge" in v]

    def test_todo_papel_que_da_parecer_publica_o_seu_em_qualquer_portao(self):
        for papel, tipo in DO_PAPEL.items():
            for etapa in PORTOES:
                with self.subTest(papel=papel, etapa=etapa):
                    linha = linha_de_envio(self.gerar(etapa, None, f"forge:{papel}"))
                    rel = re.search(r"`forge-check parecer publicar (\S+)`", linha).group(1)
                    self.assertEqual(rel, f".forge/pareceres/trilha/{tipo}.md")
                    self.assertEqual(self.recusa_de_autoria(papel, rel), [])

    def test_o_publicar_segue_recusando_o_tipo_de_outro_papel(self):  # o conserto não dá poder de parecer a ninguém
        self.assertEqual(len(self.recusa_de_autoria("devops-engineer", ".forge/pareceres/trilha/review.md")), 1)

    def test_nome_fora_do_plugin_ou_sem_destino_segue_a_etapa(self):
        for destino in ("forge:revisor-exemplo", None):
            for etapa, tipo in TIPOS.items():
                with self.subTest(destino=destino, etapa=etapa):
                    self.assertIn(f"/trilha/{tipo}.md`", linha_de_envio(self.gerar(etapa, None, destino)))


class PapelSemParecer(fora.Base):
    def gerar_para(self, papel, etapa):
        """O brief de `etapa` para `papel`, que o pedido do controle põe como dono da E1.2."""
        (self.controle / "docs" / "pedidos" / "exemplo.md").write_text(fora.PEDIDO.replace("revisor-exemplo", papel), encoding="utf-8")
        return self.gerar(papel, etapa, "E1.2")

    def test_portao_recusado_com_o_motivo_e_o_comando_certo(self):
        for papel in ("agile-coach", "conferente", "jarvis", "node-backend"):
            for etapa, dono in (("review", "tech-lead"), ("seguranca", "security-engineer"), ("qa", "qa-engineer")):
                with self.subTest(papel=papel, etapa=etapa):
                    rc, saida, erro = self.gerar_para(papel, etapa)
                    self.assertEqual(rc, 1, saida + erro)
                    self.assertNotIn("Agente destino:", saida)
                    self.assertIn(f"forge:{papel} não dá parecer", saida)
                    self.assertIn(f"`--destino forge:{dono} --etapa {etapa}`", saida)

    def test_etapa_que_nao_e_portao_segue_saindo(self):
        rc, saida, erro = self.gerar_para("agile-coach", "codigo")
        self.assertEqual(rc, 0, saida + erro)


class EstadoDoPortao(trilha.Base):
    def avisos(self, destino):
        """O stderr do brief de review para `destino`, com a classe que só exige o review e o review da branch em dia."""
        with mock.patch.multiple(fc, e_o_forge=mock.Mock(return_value=True), pareceres_da_etapa=mock.Mock(return_value=[]),
                                 estado_da_branch=mock.Mock(return_value=([], [])), pr_da_branch=mock.Mock(return_value=({}, None)),
                                 etapas_conferidas=mock.Mock(return_value=set()), base_sha_real=mock.Mock(return_value="b" * 40),
                                 sha_do_commit=mock.Mock(return_value="a" * 40), pr_da_cli=mock.Mock(return_value=[]),
                                 base_do_delta=mock.Mock(return_value=("refs/remotes/origin/develop", None)),
                                 exigidos_do_pr=mock.Mock(return_value=(["review"], []))), redirect_stderr(io.StringIO()) as erro:
            _, rc, recusas = fc.montar_brief(self.tmp, "trilha", destino, "melhoria/x", "develop", etapa="review")
        self.assertEqual(rc, 0, recusas)
        return erro.getvalue()

    def test_o_aviso_e_do_parecer_do_destino(self):  # o devops não lê no aviso o estado do parecer de review, que é do tech-lead
        self.assertIn("a classe da entrega não exige o parecer de revisao-devops", self.avisos("forge:devops-engineer"))
        self.assertIn("o parecer de review da branch está aprovado e em dia", self.avisos("forge:tech-lead"))


if __name__ == "__main__":
    unittest.main()
