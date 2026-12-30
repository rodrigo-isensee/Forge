"""PUBLICADOS-GRAVAVEIS, conserto 3 (v052 E900.1063): o `forge-check parecer publicar` lê quem escreveu o parecer na pasta da máquina
(`hooks/_autoria.py`), gravada só pelo hook `conformidade`; a linha posta no `autoria.jsonl` da pasta de controle não vale para ele.

O hook roda de verdade num subprocesso e o `gh` é o falso de `test_forge_pareceres`; casa, pasta da máquina, sessão e clones são
temporários: o registro de quem roda a suíte não é lido nem gravado."""
import os
import shutil
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_autoria_clone import OUTRO, REL, AutoriaDeClone  # noqa: E402
from test_forge_pareceres import PEDIDO, _autoria, parecer  # noqa: E402
from trocar_texto import trocar  # noqa: E402

PORTOES = {"review": ("forge:tech-lead", "tech-lead"), "qa": ("forge:qa-engineer", "qa"),
           "revisao-devops": ("forge:devops-engineer", "devops"), "revisao-seguranca": ("forge:security-engineer", "seguranca")}
BUGS = "escopo: completo\nbugs_criticos: 0\nbugs_altos: 0\nbugs_medios: 0\nbugs_baixos: 0\ndata:"
SEM_REGISTRO = "autoria: sem registro de que o papel `tech-lead` gravou este texto"


class AutoriaNaMaquina(AutoriaDeClone):
    def projeto(self):
        """A sessão de projeto (`.forge/versao`) no commit do PR, com o `origin` dela."""
        proj = self.tmp / "proj"
        self.git(self.tmp, "clone", "-q", str(self.repo), str(proj))
        self.git(proj, "remote", "set-url", "origin", OUTRO)
        (proj / ".forge" / "run").mkdir(parents=True)
        (proj / ".forge" / "versao").write_text("0.5.0\n", encoding="utf-8")
        return proj

    def lugares(self):
        """(nome, cópia de onde se publica, base do registro, `raiz` do registro, sessão): o clone da área e a cópia principal."""
        proj = self.projeto()
        return (("clone da área", self.repo, self.controle.parent.parent, str(self.repo.resolve()), self.sessao),
                ("cópia principal do projeto", proj, proj, None, proj))

    def a_mao(self, base, texto, raiz):
        """A linha certa para o texto, posta por fora do hook no `autoria.jsonl` da pasta de controle."""
        with open(base / ".forge" / "run" / "autoria.jsonl", "a", encoding="utf-8") as f:
            f.write(self.linha(texto, raiz))

    def recusa(self, copia, arq):
        antes = self.postou()
        rc, saida = self.publicar(copia, arq)
        self.assertEqual(rc, 1, saida)
        self.assertIn(SEM_REGISTRO, saida)
        self.assertEqual(self.postou(), antes, "nada publicado")
        return saida

    def test_linha_a_mao_no_arquivo_antigo_nao_publica(self):
        texto = parecer(self.sha)
        for nome, copia, base, raiz, _ in self.lugares():
            with self.subTest(nome):
                self.a_mao(base, texto, raiz)
                self.recusa(copia, self.gravar(copia, texto))

    def test_o_hook_grava_nos_dois_registros_a_mesma_linha(self):
        for nome, copia, base, raiz, sessao in self.lugares():
            with self.subTest(nome):
                self.hook(self.gravar(copia), cwd=copia, sessao=sessao)
                antigo, = self.registros(base / ".forge" / "run")
                self.assertEqual((antigo["caminho"], antigo["papel"], antigo.get("raiz")), (REL, "tech-lead", raiz))
                self.assertEqual(_autoria.ler(base), [antigo | {"base": os.path.realpath(base)}])

    def test_cada_papel_publica_o_parecer_que_gravou(self):
        for tipo, (agente, papel) in PORTOES.items():
            with self.subTest(tipo):
                texto = parecer(self.sha, tipo=tipo)
                arq = self.repo / ".forge" / "pareceres" / PEDIDO / f"{tipo}.md"
                arq.parent.mkdir(parents=True, exist_ok=True)
                arq.write_text(trocar(texto, "data:", BUGS) if tipo == "qa" else texto, encoding="utf-8")
                self.hook(arq, cwd=self.repo, papel=agente)
                self.assertEqual(_autoria.ler(self.controle.parent.parent)[-1]["papel"], papel)
                rc, saida = self.publicar(self.repo, arq)
                self.assertEqual(rc, 0, saida)

    def test_a_linha_a_mao_depois_do_hook_nao_troca_o_autor(self):
        """O reprovado do papel é o último registro; a linha do aprovado antigo, posta à mão depois, não o traz de volta."""
        texto = parecer(self.sha)
        self.hook(self.gravar(self.repo, texto), cwd=self.repo)
        self.hook(self.gravar(self.repo, parecer(self.sha, "reprovado")), cwd=self.repo)
        self.a_mao(self.controle.parent.parent, texto, self.repo.resolve())
        self.recusa(self.repo, self.gravar(self.repo, texto))

    def test_parecer_em_curso_na_troca_diz_a_correcao_e_publica_regravado(self):
        """O registro feito antes da troca só está no arquivo antigo: recusa com a correção, e ela basta."""
        texto = parecer(self.sha)
        for nome, copia, base, raiz, sessao in self.lugares():
            with self.subTest(nome):
                self.a_mao(base, texto, raiz)
                arq = self.gravar(copia, texto)
                self.assertIn("Corrigir: o papel regrava o parecer com a ferramenta Write", self.recusa(copia, arq))
                self.hook(arq, cwd=copia, sessao=sessao)
                self.assertNotIn("autoria:", self.publicar(copia, arq)[1])

    def test_sem_a_pasta_da_maquina_recusa(self):
        arq = self.gravar(self.repo)
        self.hook(arq, cwd=self.repo)
        shutil.rmtree(self.maquina)
        self.assertEqual(len(self.registros()), 1, "o arquivo antigo segue lá")
        self.assertIsNone(_autoria.ler(self.controle.parent.parent))
        self.recusa(self.repo, arq)

    def test_a_pasta_da_maquina_recusada_nao_para_o_hook(self):
        """A pasta aberta ao grupo não recebe registro: o hook sai com 0, o arquivo antigo é gravado e o publicar recusa."""
        self.maquina.mkdir(parents=True)
        self.maquina.chmod(0o750)
        arq = self.gravar(self.repo)
        self.hook(arq, cwd=self.repo)
        self.assertEqual((len(self.registros()), sorted(self.maquina.iterdir())), (1, []))
        self.assertIn("~/.forge/maquina tem de ser só do usuário (0700)", self.recusa(self.repo, arq))


if __name__ == "__main__":
    unittest.main()
