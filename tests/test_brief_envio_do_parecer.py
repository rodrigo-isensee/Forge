"""v052 E900.753 (BRIEF-GERAR-DEFEITOS, corte 1A): a linha `- envio:` do brief de parecer diz os passos da skill (envio-de-parecer.md, itens
2 a 4), na ordem dela: a cópia, publicar, um commit só do parecer, sem push solto, e o `git pull --rebase` com origin e a branch. Sem rede."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_brief_repo_fora_gerador as fora  # noqa: E402
import test_trilha_forge_check as trilha  # noqa: E402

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


if __name__ == "__main__":
    unittest.main()
