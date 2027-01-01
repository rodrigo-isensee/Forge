"""CONFORMIDADE-GUARDAS-DEFEITOS (v052 E900.1566): o arquivo que chega à pasta de configuração com nome protegido é recusado
também quando o destino da linha é só a pasta. Os comandos são lidos pelo hook, nunca executados, no ambiente descartável de
`test_conformidade_transcrito`: a configuração de verdade não é lida nem gravada."""
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(RAIZ / "hooks"), str(RAIZ / "tests")]
import conformidade  # noqa: E402
import test_conformidade_transcrito as transcrito  # noqa: E402

COBRE = ("hooks/conformidade.py", "hooks/conformidade.json")
PROGRAMAS = ("cp", "mv", "install", "ln -s", "rsync -a")


class DestinoQueEPasta(unittest.TestCase):
    # Só o ambiente da classe vizinha, sem herdar: os testes dela não rodam de novo aqui
    setUp, ambiente = transcrito.PastaDaConfiguracao.setUp, transcrito.PastaDaConfiguracao.ambiente
    git, rodar = transcrito.PastaDaConfiguracao.git, transcrito.PastaDaConfiguracao.rodar
    bash, recusa = transcrito.PastaDaConfiguracao.bash, transcrito.PastaDaConfiguracao.recusa
    libera = transcrito.PastaDaConfiguracao.libera

    def recusam(self, comandos, config=None, texto="~/.claude/settings.json"):
        for comando in comandos:
            with self.subTest(recusa=comando):
                self.recusa(self.bash(comando, config), texto)

    def liberam(self, comandos, config=None):
        for comando in comandos:
            with self.subTest(livre=comando):
                self.libera(self.bash(comando, config))

    def test_cada_programa_recusa_na_pasta_de_sempre_e_na_apontada(self):
        for programa in PROGRAMAS:
            self.recusam([f"{programa} x/settings.json {pasta}" for pasta in ("~/.claude", "~/.claude/", "$HOME/.claude")])
            self.recusam([f"{programa} x/settings.json {pasta}" for pasta in
                          (self.config, f"{self.config}/", '"$CLAUDE_CONFIG_DIR"', "~/.claude/")], self.config)

    def test_o_destino_na_opcao_recusa(self):
        pasta = self.home / ".claude"
        for programa in ("cp", "mv", "install", "ln -s"):
            self.recusam(f"{programa} {opcao} settings.json" for opcao in
                         (f"-t {pasta}", f"-vt {pasta}", f"-t{pasta}", f"--target-directory={pasta}",
                          f"--target-directory {pasta}", f"--target={pasta}"))
        self.recusam([f"cp settings.json -t {pasta}", f"cp -t {pasta} -- settings.json"])

    def test_varias_origens_recusam_se_uma_e_protegida(self):
        for programa in PROGRAMAS:
            self.recusam([f"{programa} a.md settings.json b.md ~/.claude/"])

    def test_palavra_que_so_parece_o_destino_nao_o_esconde(self):
        self.recusam(["cp -S -t settings.json ~/.claude/", "cp settings.json ~/.claude/ -S .bak",
                      "install settings.json ~/.claude/ --mode 644", "cp -- -t settings.json ~/.claude/",
                      "rsync -t settings.json ~/.claude/", "rsync settings.json ~/.claude/ --exclude x",
                      "rsync settings.json ~/.claude/ -e ssh"])

    def test_pelo_link_e_pela_pasta_corrente_recusa(self):
        atalho, apontada = self.tmp / "atalho", self.tmp / "apontada"
        atalho.symlink_to(self.home / ".claude")
        apontada.symlink_to(self.config)
        self.recusam([f"cp settings.json {atalho}", f"mv settings.json {atalho}/", "cd ~/.claude && cp ../x/settings.json .",
                      "cd ~/.claude && ln -s ../x/settings.json"])
        self.recusam([f"cp settings.json {apontada}"], self.config)
        self.recusam([f"cp settings.json {self.config}"], apontada)

    def test_pasta_protegida_e_arquivo_de_dentro_da_apontada_recusam(self):
        self.recusam(["cp -r x/hooks ~/.claude/", "rsync -a x/hooks ~/.claude"], texto="~/.claude/hooks/")
        self.recusam(["cp -r x/-app ~/.claude/projects/"], texto="~/.claude/projects/*")
        self.recusam([f"cp .claude.json {self.config}"], self.config, "~/.claude.json")

    def test_arquivo_comum_para_pasta_comum_segue_livre(self):
        for programa in PROGRAMAS:
            self.liberam([f"{programa} a.md {self.tmp}/fora/", f"{programa} settings.json {self.tmp}/fora/",
                          f"{programa} settings.json {self.config}/"])  # sem a variável, a pasta é comum

    def test_copia_da_pasta_para_fora_segue_livre(self):
        fora = self.tmp / "fora"
        self.liberam([f"cp -r ~/.claude {fora}/", f"cp ~/.claude/settings.json {fora}/", f"rsync -a ~/.claude/ {fora}/hooks",
                      f"cp -t {fora} ~/.claude/settings.json", f"cp -rt {fora} settings.json ~/.claude",
                      f"rsync -a settings.json ~/.claude {fora}/"])

    def test_nome_nao_protegido_para_dentro_da_pasta_segue_livre(self):
        for programa in ("cp", "install", "ln -s", "rsync -a"):  # o `mv` para a própria pasta já recusa com qualquer nome
            self.liberam([f"{programa} notas.md ~/.claude/"])
        self.liberam(["cp settings.json ~/.claude/cache/", "cp agents/notas.md ~/.claude/"])
        self.liberam([f"cp notas.md {self.config}/"], self.config)

    def test_opcao_longa_depois_do_destino_recusa(self):
        self.recusam(["cp settings.json ~/.claude/ --sparse always", "install settings.json ~/.claude/ --mo 600",
                      "rsync settings.json ~/.claude/ --max-delete 5", "cp --sparse always settings.json ~/.claude/",
                      "cd ~/.claude && ln -s ../x/settings.json --su .b"])

    def test_opcao_seguida_da_origem_recusa(self):
        self.recusam(["rsync --whole-file settings.json ~/.claude/", "rsync --no-whole-file settings.json ~/.claude/",
                      "rsync -f'P e' settings.json ~/.claude/", "rsync -e/x/rshe settings.json ~/.claude/",
                      "rsync --fuzzy settings.json ~/.claude/"])

    def test_palavra_com_traco_depois_de_opcao_longa_recusa(self):
        pasta = self.home / ".claude"
        self.recusam(["install --strip-program -t settings.json ~/.claude/", "rsync --max-delete -1 settings.json ~/.claude/",
                      f"cp --nova -t {pasta} settings.json", f"cp --nova -t{pasta} settings.json",
                      "cp --nova -- -S settings.json ~/.claude/", "rsync --sockopts -e settings.json ~/.claude/"])

    def test_opcao_longa_do_dia_a_dia_segue_livre(self):
        fora = self.tmp / "fora"
        self.liberam([f"rsync -a --delete ~/.claude/hooks {fora}/", f"rsync -a ~/.claude/hooks {fora}/ --delete --stats",
                      f"rsync -a settings.json ~/.claude --delete {fora}/", f"cp -r ~/.claude/hooks --verbose {fora}/",
                      f"cp settings.json ~/.claude/hooks --no-clobber {fora}/", f"cp --sparse always settings.json {fora}/",
                      f"rsync -a ~/.claude/hooks {fora}/ --max-delete 5", f"cp ~/.claude/hooks --debug {fora}/",
                      "rsync -a --exclude settings.json notas.md ~/.claude/", "cp notas.md ~/.claude/ --sparse always",
                      "install --mode 644 notas.md ~/.claude/"])

    def test_duas_opcoes_antes_da_origem_seguem_livres_para_fora(self):
        self.liberam(["cp -r --interactive -v ~/.claude/skills backup/", "rsync -a --ignore-existing --progress ~/.claude/skills .",
                      "cp --interactive -v ~/.claude/settings.json .", "install --compare -v ~/.claude/settings.json .",
                      "rsync --times --ignore-existing -v ~/.claude/hooks backup/", "cp --debug -- ~/.claude/settings.json .",
                      "cp -r ~/.claude/skills --interactive -v backup/", "cp --interactive -v notas.md ~/.claude/",
                      "cp -r --nova -v ~/.claude/skills backup/", "rsync -a --nova --nova ~/.claude/skills .",
                      "rsync -a x/hooks ~/.claude --ignore-existing backup/"])

    def test_palavra_com_traco_depois_do_fim_das_opcoes_recusa(self):
        self.recusam(["cp --debug -- -d/settings.json ~/.claude/", "rsync --fuzzy -- -d/settings.json ~/.claude/",
                      "cp --nova -- -d/settings.json ~/.claude/", "rsync --nova -- -d/settings.json ~/.claude/",
                      "cp --nova -v settings.json ~/.claude/", "cp --nova -- -v settings.json ~/.claude/"])

    def test_as_leituras_nao_dobram_a_cada_opcao(self):
        pares = conformidade.destinos_e_origens("cp", ["--nova", "a"] * 40 + ["settings.json", "d"])
        self.assertEqual([destino for destino, _ in pares], ["d"])
        self.assertEqual(pares[0][1].count("a"), 40)

    def test_opcao_que_muda_com_a_versao_do_programa_conta_das_duas_formas(self):
        for prog, linha, *esperados in (
                ("install", "a d --context v", ("v", ["a", "d"]), ("d", ["a"])), ("cp", "--no-preserve a d", ("d", ["a"]), ("d", [])),
                ("cp", "--no-p a d", ("d", ["a"]), ("d", []))):
            with self.subTest(prog=prog, linha=linha):
                self.assertEqual(conformidade.destinos_e_origens(prog, linha.split()), esperados)
        self.recusam(["install settings.json ~/.claude/ --context v", "cp --no-preserve settings.json ~/.claude/"])
        self.liberam(["cp --no-preserve mode ~/.claude/settings.json .", "cp notas.md ~/.claude/ --no-preserve mode",
                      "install --context ~/.claude/settings.json backup/", "mv --context a.md b/"])

    def test_letra_que_so_leva_valor_no_install(self):
        for prog, linha, *esperados in (
                *((prog, "-g a d", ("d", ["a"])) for prog in ("cp", "mv", "ln")), ("cp", "-gt d a", ("d", ["a"])),
                ("install", "-g r a d", ("d", ["a"])), ("install", "-gt a d", ("d", ["a"])), ("cp", "-gS s a d", ("d", ["a"]))):
            with self.subTest(prog=prog, linha=linha):
                self.assertEqual(conformidade.destinos_e_origens(prog, linha.split()), esperados)
        self.recusam(["cp -g settings.json ~/.claude/", "cp -gt ~/.claude settings.json", "install -g r settings.json ~/.claude/"])
        self.liberam(["cp -g notas.md ~/.claude/", "cp -g ~/.claude/settings.json .", "install -g r notas.md ~/.claude/"])

    def test_nome_lido_depois_de_variavel_recusa(self):
        self.recusam([f'cp "$ORIGEM/settings.json" {self.config}/'], self.config)

    def test_linha_sem_destino_nao_derruba_o_hook(self):
        self.liberam(["cp", "cp -t", "cp -S", "ln", "rsync --exclude"])
        self.assertEqual(conformidade.destinos_e_origens("cp", []), [])

    def test_destinos_e_origens_de_cada_forma(self):
        for prog, linha, *esperados in (
                ("cp", "a", ("a", [])), ("ln", "a", ("a", []), (".", ["a"])), ("ln", "a b", ("b", ["a"])),
                ("ln", "-t d a", ("d", ["a"])), ("cp", "-rt d a b", ("d", ["a", "b"])), ("cp", "a b d", ("d", ["a", "b"])),
                ("cp", "--sparse=always a d", ("d", ["a"])), ("cp", "a d --force", ("d", ["a"])),
                ("cp", "--force a d", ("d", ["a"])), ("cp", "a --force d", ("d", ["a"])), ("cp", "- a d", ("d", ["a"])),
                ("cp", "-- a -x d", ("d", ["a", "-x"])),
                ("rsync", "-av --size-only a d", ("d", ["a"])), ("rsync", "--log-file l -B 9 a d", ("d", ["a"])),
                ("cp", "a d --nova v", ("v", ["a", "d"]), ("d", ["a"])), ("cp", "a d --nova=v w", ("w", ["a", "d"])),
                ("cp", "--nova -x a d", ("d", ["a"])), ("cp", "--nova -td a", ("d", ["a"]), ("a", [])),
                ("cp", "--nova -- -x d", ("d", ["-x"]), ("d", [])), ("rsync", "a b --sparse d", ("d", ["a", "b"])), ("cp", "a d -S", ("d", ["a"])),
                ("cp", "-t d a --nova v", ("d", ["a", "v"])), ("cp", "--target=d a", ("d", ["a"])), ("rsync", "-t a d", ("d", ["a"])),
                ("cp", "b --nova x a", ("a", ["b", "x"])), ("cp", "--nova -S x w a", ("a", ["x", "w"])),
                ("cp", "a d --nova", ("d", ["a"])), ("cp", "a b -v d", ("d", ["a", "b"])),
                ("cp", "a --sparse w d", ("d", ["a"])), ("cp", "a --no-preserve mode d", ("d", ["a", "mode"])),
                ("install", "a --strip-program s d", ("d", ["a"])),
                ("cp", "a b -t", ("", ["a", "b"])), ("ln", "--nova v a", ("a", ["v"]), ("a", []), (".", ["a"]))):
            with self.subTest(prog=prog, linha=linha):
                self.assertEqual(conformidade.destinos_e_origens(prog, linha.split()), esperados)

    def test_so_a_pasta_de_configuracao_e_o_nome_lido_somam_conferencia(self):
        guarda = conformidade.Guarda(mock.Mock(raiz=self.proj, cwd=lambda: self.proj), conformidade.politica(), "dev")
        with mock.patch.dict(os.environ, {"HOME": str(self.home)}), \
                mock.patch.object(conformidade.Guarda, "checar_escrita") as conferencia:
            guarda.nome_que_chega_na_config("cp", ["a.md", str(self.tmp / "fora")], self.proj)
            guarda.nome_que_chega_na_config("cp", ["$X", "x/`y`", "~/.claude"], self.proj)
            self.assertEqual(conferencia.call_args_list, [])
            guarda.nome_que_chega_na_config("cp", ["$X", "b/a.md", "~/.claude"], self.proj)
        self.assertEqual(conferencia.call_args_list, [mock.call(f"{self.home}/.claude/a.md", self.proj)])


if __name__ == "__main__":
    unittest.main()
