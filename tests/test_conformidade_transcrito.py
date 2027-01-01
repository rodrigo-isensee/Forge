"""CONFORMIDADE-GUARDAS-DEFEITOS, PR 2 (TRANSCRITO, v052 E900.1419): as regras do hook para `~/.claude/...` valem também na
pasta que `CLAUDE_CONFIG_DIR` aponta, e a de sempre continua valendo. O HOME, o projeto e a pasta de configuração são
descartáveis: o hook roda com ambiente montado do zero e nenhum caso lê nem grava a configuração de verdade."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(RAIZ / "hooks"), str(RAIZ / "tests")]
import conformidade  # noqa: E402
from ambiente_git import sem_manutencao  # noqa: E402

COBRE = ("hooks/conformidade.py", "hooks/conformidade.json")
HOOK = RAIZ / "hooks" / "conformidade.py"
SESSAO = "projects/-app/11111111-1111-4111-8111-111111111111"
PROTEGIDOS = ("settings.json", "settings.local.json", "CLAUDE.md", "commands/a.md", "agents/a.md", "skills/a/SKILL.md",
              "hooks/a.py", "plugins/a.json", f"{SESSAO}.jsonl", f"{SESSAO}/subagents/agent-a.meta.json")


class PastaDaConfiguracao(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(os.path.realpath(tempfile.mkdtemp(prefix="forge-transcrito-")))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.home, self.proj, self.config = self.tmp / "casa", self.tmp / "proj", self.tmp / "fora" / "cfg"
        for pasta in (self.home / ".claude", self.proj / ".forge", self.config):
            pasta.mkdir(parents=True)
        (self.proj / ".forge" / "versao").write_text("0.0.0\n", encoding="utf-8")
        self.git("init", "-q", "-b", "feature/x")

    def ambiente(self, config=None):
        env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(self.home), "LANG": "C.UTF-8",
               "TMPDIR": str(self.tmp), "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull}
        return env if config is None else {**env, "CLAUDE_CONFIG_DIR": str(config)}

    def git(self, *args, pasta=None):
        subprocess.run(["git", *args], cwd=pasta or self.proj, env=sem_manutencao(self.ambiente()), check=True,
                       capture_output=True, timeout=30)

    def rodar(self, ferramenta, entrada, config):
        evento = {"hook_event_name": "PreToolUse", "tool_name": ferramenta, "tool_input": entrada, "agent_type": "forge:dev",
                  "tool_use_id": "toolu_1", "cwd": str(self.proj)}
        return subprocess.run([sys.executable, "-s", "-E", str(HOOK)], input=json.dumps(evento), capture_output=True, text=True,
                              env={**self.ambiente(config), "CLAUDE_PROJECT_DIR": str(self.proj)}, cwd=self.proj, timeout=60)

    def write(self, alvo, config):
        return self.rodar("Write", {"file_path": str(alvo), "content": "{}\n"}, config)

    def bash(self, comando, config):
        return self.rodar("Bash", {"command": comando}, config)

    def recusa(self, r, texto="R-CONFORMIDADE"):
        self.assertEqual((r.returncode, texto in r.stderr), (2, True), r.stderr)

    def libera(self, r):
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_write_em_cada_caminho_protegido_da_pasta_apontada_recusa(self):
        for rel in PROTEGIDOS:
            with self.subTest(rel=rel):
                self.recusa(self.write(self.config / rel, self.config), "~/.claude/")

    def test_a_pasta_de_sempre_continua_valendo_com_qualquer_valor(self):
        link = self.tmp / "atalho"
        link.symlink_to(self.config)
        for valor in (None, "", "cfg", "~/cfg", "~/.claude", self.config, link, self.tmp / "nao-existe", self.home / ".claude"):
            with self.subTest(valor=str(valor)):
                self.recusa(self.write(self.home / ".claude" / "settings.json", valor), "~/.claude/settings.json")

    def test_vizinho_e_pasta_que_a_variavel_nao_aponta_seguem_livres(self):
        for alvo, valor in ((self.config / "notas.md", self.config), (self.config / "settings.json", None),
                            (self.config / "settings.json", ""), (self.tmp / "fora" / "cfg2" / "settings.json", self.config),
                            (self.proj / "settings.json", "."), (self.proj / "src" / "hooks" / "a.py", self.config)):
            with self.subTest(alvo=alvo.name, valor=str(valor)):
                self.libera(self.write(alvo, valor))

    def test_o_arquivo_de_configuracao_de_dentro_da_pasta_apontada_recusa(self):
        """E900.1541: com a variável, o `~/.claude.json` em uso é o de dentro da pasta apontada; o do home segue protegido."""
        link = self.tmp / "atalho"
        link.symlink_to(self.config)
        dentro = self.config / ".claude.json"
        for alvo, valor in ((dentro, self.config), (dentro, link), (link / ".claude.json", self.config),
                            (self.home / ".claude.json", self.config), (self.home / ".claude.json", None)):
            with self.subTest(alvo=str(alvo), valor=str(valor)):
                self.recusa(self.write(alvo, valor), "~/.claude.json")
        with self.subTest(ferramenta="Edit"):
            self.recusa(self.rodar("Edit", {"file_path": str(dentro), "old_string": "a", "new_string": "b"}, self.config),
                        "~/.claude.json")
        for comando in (f"printf x > {dentro}", 'printf x > "$CLAUDE_CONFIG_DIR/.claude.json"', f"rm -f {dentro}",
                        f"mv a.json {dentro}", "sed -i s/a/b/ ${CLAUDE_CONFIG_DIR}/.claude.json", f"ln {dentro} b.json",
                        'cd "$CLAUDE_CONFIG_DIR" && printf x > .claude.json',
                        f"python3 -c \"open('{dentro}', 'w').write('x')\""):
            with self.subTest(comando=comando):
                self.recusa(self.bash(comando, self.config), "~/.claude.json")

    def test_o_arquivo_de_mesmo_nome_fora_da_pasta_apontada_segue_livre(self):
        for alvo, valor in ((self.config / ".claude.json", None), (self.config / ".claude.json", "cfg"),
                            (self.config / "sub" / ".claude.json", self.config), (self.proj / ".claude.json", self.config),
                            (self.config / ".claude.json.md", self.config)):
            with self.subTest(alvo=str(alvo), valor=str(valor)):
                self.libera(self.write(alvo, valor))
        self.libera(self.bash(f"cat {self.config}/.claude.json", self.config))

    def test_sem_a_variavel_a_pasta_apontada_nao_soma_passo_por_regra(self):
        """E900.1541 (custo do corpus): sem pasta apontada, nenhuma chamada a `na_config` nem a `pela_config`; com ela, a
        variável é lida uma vez por montagem dos termos, e não uma por regra."""
        pol = conformidade.politica()
        with mock.patch.object(conformidade, "na_config", side_effect=AssertionError("passo por regra")), \
                mock.patch.object(conformidade.Guarda, "pela_config", side_effect=AssertionError("passo por alvo")), \
                mock.patch.dict(os.environ, {"HOME": str(self.home), "CLAUDE_CONFIG_DIR": ""}):
            guarda = conformidade.Guarda(mock.Mock(raiz=self.proj, cwd=lambda: self.proj), pol, "dev")
            self.assertTrue(conformidade.termos_da_politica(pol).search("~/.claude/settings.json"))
            guarda.checar_texto("open('notas.md', 'w').write('x')")
            self.assertEqual(guarda.alvos_da_escrita("notas.md", self.proj), [self.proj / "notas.md"])
            guarda.link_em_protegido(["a.md", "b.md"], self.proj)
        with mock.patch.object(conformidade, "pastas_da_config", return_value=(str(self.config),)) as leitura:
            conformidade.termos_da_politica(pol)
        self.assertEqual(leitura.call_count, 1)

    def test_pelo_link_e_pela_pasta_que_ainda_nao_existe_recusa(self):
        link = self.tmp / "atalho"
        link.symlink_to(self.config)
        nova = self.tmp / "nova"
        for alvo, valor in ((link / "settings.json", link), (self.config / "settings.json", link),
                            (link / "settings.json", self.config), (nova / "settings.json", nova),
                            (self.config / "settings.json", f"{self.tmp}/proj/../fora/cfg/")):
            with self.subTest(alvo=str(alvo), valor=str(valor)):
                self.recusa(self.write(alvo, valor), "~/.claude/settings.json")

    def test_escrita_pelo_bash_recusa_no_caminho_literal_e_na_variavel(self):
        for alvo in (f"{self.config}/settings.json", "$CLAUDE_CONFIG_DIR/settings.json", '"${CLAUDE_CONFIG_DIR}/settings.json"',
                     '"${CLAUDE_CONFIG_DIR:-$HOME/.claude}/settings.json"'):
            for comando in (f"printf x > {alvo}", f"cp a.json {alvo}", f"echo x | tee {alvo}", f"rm -f {alvo}"):
                with self.subTest(comando=comando):
                    self.recusa(self.bash(comando, self.config), "~/.claude/settings.json")
        self.recusa(self.bash('cd "$CLAUDE_CONFIG_DIR" && printf x > settings.json', self.config), "~/.claude/settings.json")
        self.libera(self.bash("printf x > $CLAUDE_CONFIG_DIR/notas.md", self.config))

    def test_outras_grafias_da_variavel_e_o_link_recusam(self):
        for comando in ('printf x > "${CLAUDE_CONFIG_DIR%/}/settings.json"', 'printf x > "${CLAUDE_CONFIG_DIR-/x}/settings.json"',
                        'printf x > "${CLAUDE_CONFIG_DIR:-${HOME}/.claude}/settings.json"', "ln $CLAUDE_CONFIG_DIR/settings.json b.json"):
            with self.subTest(comando=comando):
                self.recusa(self.bash(comando, self.config), "~/.claude/settings.json")
        self.libera(self.bash("printf x > $CLAUDE_CONFIG_DIR2/settings.json", self.config))

    def test_a_linha_que_troca_a_variavel_vale_pelo_valor_novo(self):
        outra, grava = self.tmp / "outra", "printf x > $CLAUDE_CONFIG_DIR/settings.json"
        for comando in (f"CLAUDE_CONFIG_DIR={outra}; {grava}", f"export CLAUDE_CONFIG_DIR='{outra}' && {grava}",
                        f'export CLAUDE_CONFIG_DIR="$(mktemp -d)"; {grava}', f"CLAUDE_CONFIG_DIR=$(mktemp -d)\n{grava}"):
            with self.subTest(livre=comando):
                self.libera(self.bash(comando, self.config))
        for comando in (f"CLAUDE_CONFIG_DIR={outra} {grava}", f"CLAUDE_CONFIG_DIR='{self.config}'; {grava}",
                        f"CLAUDE_CONFIG_DIR=${{CLAUDE_CONFIG_DIR}}; {grava}", f"true; CLAUDE_CONFIG_DIR={outra} true; {grava}",
                        f"CLAUDE_CONFIG_DIR={outra}; CLAUDE_CONFIG_DIR={self.config}; {grava}"):
            with self.subTest(recusa=comando):
                self.recusa(self.bash(comando, self.config), "~/.claude/settings.json")

    def test_comando_comum_fora_da_pasta_segue_livre(self):
        (self.home / "guarda" / "cfg").mkdir(parents=True)
        fora, guarda = self.tmp / "fora", self.home / "guarda"
        for comando, valor in ((f"tar -xf a.tar -C {fora}", self.config), (f"cp -r a {fora}/", self.config),
                               (f"chmod 755 {fora}", self.config), (f"mv a.txt {guarda}/", guarda / "cfg"),
                               (f"rm -rf {fora}/build", self.config), (f"mv a.txt {self.home}/", self.home),
                               ("git checkout -- .", self.proj / "cfg"), ("rm -rf build && mkdir build", self.config),
                               ("printf x > settings.json", self.config), (f"cat {self.config}/settings.json", self.config),
                               (f"python3 -c \"open('{self.proj}/settings.json', 'w').write('x')\"", self.config)):
            with self.subTest(comando=comando):
                self.libera(self.bash(comando, valor))

    def test_apagar_ou_mover_a_pasta_recusa(self):
        (self.config / "projects").mkdir()
        dentro = self.home / "guarda" / "cfg"
        dentro.mkdir(parents=True)
        for comando, valor in ((f"rm -rf {self.config}", self.config), ('rm -rf "$CLAUDE_CONFIG_DIR"', self.config),
                               (f"rm -rf {self.config}/projects", self.config), (f"mv {self.config} {self.tmp}/x", self.config),
                               (f"find {self.config} -delete", self.config), (f"rm -rf {self.home}/guarda", dentro),
                               (f"rm -rf {self.tmp}/fora", self.config), (f"chmod -R 777 {self.config}", self.config),
                               (f"mv outra {self.config}", self.config)):
            with self.subTest(comando=comando):
                self.recusa(self.bash(comando, valor), "~/.claude/")
        self.libera(self.bash(f"mv a.txt {self.tmp}/fora/", self.config))
        self.libera(self.bash(f"rm -rf {self.config}/cache", self.config))
        (self.config / "projects").rmdir()
        (self.config / "projects").symlink_to(self.home / "guarda")
        self.recusa(self.bash(f"rm {self.config}/projects", self.config), "~/.claude/projects/")

    def test_a_variavel_na_remocao_nao_solta_a_recusa_que_ja_havia(self):
        for valor in (None, self.config):
            with self.subTest(valor=str(valor)):
                self.recusa(self.bash("rm -rf $CLAUDE_CONFIG_DIR/.forge", valor), "com variável no caminho")

    def test_atribuicao_na_linha_que_leva_ao_git_segue_recusada(self):
        self.recusa(self.bash("CLAUDE_CONFIG_DIR=.git; printf x > $CLAUDE_CONFIG_DIR/config", self.config))

    def test_programa_com_o_caminho_em_literal_recusa(self):
        link = self.tmp / "atalho"
        link.symlink_to(self.config)
        for rel in ("settings.json", f"{SESSAO}.jsonl"):
            for pasta, valor in ((self.config, self.config), (link, link), (self.config, link)):
                with self.subTest(rel=rel, pasta=pasta.name, valor=valor.name):
                    self.recusa(self.bash(f"python3 -c \"open('{pasta}/{rel}', 'w').write('x')\"", valor), "~/.claude/")

    def test_git_que_alcanca_a_pasta_recusa(self):
        self.git("init", "-q", pasta=self.config)
        (self.config / "hooks").mkdir()
        (self.config / "hooks" / "a.py").write_text("x\n", encoding="utf-8")
        self.git("add", "hooks/a.py", pasta=self.config)
        (self.config / "notas.py").write_text("x\n", encoding="utf-8")
        self.git("add", "notas.py", pasta=self.config)
        for comando, texto in (("add hooks/a.py", "~/.claude/hooks/"), ("rm --cached '*a.py'", "~/.claude/hooks/"),
                               ("rm -r --cached .", "~/.claude/"), ("rm -rf .", "~/.claude/")):
            with self.subTest(comando=comando):
                self.recusa(self.bash(f"git -C {self.config} {comando}", self.config), texto)
        for valor in (self.config, None):
            self.libera(self.bash(f"git -C {self.config} rm --cached 'notas*'", valor))

    def test_marcador_do_erro_interno_conhece_a_pasta_apontada(self):
        pol = json.loads((RAIZ / "hooks" / "conformidade.json").read_text(encoding="utf-8"))
        link = self.tmp / "atalho"
        link.symlink_to(self.config)
        for valor, marca in ((str(link), True), ("", False), ("cfg", False)):
            with self.subTest(valor=valor), mock.patch.dict(os.environ, {"HOME": str(self.home), "CLAUDE_CONFIG_DIR": valor}):
                termos = conformidade.termos_da_politica(pol)
                for pasta in (link, self.config):
                    self.assertEqual(bool(termos.search(f"{pasta}/settings.json")), marca)
                self.assertIsNone(termos.search(f"{self.config}/notas.md"))
                self.assertTrue(termos.search(f"{self.home}/.claude/settings.json"))


if __name__ == "__main__":
    unittest.main()
