"""v052 E900.1067 (I2312-2218): no registro de autoria do parecer, o `origin` do clone e o da sessão com e sem o `.git` do fim são o
mesmo repositório (decisão do dono de 30/12); só isso: o resto do endereço segue comparado ao pé da letra. O hook roda num
subprocesso, com casa, sessão, clone e pasta de controle temporários (`AutoriaDeClone`)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_autoria_clone import AutoriaDeClone  # noqa: E402
from test_forge_pareceres import _autoria  # noqa: E402

SEM = "https://github.com/dono/repo"
COM = SEM + ".git"


class OriginComESemGit(AutoriaDeClone):
    def setUp(self):
        super().setUp()
        self.clone = self.criar(self.tmp / ".forge-contrib" / "wt" / "item-tech-lead", None)
        self.arq = self.gravar(self.clone)
        self.configs = {pasta / ".git" / "config": None for pasta in (self.clone, self.sessao)}
        self.git(self.sessao, "remote", "remove", "origin")
        for config in self.configs:
            self.configs[config] = config.read_text(encoding="utf-8")

    def registrou(self, do_clone, da_sessao):
        """Quantas linhas o hook gravou com os dois endereços escritos crus no `config` (o `git config` poria aspas em alguns)."""
        for (config, original), url in zip(self.configs.items(), (do_clone, da_sessao)):
            config.write_text(f'{original}[remote "origin"]\n\turl = {url}\n', encoding="utf-8")
        antes = len(self.registros())
        self.hook(self.arq, cwd=self.clone)
        novos = len(self.registros()) - antes
        self.assertLessEqual(set(self.gravados_em_algum_lugar()), self.lugares_certos(), "só a pasta de controle e a da máquina")
        da_maquina = _autoria.ler(self.controle.parent.parent) or []
        self.assertEqual(len(da_maquina) - antes, novos, "a pasta da máquina recebe o mesmo que a de controle")
        self.assertLessEqual(novos, 1, "no máximo um registro em cada lugar")
        return novos

    def lugares_certos(self):
        """Os dois arquivos que recebem o registro: o da pasta de controle e o da base dele na pasta da máquina."""
        da_maquina = self.maquina / "autoria" / _autoria.arquivo(self.controle.parent.parent)
        return {str(p.relative_to(self.tmp)) for p in (self.controle / "autoria.jsonl", da_maquina)}

    def test_com_e_sem_git_registram_nas_duas_ordens(self):
        """Quebra se o `.git` do fim voltar a contar de um dos lados. Os endereços iguais são o controle."""
        ssh = "git@github.com:dono/repo"
        for do_clone, da_sessao in ((SEM, COM), (COM, SEM), (ssh, ssh + ".git"), (ssh + ".git", ssh), (COM, COM), (SEM, SEM)):
            with self.subTest(clone=do_clone, sessao=da_sessao):
                self.assertEqual(self.registrou(do_clone, da_sessao), 1)

    def test_qualquer_outra_diferenca_segue_recusada(self):
        """Cada endereço contra o da sessão com e sem o `.git`, e na ordem inversa. Quebra se a comparação ignorar mais do que um
        `.git` do fim (dois, barra, caixa, espaço, `git` sem o ponto) ou outra parte do endereço."""
        outros = {"dois .git": SEM + ".git.git", ".git e barra": COM + "/", "barra no fim": SEM + "/", "barra e .git": SEM + "/.git",
                  ".git em maiúsculas": SEM + ".GIT", "nome em maiúsculas": "https://github.com/dono/Repo.git",
                  "espaço antes do .git": SEM + " .git", "termina em git sem o ponto": SEM + "git",
                  "hífen no lugar do ponto": SEM + "-git", ".git no meio do nome": SEM + ".git-x", ".git no dono":
                  "https://github.com/dono.git/repo", "outro nome": SEM + "2.git", "outro dono": "https://github.com/outro/repo.git",
                  "outra máquina": "https://github.com.example/dono/repo.git", "outro protocolo": "http://github.com/dono/repo.git",
                  "com usuário": "https://eu@github.com/dono/repo.git", "com porta": "https://github.com:8443/dono/repo.git",
                  "com aspas": f'"{COM}"', "comentário": COM + " ; x", "vazio": "", "só o .git": ".git"}
        for nome, outro in outros.items():
            for da_sessao in (COM, SEM):
                with self.subTest(nome, sessao=da_sessao):
                    self.assertEqual(self.registrou(outro, da_sessao), 0)
                    self.assertEqual(self.registrou(da_sessao, outro), 0, "ordem inversa")
        self.assertEqual(self.registrou(SEM, COM), 1, "controle: o mesmo clone registra com o endereço certo")

    def test_endereco_vazio_dos_dois_lados_nao_grava(self):
        """O vazio, e o que fica vazio sem o `.git`, não é endereço: não casa nem consigo mesmo."""
        for do_clone, da_sessao in (("", ""), (".git", ".git"), (".git", ""), ("", ".git")):
            with self.subTest(clone=do_clone, sessao=da_sessao):
                self.assertEqual(self.registrou(do_clone, da_sessao), 0)
        self.assertEqual(self.registrou(SEM, COM), 1, "controle: o mesmo clone registra com o endereço certo")

    def test_sem_origin_recusa_sem_erro_interno(self):
        """Sem `origin` num dos lados ou nos dois, a recusa é decidida, não um tropeço do hook (linha no `erros.log`)."""
        clone, sessao = self.configs
        for nome, com_url in (("nenhum", ()), ("só a sessão", (sessao,)), ("só o clone", (clone,))):
            with self.subTest(com_origin=nome):
                for config, original in self.configs.items():
                    url = f'[remote "origin"]\n\turl = {COM}\n' if config in com_url else ""
                    config.write_text(original + url, encoding="utf-8")
                self.hook(self.arq, cwd=self.clone)
                self.assertEqual(self.gravados_em_algum_lugar(), [])
                erros = [linha for p in self.tmp.rglob("erros.log") for linha in p.read_text(encoding="utf-8").splitlines()]
                self.assertEqual([linha for linha in erros if "Aviso:" not in linha], [])  # o aviso de prazo sob carga não conta


if __name__ == "__main__":
    unittest.main()
