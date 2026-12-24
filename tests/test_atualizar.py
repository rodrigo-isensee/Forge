"""Primeiro uso (F5): `forge atualizar`, `forge voltar-versao` e o aviso de versão nova do doutor, sem rede.

O "Forge publicado" é um repositório bare local com tags `vX.Y.Z` (cada tag leva uma cópia do plugin real com a
versão trocada); o `claude` do PATH é falso e só registra como foi chamado; HOME, estado e git são temporários.
As confirmações são respondidas num terminal de verdade (pty), como a pessoa faria.
"""
import json
import os
import pty
import select
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import SINAIS_DE_CUSTO, remoto_sem_manutencao, sem_manutencao  # noqa: E402
from sem_claude_ancestral import comando  # noqa: E402
from modelo_git import copiar_modelo  # noqa: E402
from apoio_sandbox import exigir  # noqa: E402  (ENVIO-DO-SANDBOX: pula só no sandbox fora do CI)

RAIZ = Path(__file__).resolve().parent.parent
ATUALIZAR = RAIZ / "bin" / "forge-atualizar"
VOLTAR = RAIZ / "bin" / "forge-voltar-versao"
HOOK = RAIZ / "hooks" / "doutor.py"
VERSAO = json.loads((RAIZ / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]
HOJE = "2026-10-14"

CLAUDE_FALSO = r"""#!/usr/bin/env bash
echo "claude $*" >> "$FAKE_DIR/claude.log"
if [ -f "$FAKE_DIR/claude-falha" ] && [[ "$*" == *"$(cat "$FAKE_DIR/claude-falha")"* ]]; then
  echo "claude falso: falhou de propósito" >&2; exit 1
fi
# A marketplace do Forge registrada sem entrada no settings do usuário (a entrada lá faz o `add` da tag ser recusado, E1.2527)
if [ "$2 $3 $4" = "marketplace list --json" ] && [ -f "$FAKE_DIR/lista.json" ]; then cat "$FAKE_DIR/lista.json"; exit 0; fi
# Imita o defeito do `claude` real: `marketplace remove` sem `--scope` reescreve o settings.json do projeto (o cwd)
if [ "$2 $3" = "marketplace remove" ] && [[ "$*" != *"--scope user"* ]] && [ -f "$PWD/.claude/settings.json" ]; then
  echo '{}' > "$PWD/.claude/settings.json"
fi
# (E6.5: o forge não chama mais `marketplace remove`; o defeito é imitado no `add`, que é a troca de hoje)
if [ -f "$FAKE_DIR/suja-projeto" ] && [ "$2 $3" = "marketplace add" ]; then
  echo '{"agent": "outro"}' > "$(cat "$FAKE_DIR/suja-projeto")/.claude/settings.json"
fi
# Imita o Ctrl-C do terminal no meio da troca: o `add` da tag manda SIGINT ao `forge` (o pai) e demora a terminar
if [ -f "$FAKE_DIR/sigint-no-add" ] && [ "$2 $3" = "marketplace add" ] && [[ "$*" == *"#v"* ]]; then
  kill -INT $PPID; sleep 0.6; exit 1
fi
# Imita a develop do projeto avançando no remoto no meio da atualização (outra pessoa enviou um commit)
if [ -f "$FAKE_DIR/avanca-develop" ] && [ "$2 $3" = "marketplace add" ] && [[ "$*" == *"#v"* ]]; then
  sh "$FAKE_DIR/avanca-develop"; rm -f "$FAKE_DIR/avanca-develop"
fi
exit 0
"""


class Base(unittest.TestCase):
    def setUp(self):
        tmp = Path(tempfile.mkdtemp(prefix="atualizar-"))
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        # S-SUITE-RAPIDA: o Forge publicado com a tag da versão, o remoto e o projeto clonado são os mesmos em todo teste;
        # montados uma vez por processo e copiados. O clone grava o caminho absoluto do remoto: a cópia aponta o dela.
        modelo = copiar_modelo("atualizar-base", tmp, self._montar_modelo)
        self._preparar(tmp)
        self.env = sem_manutencao(self._ambiente())
        config = self.proj / ".git" / "config"
        config.write_text(config.read_text(encoding="utf-8").replace(str(modelo), str(tmp)), encoding="utf-8")

    def _montar_modelo(self, pasta):
        self._preparar(pasta)
        self.env = sem_manutencao(self._ambiente())
        self._escrever_arquivos_do_preparo()
        self.git("init", "-q", "--bare", "-b", "main", str(self.publicado), cwd=self.tmp)
        remoto_sem_manutencao(self.publicado)
        self.montar_projeto()
        self.escrever_home(".claude/plugins/installed_plugins.json",
                           json.dumps({"version": 2, "plugins": {"forge@forge": [{"scope": "user", "version": VERSAO}]}}))
        self.escrever_home(".claude/settings.json", json.dumps({"sandbox": {"enabled": True}}))
        (self.fake / "lista.json").write_text(json.dumps([{"name": "forge", "source": "github", "repo": "dono/Forge"}]), encoding="utf-8")
        self.publicar(VERSAO)

    def _escrever_arquivos_do_preparo(self):
        for p in (self.home, self.bin, self.fake):
            p.mkdir()
        (self.bin / "claude").write_text(CLAUDE_FALSO, encoding="utf-8")
        (self.bin / "claude").chmod(0o755)
        self.gitconfig.write_text("[user]\n\tname = Pessoa Teste\n\temail = pessoa@exemplo.test\n", encoding="utf-8")

    def _preparar(self, tmp):
        """Os caminhos do teste sobre `tmp` (sem escrever nada)."""
        self.tmp = tmp
        self.proj = self.tmp / "proj"
        self.home, self.bin, self.fake = self.tmp / "home", self.tmp / "bin", self.tmp / "fake"
        self.gitconfig = self.home / "gitconfig"
        self.publicado = self.tmp / "forge-publicado.git"

    def _ambiente(self):
        """O ambiente do teste, antes do ponto único (`sem_manutencao`, aplicado por quem chama)."""
        # A suíte roda dentro do Claude Code (CLAUDECODE e CLAUDE_CODE_ENTRYPOINT definidas, `claude` ancestral), e os scripts
        # se recusam a rodar aí (F5-01). Os testes do caminho feliz simulam "a pessoa no terminal": tiram essas variáveis do
        # ambiente e rodam o script pelo lançador `sem_claude_ancestral`, que não olha acima do processo do teste.
        env = {k: v for k, v in os.environ.items()
               if not k.startswith("GIT_") and k not in ("CLAUDE_PROJECT_DIR", "CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT", *SINAIS_DE_CUSTO)}
        env.update(HOME=str(self.home), GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=str(self.gitconfig),
                   PATH=f"{self.bin}:{os.environ['PATH']}", FAKE_DIR=str(self.fake), FORGE_HOJE=HOJE,
                   FORGE_REPO_URL=str(self.publicado), FORGE_PERMITE_LOCAL="1")
        env.pop("XDG_STATE_HOME", None)
        return env

    def montar_projeto(self):
        remoto = self.tmp / "remoto.git"
        self.git("init", "-q", "--bare", "-b", "main", str(remoto), cwd=self.tmp)
        remoto_sem_manutencao(remoto)
        self.git("clone", "-q", str(remoto), str(self.proj), cwd=self.tmp)
        self.escrever(".forge/versao", VERSAO + "\n")
        self.escrever(".forge/perfil", "iniciante\n")
        self.escrever(".claude/settings.json", json.dumps({"agent": "forge:jarvis", "enabledPlugins": {"forge@forge": True}}))
        self.escrever(".githooks/pre-push", "#!/bin/sh\nexit 0\n")
        (self.proj / ".githooks" / "pre-push").chmod(0o755)
        self.escrever(".gitignore", ".forge/run/\n.forge/local.json\n.claude/settings.local.json\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "chore: inicio")
        self.git("push", "-q", "origin", "main")
        for ramo in ("develop", "homolog"):
            self.git("branch", ramo)
            self.git("push", "-q", "origin", ramo)
        self.git("config", "core.hooksPath", ".githooks")

    def git(self, *args, cwd=None, ok=True):
        r = subprocess.run(["git", *args], cwd=cwd or self.proj, env=self.env, capture_output=True, text=True)
        if ok:
            self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.strip()

    def escrever(self, rel, texto):
        arq = self.proj / rel
        arq.parent.mkdir(parents=True, exist_ok=True)
        arq.write_text(texto, encoding="utf-8")

    def escrever_home(self, rel, texto):
        arq = self.home / rel
        arq.parent.mkdir(parents=True, exist_ok=True)
        arq.write_text(texto, encoding="utf-8")

    def publicar(self, versao, falha=None, novidade="Passa a avisar quando sai versão nova."):
        """Cria a tag v<versao> no Forge publicado: cópia do plugin real, versão trocada e um CHANGELOG pequeno."""
        trabalho = self.tmp / f"pub-{versao}"
        if trabalho.exists():
            return
        trabalho.mkdir()
        for pasta in ("bin", "migrations", "templates", ".claude-plugin"):
            shutil.copytree(RAIZ / pasta, trabalho / pasta, ignore=shutil.ignore_patterns("__pycache__"))
        plugin = trabalho / ".claude-plugin" / "plugin.json"
        dados = json.loads(plugin.read_text(encoding="utf-8"))
        dados["version"] = versao
        plugin.write_text(json.dumps(dados), encoding="utf-8")
        (trabalho / "CHANGELOG.md").write_text(
            f"# Changelog\n\n## [Não publicado]\n### Adicionado\n- **Ainda não saiu:** não deve aparecer.\n\n"
            f"## [{versao}] - 2026-10-14\n### Adicionado\n- **Novidade {versao}:** {novidade} Detalhe técnico que não precisa aparecer.\n\n"
            f"## [{VERSAO}] - 2026-10-13\n### Adicionado\n- **Antiga:** já está instalada.\n", encoding="utf-8")
        if falha == "simulacao":
            (trabalho / "bin" / "forge-upgrade").write_text("#!/usr/bin/env python3\nimport sys\nprint('migração quebrada', file=sys.stderr)\nsys.exit(3)\n", encoding="utf-8")
            (trabalho / "bin" / "forge-upgrade").chmod(0o755)
        if falha == "doutor":
            (trabalho / "bin" / "forge-doutor").write_text("#!/usr/bin/env python3\nimport sys\nprint('Forge doutor: 1 coisa para ver\\n- problema novo do doutor')\nsys.exit(1)\n", encoding="utf-8")
            (trabalho / "bin" / "forge-doutor").chmod(0o755)
        self.git("init", "-q", "-b", "main", cwd=trabalho)
        self.git("add", "-A", cwd=trabalho)
        self.git("commit", "-q", "-m", f"release {versao}", cwd=trabalho)
        self.git("tag", f"v{versao}", cwd=trabalho)
        self.git("push", "-q", str(self.publicado), f"v{versao}", cwd=trabalho)

    def rodar(self, script, *args, respostas=None, cwd=None, env=None, ocioso=20, limite=120):
        """Com `respostas`, num terminal (pty) que responde cada pergunta na ordem; sem elas, sem terminal.

        Espera o processo terminar (ou a saída fechar) por até `limite` s; só o dá por travado se ficar vivo sem
        produzir saída por `ocioso` s (pergunta sem resposta). Máquina lenta atrasa, não reprova."""
        env = env or self.env
        if respostas is None:
            r = subprocess.run(comando(script, *args, ate=os.getpid()), env=env, cwd=cwd or self.proj, capture_output=True,
                               text=True, timeout=120, stdin=subprocess.DEVNULL)
            return r.returncode, r.stdout + r.stderr
        mestre, escravo = pty.openpty()
        os.write(mestre, "".join(r + "\n" for r in respostas).encode())
        # No terminal o Ctrl-C chega ao processo: o SIGINT volta ao padrão mesmo quando quem roda a suíte o ignora (o pre-push a
        # roda em segundo plano, com `&`, e o bash deixa o SIGINT ignorado para ela e para os filhos dela; FLAKY-CTRLC-TROCA).
        p = subprocess.Popen(comando(script, *args, ate=os.getpid()), env=env, cwd=cwd or self.proj, stdin=escravo,
                             stdout=escravo, stderr=escravo, close_fds=True,
                             preexec_fn=lambda: signal.signal(signal.SIGINT, signal.SIG_DFL))
        os.close(escravo)
        saida, fim = b"", time.time() + limite
        ultima_saida = time.time()
        fechou = False
        while time.time() < fim and time.time() - ultima_saida < ocioso:
            if not select.select([mestre], [], [], 1)[0]:
                continue
            try:
                bloco = os.read(mestre, 4096)
            except OSError:
                bloco = b""
            if not bloco:
                fechou = True
                break
            saida += bloco
            ultima_saida = time.time()
        if fechou:  # terminal fechado: sem como ler resposta; o fim do processo pode vir logo depois (sob carga)
            try:
                p.wait(timeout=max(1, fim - time.time()))
            except subprocess.TimeoutExpired:
                pass
        if p.poll() is None:  # pergunta sem resposta (ou o limite): o teste falha em vez de travar
            p.kill()
            saida += b"\n[TRAVOU esperando resposta]"
        p.wait(timeout=30)
        os.close(mestre)
        return p.returncode, saida.decode("utf-8", "replace").replace("\r", "")

    def chamadas_do_claude(self):
        arq = self.fake / "claude.log"
        return arq.read_text(encoding="utf-8").splitlines() if arq.exists() else []

    def ramos(self):
        return set(self.git("for-each-ref", "--format=%(refname:short)", "refs/heads").splitlines())

    def pontos(self):
        pasta = self.home / ".local/state/forge/retorno" / self.proj.name
        return sorted(pasta.iterdir()) if pasta.is_dir() else []


class Atualizar(Base):
    def test_caminho_feliz_mostra_resumo_guarda_o_ponto_aplica_e_roda_o_doutor(self):
        self.publicar("9.9.0")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        self.assertIn(VERSAO, saida)
        self.assertIn("9.9.0", saida)
        self.assertIn("Novidade 9.9.0", saida)
        self.assertNotIn("Detalhe técnico", saida, "o resumo é a primeira frase, em linguagem simples")
        self.assertNotIn("Ainda não saiu", saida)
        self.assertNotIn("Antiga", saida)
        self.assertEqual(self.git("show", "forge/upgrade-9.9.0:.forge/versao"), "9.9.0")
        self.assertIn("forge/antes-" + VERSAO, self.git("tag", "--list", "forge/*").splitlines())
        (ponto,) = self.pontos()
        meta = json.loads((ponto / "meta.json").read_text(encoding="utf-8"))
        self.assertEqual((meta["plugin_antes"], meta["plugin_depois"], meta["projeto_antes"]), (VERSAO, "9.9.0", VERSAO))
        self.assertEqual((ponto / "forge" / "versao").read_text(encoding="utf-8").strip(), VERSAO)
        self.assertFalse((ponto / "claude").exists(), "o ponto não guarda configuração do Claude")
        self.assertFalse((ponto / "forge" / "run").exists())
        chamadas = self.chamadas_do_claude()
        self.assertTrue(any(c.startswith("claude plugin marketplace add ") and c.endswith("#v9.9.0 --scope user") for c in chamadas), chamadas)
        self.assertEqual(self.git("ls-remote", "--heads", "origin").count("upgrade"), 0, "nunca envia nada")
        self.assertIn("gh pr create", saida)

    def test_fixar_so_fixa_a_versao_em_uso_e_nao_mexe_no_projeto(self):
        codigo, saida = self.rodar(ATUALIZAR, "--fixar", respostas=[])
        self.assertEqual(codigo, 0, saida)
        adds = [c for c in self.chamadas_do_claude() if " marketplace add " in c]
        self.assertEqual(len(adds), 1, adds)
        self.assertTrue(adds[0].endswith("#v" + VERSAO + " --scope user"))
        self.assertEqual(self.ramos(), {"main", "develop", "homolog"})

    def test_recusa_nao_muda_nada(self):
        self.publicar("9.9.0")
        for resposta in ("n", ""):
            codigo, saida = self.rodar(ATUALIZAR, respostas=[resposta])
            self.assertEqual(codigo, 0, saida)
            self.assertIn("não mudei nada", saida.lower())
        self.assertEqual(self.chamadas_do_claude(), [])
        self.assertEqual(self.ramos(), {"main", "develop", "homolog"})
        self.assertEqual(self.pontos(), [])
        self.assertEqual(self.git("tag", "--list", "forge/*"), "")

    def test_sem_terminal_recusa_e_explica(self):
        self.publicar("9.9.0")
        codigo, saida = self.rodar(ATUALIZAR)
        self.assertEqual(codigo, 2, saida)
        self.assertIn("terminal", saida)
        self.assertEqual(self.chamadas_do_claude(), [])

    def test_sem_versao_nova_diz_que_esta_em_dia(self):
        self.publicar(VERSAO)
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        self.assertIn("última versão", saida)
        self.assertEqual(self.chamadas_do_claude(), [])

    def test_sem_rede_nao_muda_nada_e_explica(self):
        env = {**self.env, "FORGE_REPO_URL": str(self.tmp / "nao-existe.git")}
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"], env=env)
        self.assertEqual(codigo, 1, saida)
        self.assertIn("conexão", saida)
        self.assertIn("não mudei nada", saida.lower())
        self.assertEqual(self.chamadas_do_claude(), [])
        self.assertEqual(self.pontos(), [])

    def test_arvore_suja_recusa_antes_de_qualquer_coisa(self):
        self.publicar("9.9.0")
        self.escrever("novo.txt", "trabalho meu\n")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 1, saida)
        self.assertIn("forge salvar", saida)
        self.assertEqual(self.chamadas_do_claude(), [])

    def test_simulacao_que_falha_nao_toca_no_plugin_nem_no_projeto(self):
        self.publicar("9.9.1", falha="simulacao")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 1, saida)
        self.assertIn("simulação", saida)
        self.assertIn("não mudei nada", saida.lower())
        self.assertEqual(self.chamadas_do_claude(), [], "o plugin só muda depois de a simulação dar certo")
        self.assertEqual(self.ramos(), {"main", "develop", "homolog"})
        self.assertEqual((self.proj / ".forge/versao").read_text(encoding="utf-8").strip(), VERSAO)

    def test_doutor_que_falha_oferece_voltar_e_voltar_restaura(self):
        self.publicar("9.9.2", falha="doutor")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s", "s"])
        self.assertEqual(codigo, 1, saida)
        self.assertIn("Voltar para a versão " + VERSAO, saida)
        adds = [c for c in self.chamadas_do_claude() if " marketplace add " in c]
        self.assertTrue(adds[0].endswith("#v9.9.2 --scope user") and adds[-1].endswith("#v" + VERSAO + " --scope user"), adds)
        self.assertEqual(self.git("branch", "--show-current"), "main")
        self.assertIn("forge/upgrade-9.9.2", self.ramos(), "o trabalho da atualização não é apagado")
        self.assertEqual((self.proj / ".forge/versao").read_text(encoding="utf-8").strip(), VERSAO)

    def test_doutor_que_falha_e_a_pessoa_nao_quer_voltar(self):
        self.publicar("9.9.2", falha="doutor")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s", "n"])
        self.assertEqual(codigo, 1, saida)
        self.assertIn("forge voltar-versao", saida)
        adds = [c for c in self.chamadas_do_claude() if " marketplace add " in c]
        self.assertEqual(len(adds), 1, adds)
        self.assertEqual(self.git("branch", "--show-current"), "forge/upgrade-9.9.2")

    def test_falha_ao_trocar_o_plugin_devolve_o_anterior_e_nao_mexe_no_projeto(self):
        self.publicar("9.9.0")
        (self.fake / "claude-falha").write_text("#v9.9.0", encoding="utf-8")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 1, saida)
        adds = [c for c in self.chamadas_do_claude() if " marketplace add " in c]
        self.assertEqual(adds[-1], "claude plugin marketplace add dono/Forge --scope user", adds)
        self.assertEqual(self.ramos(), {"main", "develop", "homolog"})


    def test_caminho_feliz_tem_um_resultado_so_e_o_aviso_do_doutor_nao_aparece_no_meio(self):
        self.publicar("9.9.0")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        self.assertNotIn("Forge doutor", saida, "o aviso do doutor antes da atualização não aparece no meio dela")
        self.assertNotIn("forge-upgrade", saida, "não pede à pessoa um comando que a própria atualização está rodando")
        self.assertEqual(saida.count("Pronto"), 1, saida)
        self.assertNotIn("Algo não saiu", saida)
        self.assertTrue(saida.rstrip().endswith("feche e abra a sessão."), saida)

    def test_problema_novo_do_doutor_nao_mostra_pronto_antes_de_algo_nao_saiu(self):
        self.publicar("9.9.2", falha="doutor")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s", "n"])
        self.assertEqual(codigo, 1, saida)
        self.assertNotIn("Pronto", saida, "o resultado final é um só")
        self.assertIn("Algo não saiu como esperado", saida)
        self.assertIn("forge/upgrade-9.9.2", saida)


class AtualizarComDevelopQueAvancou(Base):
    """F4: a branch do upgrade nasce da develop atual do projeto; conflito só em `.forge/versao` é oferecido ao dono."""

    def outro_clone(self):
        outro = self.tmp / "outro"
        self.git("clone", "-q", str(self.tmp / "remoto.git"), str(outro), cwd=self.tmp)
        self.git("switch", "-q", "develop", cwd=outro)
        return outro

    def avancar_remoto(self, arquivo, texto, outro=None):
        outro = outro or self.outro_clone()
        (outro / arquivo).parent.mkdir(parents=True, exist_ok=True)
        (outro / arquivo).write_text(texto, encoding="utf-8")
        self.git("add", arquivo, cwd=outro)
        self.git("commit", "-q", "-m", f"chore: mexe em {arquivo}", cwd=outro)
        return outro

    def avancar_no_meio(self, arquivo, texto, outro=None):
        """Prepara o commit e deixa o `claude` falso enviá-lo à develop remota durante a troca do plugin."""
        outro = self.avancar_remoto(arquivo, texto, outro)
        (self.fake / "avanca-develop").write_text(f"#!/bin/sh\ngit -C {outro} push -q origin HEAD:develop\n", encoding="utf-8")

    def base_e_a_develop_remota(self, ramo):
        self.assertEqual(self.git("rev-parse", "origin/develop"), self.git("merge-base", "origin/develop", ramo))

    def test_a_branch_nasce_da_develop_atual_mesmo_com_a_local_atrasada(self):
        self.publicar("9.9.0")
        outro = self.avancar_remoto("novo-do-time.txt", "do time\n")
        self.git("push", "-q", "origin", "HEAD:develop", cwd=outro)
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        self.assertEqual(self.git("show", "forge/upgrade-9.9.0:novo-do-time.txt"), "do time")
        self.assertEqual(self.git("show", "forge/upgrade-9.9.0:.forge/versao"), "9.9.0")
        self.base_e_a_develop_remota("forge/upgrade-9.9.0")

    def test_develop_que_avanca_no_meio_sem_conflito_entra_na_branch(self):
        self.publicar("9.9.0")
        self.avancar_no_meio("novo-do-time.txt", "do time\n")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        self.assertEqual(self.git("show", "forge/upgrade-9.9.0:novo-do-time.txt"), "do time")
        self.base_e_a_develop_remota("forge/upgrade-9.9.0")
        self.assertNotIn("conflito", saida.lower())

    def test_conflito_em_forge_versao_oferece_manter_a_nova_e_conclui(self):
        self.publicar("9.9.0")
        self.avancar_no_meio(".forge/versao", "0.1.0\n")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s", "s"])
        self.assertEqual(codigo, 0, saida)
        self.assertIn(".forge/versao", saida)
        self.assertIn("Manter a versão 9.9.0", saida)
        self.assertEqual(self.git("show", "forge/upgrade-9.9.0:.forge/versao"), "9.9.0")
        self.base_e_a_develop_remota("forge/upgrade-9.9.0")
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertEqual(self.git("branch", "--show-current"), "forge/upgrade-9.9.0")
        self.assertEqual(self.git("ls-remote", "--heads", "origin").count("upgrade"), 0, "nunca envia nada")

    def test_conflito_em_forge_versao_recusado_pelo_dono_desfaz_a_mesclagem(self):
        self.publicar("9.9.0")
        self.avancar_no_meio(".forge/versao", "0.1.0\n")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s", "n", "n"])
        self.assertEqual(codigo, 1, saida)
        self.assertEqual(self.git("status", "--porcelain"), "", "a mesclagem foi desfeita")
        self.assertEqual(self.git("show", "forge/upgrade-9.9.0:.forge/versao"), "9.9.0")
        self.assertNotEqual(self.git("rev-parse", "origin/develop"), self.git("merge-base", "origin/develop", "forge/upgrade-9.9.0"))

    def integrar_com_erro_depois_do_commit(self, efeito_colateral=None, na_pergunta=None):
        """Roda `integrar_develop` no processo, com o ambiente isolado do teste (`self.env`), num conflito de `.forge/versao`
        resolvido pelo dono e com `trazidos` falhando depois do commit da resolução. Com `na_pergunta` (uma exceção), a falha vem
        na pergunta ao dono, com a mesclagem ainda aberta e sem commit. Devolve (resultado, saída, `trazidos`, antes)."""
        import contextlib
        import importlib.machinery
        import importlib.util
        import io
        from unittest import mock
        carregador = importlib.machinery.SourceFileLoader("forge_atualizar_em_teste", str(ATUALIZAR))
        especificacao = importlib.util.spec_from_loader(carregador.name, carregador)
        modulo = importlib.util.module_from_spec(especificacao)
        carregador.exec_module(modulo)
        self.git("switch", "-q", "-c", "forge/upgrade-9.9.0")
        self.escrever(".forge/versao", "9.9.0\n")
        self.git("commit", "-q", "-am", "chore(forge): versão 9.9.0")
        antes = self.git("rev-parse", "HEAD")
        self.avancar_remoto(".forge/versao", "0.1.0\n")
        self.git("push", "-q", "origin", "HEAD:develop", cwd=self.tmp / "outro")

        def falhar(*_args):
            if efeito_colateral:
                efeito_colateral()
            raise RuntimeError("falha simulada")
        with mock.patch.dict(os.environ, self.env, clear=True), \
                mock.patch.object(modulo.fv, "confirmar", **({"side_effect": na_pergunta} if na_pergunta else {"return_value": True})), \
                mock.patch.object(modulo, "trazidos", side_effect=falhar) as trazidos, \
                contextlib.redirect_stdout(io.StringIO()) as saida:
            self.levantou = None
            try:
                deu = modulo.integrar_develop(self.proj, "9.9.0")
            except (EOFError, KeyboardInterrupt) as erro:  # repassada depois de desfazer: o teste confere o que ficou
                deu, self.levantou = None, erro
        return deu, saida.getvalue(), trazidos, antes

    def test_erro_depois_do_commit_da_resolucao_desfaz_a_mesclagem_e_diz_que_desfez(self):
        # F4-A9: `trazidos` roda depois do commit da resolução; se levantar, a branch não pode ficar com o merge e a mensagem tem de ser verdadeira
        deu, saida, trazidos, antes = self.integrar_com_erro_depois_do_commit()
        self.assertIn("Conflito resolvido", saida, "o cenário aconteceu: a resolução foi commitada antes do erro")
        trazidos.assert_called_once()
        self.assertFalse(deu)
        self.assertIn("Desfiz a mesclagem", saida)
        self.assertEqual(self.git("rev-parse", "HEAD"), antes, "a branch volta ao estado de antes da mesclagem")
        self.assertEqual(self.git("status", "--porcelain"), "")

    def confere_abort_da_mesclagem_aberta(self, erro):
        # QA A1 / review A5: o erro vem com a mesclagem aberta (sem commit); só o `merge --abort` a desfaz
        deu, saida, trazidos, antes = self.integrar_com_erro_depois_do_commit(na_pergunta=erro)
        trazidos.assert_not_called()
        if isinstance(erro, RuntimeError):
            self.assertIn("Desfiz a mesclagem", saida)
        else:  # Ctrl-C e EOF: desfaz em silêncio e repassa; só a falha em desfazer imprime algo
            self.assertNotIn("Desfiz", saida)
        self.assertNotIn("Não consegui desfazer", saida)
        self.assertFalse((self.proj / ".git" / "MERGE_HEAD").exists(), "sem mesclagem aberta")
        self.assertEqual(self.git("rev-parse", "HEAD"), antes)
        self.assertEqual(self.git("status", "--porcelain"), "")
        return deu

    def test_erro_com_a_mesclagem_aberta_desfaz_por_abort(self):
        self.assertFalse(self.confere_abort_da_mesclagem_aberta(RuntimeError("falha na pergunta")))

    def test_ctrl_c_com_a_mesclagem_aberta_desfaz_por_abort_e_repassa(self):
        self.confere_abort_da_mesclagem_aberta(KeyboardInterrupt())
        self.assertIsInstance(self.levantou, KeyboardInterrupt)

    def test_eof_com_a_mesclagem_aberta_desfaz_por_abort_e_repassa(self):
        self.confere_abort_da_mesclagem_aberta(EOFError())
        self.assertIsInstance(self.levantou, EOFError)

    def test_desfazer_recusado_nao_diz_que_desfez_e_ensina_o_comando(self):
        # review A2 / ATUALIZAR-DESFEZ-RC: se o checkout que volta a branch falha (aqui, `index.lock` presente), a mensagem não pode mentir
        trava = self.proj / ".git" / "index.lock"
        deu, saida, trazidos, antes = self.integrar_com_erro_depois_do_commit(lambda: trava.write_text(""))
        trazidos.assert_called_once()
        self.assertFalse(deu)
        self.assertNotIn("Desfiz a mesclagem", saida)
        self.assertIn("Não consegui desfazer", saida)
        self.assertIn(f"git checkout -B forge/upgrade-9.9.0 {antes}", saida, "o comando para desfazer à mão")
        self.assertNotEqual(self.git("rev-parse", "HEAD"), antes, "o cenário é o da branch que ficou com o merge")

    def test_conflito_em_outro_arquivo_nao_e_resolvido_pelo_comando(self):
        self.publicar("9.9.0")
        # arquivo alterado nos dois lados: conflito que não é do `.forge/versao`
        self.escrever("regras.txt", "base\n")
        self.git("add", "regras.txt")
        self.git("commit", "-q", "-m", "chore: regras")
        self.git("push", "-q", "origin", "main")
        self.git("push", "-q", "origin", "HEAD:develop")
        self.git("branch", "-f", "develop", "HEAD")
        self.git("switch", "-q", "develop")
        self.escrever("regras.txt", "meu\n")
        self.git("commit", "-q", "-am", "chore: regras minhas")
        outro = self.outro_clone()
        self.git("fetch", "-q", "origin", cwd=outro)
        self.git("reset", "-q", "--hard", "origin/develop", cwd=outro)
        self.avancar_no_meio("regras.txt", "do time\n", outro)
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s", "n"])
        self.assertEqual(codigo, 1, saida)
        self.assertIn("regras.txt", saida)
        self.assertEqual(self.git("status", "--porcelain"), "", "a mesclagem foi desfeita")

    def test_nada_a_fazer_na_main_nao_mescla_a_develop_na_main(self):
        # o projeto já está em 9.9.0 (a release chegou por PR) e o plugin ainda não: `forge-upgrade` diz "nada a fazer"
        self.publicar("9.9.0")
        self.git("switch", "-q", "main")
        self.escrever(".forge/versao", "9.9.0\n")
        self.git("commit", "-q", "-am", "chore: versão 9.9.0")
        outro = self.avancar_remoto("novo-do-time.txt", "do time\n")
        self.git("push", "-q", "origin", "HEAD:develop", cwd=outro)
        antes = self.git("rev-parse", "main")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        self.assertEqual(self.git("rev-parse", "main"), antes, "nenhum commit novo na main")
        self.assertEqual(self.git("branch", "--show-current"), "main")
        self.assertFalse((self.proj / "novo-do-time.txt").exists())
        self.assertNotIn("atualizados na branch", saida, "não diz que mexeu em branch nenhuma")

    def test_nada_a_fazer_em_branch_qualquer_nao_mescla_a_develop(self):
        self.publicar("9.9.0")
        self.git("switch", "-q", "-c", "funcionalidade/x")
        self.escrever(".forge/versao", "9.9.0\n")
        self.git("commit", "-q", "-am", "chore: versão 9.9.0")
        outro = self.avancar_remoto("novo-do-time.txt", "do time\n")
        self.git("push", "-q", "origin", "HEAD:develop", cwd=outro)
        antes = self.git("rev-parse", "HEAD")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        self.assertEqual(self.git("rev-parse", "HEAD"), antes, "nenhum commit novo na branch")
        self.assertFalse((self.proj / "novo-do-time.txt").exists())
        self.assertEqual(self.git("rev-list", "--merges", "--count", "HEAD"), "0")

    def test_parado_na_develop_atrasada_ela_avanca_e_a_branch_nasce_dela(self):
        self.publicar("9.9.0")
        outro = self.avancar_remoto("novo-do-time.txt", "do time\n")
        self.git("push", "-q", "origin", "HEAD:develop", cwd=outro)
        self.git("switch", "-q", "develop")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        self.assertEqual(self.git("rev-parse", "develop"), self.git("rev-parse", "origin/develop"))
        self.assertIn("avancei", saida)
        self.base_e_a_develop_remota("forge/upgrade-9.9.0")

    def test_develop_local_divergente_fica_intacta_e_o_dono_e_avisado(self):
        self.publicar("9.9.0")
        self.git("switch", "-q", "develop")
        self.escrever("meu.txt", "meu\n")
        self.git("add", "meu.txt")
        self.git("commit", "-q", "-m", "chore: meu commit local")
        local = self.git("rev-parse", "develop")
        outro = self.avancar_remoto("novo-do-time.txt", "do time\n")
        self.git("push", "-q", "origin", "HEAD:develop", cwd=outro)
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        self.assertEqual(self.git("rev-parse", "develop"), local, "a develop local não foi mexida")
        self.assertIn("divergiu", saida)
        self.assertNotIn("avancei", saida, "não diz que avançou o que não avançou")

    def test_conflito_com_versao_maior_na_develop_mostra_as_duas_e_avisa_que_s_rebaixa(self):
        self.publicar("9.9.0")
        self.avancar_no_meio(".forge/versao", "99.0.0\n")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s", "n", "n"])
        self.assertEqual(codigo, 1, saida)
        self.assertIn("99.0.0", saida)
        self.assertIn("9.9.0", saida)
        self.assertIn("rebaixa", saida)

    def test_conflito_com_versao_menor_na_develop_mostra_as_duas_sem_aviso_de_rebaixar(self):
        self.publicar("9.9.0")
        self.avancar_no_meio(".forge/versao", "0.1.0\n")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s", "n", "n"])
        self.assertEqual(codigo, 1, saida)
        self.assertIn("0.1.0", saida)
        self.assertNotIn("rebaixa", saida)

    def test_versao_da_develop_fora_do_formato_avisa_pergunta_e_com_n_desfaz_tudo(self):
        for lixo in ("0.4", "lixo"):
            with self.subTest(versao=lixo):
                self.setUp()
                self.publicar("9.9.0")
                self.avancar_no_meio(".forge/versao", lixo + "\n")
                codigo, saida = self.rodar(ATUALIZAR, respostas=["s", "n", "n"])
                self.assertEqual(codigo, 1, saida)
                self.assertNotIn("Traceback", saida)
                self.assertIn(lixo, saida)
                self.assertIn("X.Y.Z", saida, "avisa que não dá para comparar")
                self.assertIn("Manter a versão 9.9.0", saida, "pergunta ao dono (padrão N)")
                self.assertEqual(self.git("status", "--porcelain"), "", "sem UU e sem marcadores")
                merge_head = self.git("rev-parse", "--git-path", "MERGE_HEAD")
                self.assertFalse((self.proj / merge_head).exists() or Path(merge_head).exists(), "sem MERGE_HEAD")
                self.assertEqual(self.git("show", "forge/upgrade-9.9.0:.forge/versao"), "9.9.0")
                self.assertEqual(self.git("branch", "--show-current"), "forge/upgrade-9.9.0")

    def test_develop_local_a_frente_do_remoto_avisa_que_a_branch_nasce_com_commits_nao_enviados(self):
        self.publicar("9.9.0")
        self.git("switch", "-q", "develop")
        self.escrever("meu.txt", "meu\n")
        self.git("add", "meu.txt")
        self.git("commit", "-q", "-m", "chore: meu commit local")
        local = self.git("rev-parse", "develop")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        self.assertEqual(self.git("rev-parse", "develop"), local, "a develop local não foi mexida")
        self.assertIn("ainda não enviados", saida)
        self.assertNotIn("avancei", saida)

    def test_a_saida_lista_os_arquivos_trazidos_da_develop(self):
        self.publicar("9.9.0")
        self.avancar_no_meio(".claude/regras.md", "regra nova\n")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        self.assertIn(".claude/regras.md", saida)
        self.assertIn("Atenção", saida, "destaca o que vale na máquina (.claude/, .forge/, hooks)")

    def test_sem_remoto_o_fluxo_de_hoje_continua(self):
        self.publicar("9.9.0")
        self.git("remote", "remove", "origin")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        self.assertEqual(self.git("show", "forge/upgrade-9.9.0:.forge/versao"), "9.9.0")


class EsperaDoTerminal(Base):
    """`rodar` com respostas: lentidão do processo não reprova; pergunta sem resposta continua reprovando."""

    def script_falso(self, corpo):
        arq = self.tmp / "falso.py"
        arq.write_text(corpo, encoding="utf-8")
        return arq

    def test_processo_lento_depois_da_ultima_linha_termina_sem_marcar_travou(self):
        falso = self.script_falso("import time\nfor i in range(4):\n    print('passo', i, flush=True)\n    time.sleep(1.5)\nprint('pronto', flush=True)\ntime.sleep(1.5)\n")
        # o total (~7,5 s) passa do intervalo ocioso (3 s), mas nunca ficam 3 s seguidos sem saída
        codigo, saida = self.rodar(falso, respostas=[], ocioso=3, limite=30)
        self.assertEqual(codigo, 0, saida)
        self.assertIn("pronto", saida)
        self.assertNotIn("TRAVOU", saida)

    def test_saida_fechada_antes_do_fim_do_processo_nao_marca_travou(self):
        # Corrida vista no CI sob carga (PR #277): o terminal fecha (EIO no mestre) antes de o processo virar zumbi;
        # aqui a janela é larga de propósito: o processo fecha o terminal e só termina 2 s depois.
        falso = self.script_falso("import os, time\nprint('pronto', flush=True)\nfor fd in (0, 1, 2):\n"
                                  "    os.close(fd)\ntime.sleep(2)\n")
        codigo, saida = self.rodar(falso, respostas=[], ocioso=1, limite=30)
        self.assertEqual(codigo, 0, saida)
        self.assertIn("pronto", saida)
        self.assertNotIn("TRAVOU", saida)

    def test_pergunta_sem_resposta_continua_marcada_como_travou(self):
        falso = self.script_falso("import sys\nsys.stdout.write('Continuar? ')\nsys.stdout.flush()\nsys.stdin.readline()\n")
        codigo, saida = self.rodar(falso, respostas=[], ocioso=2, limite=30)
        self.assertIn("[TRAVOU esperando resposta]", saida)
        self.assertNotEqual(codigo, 0, saida)


class Dentro(Base):
    """F5-01: a defesa principal é do próprio script, porque o hook não cobre toda indireção do shell."""

    def recusa(self, script, env, *args):
        codigo, saida = self.rodar(script, *args, respostas=[], env=env)
        self.assertEqual(codigo, 2, saida)
        self.assertIn("fora do Claude", saida)
        self.assertEqual(self.chamadas_do_claude(), [], "não chegou a mexer no plugin")
        self.assertEqual(self.ramos(), {"main", "develop", "homolog"})

    def test_variaveis_do_claude_code_recusam(self):
        self.publicar("9.9.0")
        for nome in ("CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT"):
            for script in (ATUALIZAR, VOLTAR):
                with self.subTest(variavel=nome, script=script.name):
                    self.recusa(script, {**self.env, nome: "1"})

    def test_ancestral_chamado_claude_recusa_mesmo_com_pty_e_sem_variavel(self):
        exigir(self, "proc")
        self.publicar("9.9.0")
        for script in (ATUALIZAR, VOLTAR):
            with self.subTest(script=script.name):
                pasta = self.tmp / ("falso-" + script.name)
                pasta.mkdir()
                claude = pasta / "claude"  # o ancestral: um processo chamado `claude` que roda o script
                claude.write_text(f"#!/bin/sh\n{sys.executable} -c \"import pty,sys;sys.exit(pty.spawn(['{sys.executable}','{script}']) >> 8)\"\n",
                                  encoding="utf-8")
                claude.chmod(0o755)
                r = subprocess.run([str(claude)], env=self.env, cwd=self.proj, capture_output=True, text=True, timeout=60,
                                   stdin=subprocess.DEVNULL)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertEqual(self.chamadas_do_claude(), [])
                self.assertEqual(self.ramos(), {"main", "develop", "homolog"})

    def test_o_lancador_dos_testes_nao_esconde_um_claude_abaixo_do_teste(self):
        """TESTES-SEM-CLAUDE-ANCESTRAL: o lançador só ignora o que está acima do processo do teste; um `claude` no meio recusa."""
        exigir(self, "proc")
        self.publicar("9.9.0")
        for script in (ATUALIZAR, VOLTAR):
            with self.subTest(script=script.name):
                pasta = self.tmp / ("lancado-" + script.name)
                pasta.mkdir()
                claude = pasta / "claude"
                claude.write_text(f"#!/bin/sh\n{sys.executable} -c \"import pty,sys;sys.exit(pty.spawn({comando(script, ate=os.getpid())!r}) >> 8)\"\n",
                                  encoding="utf-8")
                claude.chmod(0o755)
                r = subprocess.run([str(claude)], env=self.env, cwd=self.proj, capture_output=True, text=True, timeout=60,
                                   stdin=subprocess.DEVNULL)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("fora do Claude", r.stdout + r.stderr)
                self.assertEqual(self.chamadas_do_claude(), [])

    def test_o_lancador_ignora_um_claude_acima_do_teste(self):
        """P2 da 0.43.1: a suíte rodada de dentro do Claude Code (o pre-push de um agente) tem um `claude` acima do processo do
        teste. Prova, também no CI (onde não há `claude` de verdade), que o lançador o ignora e o script passa da guarda."""
        pasta = self.tmp / "claude-acima"
        pasta.mkdir()
        teste = f"import os,subprocess,sys; sys.path.insert(0,{str(Path(__file__).resolve().parent)!r}); " \
                f"from sem_claude_ancestral import comando; " \
                f"sys.exit(subprocess.run(comando({str(VOLTAR)!r}, ate=os.getpid()), stdin=subprocess.DEVNULL).returncode)"
        claude = pasta / "claude"  # o `claude` acima; o python que ele roda faz o papel do processo do teste
        claude.write_text(f"#!/bin/sh\n{sys.executable} -c \"{teste}\"\n", encoding="utf-8")
        claude.chmod(0o755)
        r = subprocess.run([str(claude)], env=self.env, cwd=self.proj, capture_output=True, text=True, timeout=60,
                           stdin=subprocess.DEVNULL)
        self.assertNotIn("fora do Claude", r.stdout + r.stderr)
        self.assertIn("rode num terminal", r.stderr)  # passou da guarda e parou no passo seguinte (sem terminal)

    def test_fixar_tambem_recusa(self):
        self.recusa(ATUALIZAR, {**self.env, "CLAUDECODE": "1"}, "--fixar")

    def test_terminal_normal_segue(self):
        self.publicar("9.9.0")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        self.assertNotIn("fora do Claude", saida)


class DeteccaoDoClaude(unittest.TestCase):
    """P2 da 0.43.1: `dentro_do_claude` decidida no próprio processo, com ambiente e árvore de processos fixados pelo teste,
    nos dois sentidos. O resultado não depende de a suíte rodar dentro ou fora do Claude Code."""

    def setUp(self):
        sys.path.insert(0, str(RAIZ / "bin"))
        self.addCleanup(sys.path.remove, str(RAIZ / "bin"))
        import forge_versoes
        self.fv = forge_versoes

    def decidir(self, arvore, env=None, eu=100):
        """`arvore`: {pid: (pai, nome)}; pid fora dela não se lê, como /proc ilegível."""
        limpo = {k: v for k, v in os.environ.items() if k not in self.fv.VARIAVEIS_DO_CLAUDE_CODE}
        with mock.patch.dict(os.environ, {**limpo, **(env or {})}, clear=True), \
                mock.patch.object(self.fv.os, "getppid", return_value=eu), \
                mock.patch.object(self.fv, "_pai_e_nome", side_effect=lambda pid: arvore.get(pid, (0, ""))):
            return self.fv.dentro_do_claude()

    def test_fora(self):
        casos = {"terminal comum": {100: (50, "bash"), 50: (1, "sshd")},
                 "ancestral ilegível": {},
                 "nome parecido": {100: (50, "claude-x"), 50: (1, "xclaude")},
                 "ciclo na árvore": {100: (50, "bash"), 50: (100, "sh")}}
        for nome, arvore in casos.items():
            with self.subTest(nome):
                self.assertFalse(self.decidir(arvore))

    def test_dentro(self):
        casos = {"pai direto": {100: (1, "claude")}, "ancestral distante": {100: (50, "bash"), 50: (20, "sh"), 20: (1, "claude")},
                 "nome com caixa e .exe": {100: (1, "Claude.exe")}}
        for nome, arvore in casos.items():
            with self.subTest(nome):
                self.assertTrue(self.decidir(arvore))
        for variavel in self.fv.VARIAVEIS_DO_CLAUDE_CODE:
            with self.subTest(variavel=variavel):
                self.assertTrue(self.decidir({100: (1, "bash")}, env={variavel: "1"}))
                self.assertFalse(self.decidir({100: (1, "bash")}, env={variavel: ""}))


class Voltar(Base):
    def atualizar(self, versao="9.9.0"):
        self.publicar(versao)
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        (self.fake / "claude.log").unlink()

    def test_sem_ponto_de_retorno_diz_que_nao_ha_o_que_voltar(self):
        codigo, saida = self.rodar(VOLTAR, respostas=["s"])
        self.assertEqual(codigo, 1, saida)
        self.assertIn("ponto de retorno", saida)

    def test_recusa_nao_muda_nada(self):
        self.atualizar()
        codigo, saida = self.rodar(VOLTAR, respostas=["n"])
        self.assertEqual(codigo, 0, saida)
        self.assertIn("não mudei nada", saida.lower())
        self.assertEqual(self.chamadas_do_claude(), [])
        self.assertEqual(self.git("branch", "--show-current"), "forge/upgrade-9.9.0")

    def test_sem_terminal_recusa(self):
        self.atualizar()
        codigo, saida = self.rodar(VOLTAR)
        self.assertEqual(codigo, 2, saida)
        self.assertEqual(self.chamadas_do_claude(), [])

    def test_atualizacao_nao_mesclada_volta_para_a_branch_de_antes_e_guarda_a_branch(self):
        self.atualizar()
        codigo, saida = self.rodar(VOLTAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        adds = self.chamadas_do_claude()
        self.assertTrue(any(c.endswith("#v" + VERSAO + " --scope user") for c in adds if " marketplace add " in c), adds)
        self.assertEqual(self.git("branch", "--show-current"), "main")
        self.assertEqual((self.proj / ".forge/versao").read_text(encoding="utf-8").strip(), VERSAO)
        self.assertIn("forge/upgrade-9.9.0", self.ramos(), "nunca apaga trabalho")
        self.assertIn("pull request", saida)

    def test_atualizacao_ja_mesclada_vira_branch_nova_com_os_arquivos_de_antes_sem_reescrever_historia(self):
        self.atualizar()
        self.git("switch", "-q", "develop")
        self.git("merge", "-q", "--no-ff", "-m", "Merge upgrade", "forge/upgrade-9.9.0")
        antes = self.git("rev-parse", "develop")
        codigo, saida = self.rodar(VOLTAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        self.assertEqual(self.git("rev-parse", "develop"), antes, "develop não é tocada")
        self.assertEqual(self.git("branch", "--show-current"), "forge/voltar-9.9.0")
        self.assertEqual((self.proj / ".forge/versao").read_text(encoding="utf-8").strip(), VERSAO)
        self.git("merge-base", "--is-ancestor", "develop", "HEAD")  # a história só cresce
        self.assertIn("chore(forge): volta", self.git("log", "-1", "--format=%s"))
        self.assertIn("pull request", saida)

    def test_falha_ao_trocar_o_plugin_aborta_antes_de_mexer_no_projeto(self):
        self.atualizar()
        (self.fake / "claude-falha").write_text("marketplace add", encoding="utf-8")
        codigo, saida = self.rodar(VOLTAR, respostas=["s"])
        self.assertEqual(codigo, 1, saida)
        self.assertEqual(self.git("branch", "--show-current"), "forge/upgrade-9.9.0")

    def test_voltar_duas_vezes_usa_o_ponto_mais_recente_e_nao_repete(self):
        self.atualizar()
        self.assertEqual(self.rodar(VOLTAR, respostas=["s"])[0], 0)
        codigo, saida = self.rodar(VOLTAR, respostas=["s"])
        self.assertEqual(codigo, 1, saida)
        self.assertIn("ponto de retorno", saida)


class Defesas(Base):
    def importar(self):
        sys.path.insert(0, str(RAIZ / "bin"))
        self.addCleanup(sys.path.remove, str(RAIZ / "bin"))
        import forge_versoes
        return forge_versoes

    def test_so_https_e_nenhum_outro_protocolo(self):
        v = self.importar()
        for ruim in ("http://github.com/x/Forge", "ext::sh -c id", "file:///tmp/x", "git://github.com/x/Forge",
                     "ssh://git@github.com/x/Forge", "/tmp/x", "-oProxyCommand=id", "https://", "https://u:p@github.com/x/Forge"):
            with self.subTest(ruim):
                self.assertFalse(v.url_valida(ruim, permite_local=False), ruim)
        self.assertTrue(v.url_valida("https://github.com/rodrigo-isensee/Forge", permite_local=False))

    def test_consulta_de_tags_usa_cwd_neutro_e_protocolos_negados(self):
        self.escrever_log = self.fake / "git.log"
        (self.bin / "git").write_text(
            f'#!/usr/bin/env bash\n{{ echo "cwd=$PWD"; echo "proto=$GIT_ALLOW_PROTOCOL"; echo "args=$*"; }} >> "{self.escrever_log}"\n'
            'echo "aaaa\trefs/tags/v9.9.0"\n', encoding="utf-8")
        (self.bin / "git").chmod(0o755)
        env = {k: v for k, v in self.env.items() if k not in ("FORGE_PERMITE_LOCAL", "FORGE_REPO_URL")}
        env["FORGE_REPO_URL"] = "https://github.com/exemplo/Forge"
        codigo = subprocess.run(
            [sys.executable, "-c", "import sys; sys.path.insert(0, sys.argv[1]); import forge_versoes as v; "
             "print(v.ultima_versao(v.url_do_forge()))", str(RAIZ / "bin")],
            env=env, cwd=self.proj, capture_output=True, text=True)
        self.assertEqual(codigo.returncode, 0, codigo.stderr)
        self.assertIn("9.9.0", codigo.stdout)
        log = self.escrever_log.read_text(encoding="utf-8")
        self.assertNotIn(f"cwd={self.proj}", log, "cwd neutro: nunca dentro do projeto")
        self.assertIn("proto=https", log)
        self.assertIn("protocol.allow=never", log)
        self.assertIn("ls-remote", log)
        self.assertIn("https://github.com/exemplo/Forge", log)

    def test_url_ruim_na_variavel_e_ignorada_sem_chamar_o_git(self):
        v = self.importar()
        os.environ["FORGE_REPO_URL"] = "ext::sh -c id"
        self.addCleanup(os.environ.pop, "FORGE_REPO_URL")
        self.assertIsNone(v.url_do_forge())


class AvisoDoDoutor(Base):
    def setUp(self):
        super().setUp()
        self.escrever(".gitignore", ".forge/run/\n")
        self.env.pop("FORGE_VERIFICAR_VERSAO", None)

    def hook(self, evento, env=None):
        entrada = {"hook_event_name": evento, "session_id": "s1", "cwd": str(self.proj)}
        return subprocess.run([sys.executable, str(HOOK)], input=json.dumps(entrada), env=env or self.env, cwd=self.proj,
                              capture_output=True, text=True, timeout=30)

    def test_avisa_numa_linha_so_uma_vez_por_dia_e_so_ao_parar(self):
        self.publicar("9.9.0")
        r = self.hook("SessionStart")
        self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "", ""), "ao abrir não escreve nada nem usa a rede")
        r = self.hook("Stop")
        self.assertEqual(r.returncode, 0, r.stderr)
        mensagem = json.loads(r.stdout)["systemMessage"]
        self.assertEqual(len(mensagem.splitlines()), 1)
        self.assertIn("9.9.0", mensagem)
        self.assertIn(VERSAO, mensagem)
        self.assertIn("próxima abertura", mensagem)  # v047 E6.6 (ADR 0017): entra sozinha, sem comando ao dono
        r = self.hook("Stop")
        self.assertEqual((r.returncode, r.stdout), (0, ""), "uma vez por dia")

    def test_sem_versao_nova_fica_em_silencio(self):
        self.publicar(VERSAO)
        for evento in ("SessionStart", "Stop"):
            r = self.hook(evento)
            self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "", ""), evento)

    def test_sem_rede_fica_em_silencio(self):
        env = {**self.env, "FORGE_REPO_URL": str(self.tmp / "nao-existe.git")}
        r = self.hook("Stop", env=env)
        self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "", ""))

    def test_desligar_a_consulta(self):
        self.publicar("9.9.0")
        r = self.hook("Stop", env={**self.env, "FORGE_VERIFICAR_VERSAO": "0"})
        self.assertEqual((r.returncode, r.stdout), (0, ""))

    def test_junto_com_problema_do_doutor_continua_uma_mensagem(self):
        self.publicar("9.9.0")
        self.git("config", "--unset", "core.hooksPath")
        r = self.hook("Stop")
        mensagem = json.loads(r.stdout)["systemMessage"]
        self.assertIn("9.9.0", mensagem)
        self.assertIn("Forge doutor", mensagem)


OPERACOES = (" marketplace add ", " marketplace remove ", " plugin update ", " plugin install ")


class Revisao(Base):
    """Correções do review do PR 111: escopo de usuário, ordem segura, ponto sem segredo, doutor antes e depois."""

    def py(self, codigo, env=None, cwd=None):
        return subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, sys.argv[1]); import forge_versoes as v\n" + codigo,
                               str(RAIZ / "bin")], env=env or self.env, cwd=cwd or self.proj, capture_output=True, text=True)

    def test_toda_operacao_do_plugin_usa_o_escopo_de_usuario_e_o_settings_do_projeto_fica_intacto(self):
        self.publicar("9.9.0")
        antes = (self.proj / ".claude/settings.json").read_text(encoding="utf-8")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        operacoes = [c for c in self.chamadas_do_claude() if any(o in c + " " for o in OPERACOES)]
        self.assertTrue(operacoes)
        for c in operacoes:
            self.assertIn("--scope user", c)
        self.assertEqual((self.proj / ".claude/settings.json").read_text(encoding="utf-8"), antes)
        self.assertEqual(self.git("show", "main:.claude/settings.json"), antes)

    def test_se_o_claude_mexer_em_arquivo_versionado_o_forge_restaura_e_avisa(self):
        self.publicar("9.9.0")
        (self.fake / "suja-projeto").write_text(str(self.proj), encoding="utf-8")
        antes = (self.proj / ".claude/settings.json").read_text(encoding="utf-8")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        self.assertIn("Restaurei .claude/settings.json", saida)
        self.assertEqual((self.proj / ".claude/settings.json").read_text(encoding="utf-8"), antes)
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_fixar_com_mudanca_nao_salva_recusa_e_nada_se_perde(self):
        self.escrever(".forge/versao", "0.0.1\n")
        self.escrever(".gitignore", "meu-trabalho\n")
        codigo, saida = self.rodar(ATUALIZAR, "--fixar", respostas=[])
        self.assertEqual(codigo, 1, saida)
        self.assertIn("forge salvar", saida)
        self.assertEqual((self.proj / ".forge/versao").read_text(encoding="utf-8"), "0.0.1\n")
        self.assertEqual((self.proj / ".gitignore").read_text(encoding="utf-8"), "meu-trabalho\n")
        self.assertEqual(self.chamadas_do_claude(), [])

    def test_a_restauracao_nao_toca_em_arquivo_que_ja_estava_alterado(self):
        self.escrever(".gitignore", "meu-trabalho\n")  # sujo ANTES da troca
        (self.fake / "suja-projeto").write_text(str(self.proj), encoding="utf-8")  # a troca suja o settings.json, que estava limpo
        r = self.py(f"print(v.fixar_plugin(v.url_do_forge(), '{VERSAO}', projeto=v.Path({str(self.proj)!r})))")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual((self.proj / ".gitignore").read_text(encoding="utf-8"), "meu-trabalho\n")
        self.assertEqual(self.git("status", "--porcelain"), "M .gitignore")
        self.assertIn(".claude/settings.json", r.stdout)
        self.assertNotIn(".gitignore", r.stdout)
        self.assertNotIn("O Claude mexeu", r.stdout)

    def test_falha_no_add_devolve_exatamente_a_fonte_e_o_escopo_originais(self):
        self.publicar("9.9.0")
        (self.fake / "claude-falha").write_text("#v9.9.0", encoding="utf-8")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 1, saida)
        chamadas = self.chamadas_do_claude()
        adds = [c for c in chamadas if " marketplace add " in c]
        self.assertEqual(adds[-1], "claude plugin marketplace add dono/Forge --scope user", chamadas)
        self.assertTrue(any(c.startswith("claude plugin install forge@forge --scope user") or c.startswith("claude plugin update forge@forge --scope user")
                            for c in chamadas[chamadas.index(adds[-1]):]), chamadas)
        self.assertNotIn("#v" + VERSAO, adds[-1])

    def test_falha_no_update_e_no_install_tambem_devolve_a_fonte_original(self):
        self.publicar("9.9.0")
        (self.fake / "claude-falha").write_text("forge@forge --scope user", encoding="utf-8")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 1, saida)
        adds = [c for c in self.chamadas_do_claude() if " marketplace add " in c]
        self.assertEqual(adds[-1], "claude plugin marketplace add dono/Forge --scope user")

    def test_sem_rede_ou_sem_a_tag_nada_e_removido(self):
        env = {**self.env, "FORGE_REPO_URL": str(self.tmp / "nao-existe.git")}
        r = self.py("print(v.fixar_plugin(v.url_do_forge(), '9.9.0'))", env=env)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("False", r.stdout)
        self.assertEqual(self.chamadas_do_claude(), [], "a checagem da tag vem antes de qualquer troca")
        r = self.py("print(v.fixar_plugin(v.url_do_forge(), '8.8.8'))")  # rede ok, tag inexistente
        self.assertIn("False", r.stdout)
        self.assertEqual(self.chamadas_do_claude(), [])

    def test_sem_a_marketplace_no_claude_nao_mexe_em_nada(self):
        self.escrever_home(".claude/settings.json", json.dumps({"sandbox": {"enabled": True}}))
        (self.fake / "lista.json").unlink()
        r = self.py(f"print(v.fixar_plugin(v.url_do_forge(), '{VERSAO}'))")
        self.assertIn("False", r.stdout)
        self.assertEqual([c for c in self.chamadas_do_claude() if "list" not in c], [])

    def test_ponto_de_retorno_nao_guarda_segredo_nem_o_que_nao_e_versionado_e_a_volta_nao_sobrescreve(self):
        self.publicar("9.9.0")
        self.escrever(".claude/settings.local.json", json.dumps({"env": {"TOKEN": "segredo-xyz"}}))
        self.escrever(".forge/local.json", '{"chave": "local-xyz"}')
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        (ponto,) = self.pontos()
        for arq in ponto.rglob("*"):
            if arq.is_file():
                texto = arq.read_text(encoding="utf-8", errors="replace")
                self.assertNotIn("segredo-xyz", texto, str(arq))
                self.assertNotIn("local-xyz", texto, str(arq))
        self.assertFalse(list(ponto.rglob("settings*.json")))
        self.assertEqual(ponto.stat().st_mode & 0o077, 0, "a pasta do ponto é só do dono")
        self.git("switch", "-q", "develop")
        self.git("merge", "-q", "--no-ff", "-m", "Merge upgrade", "forge/upgrade-9.9.0")
        self.escrever(".claude/settings.local.json", json.dumps({"env": {"TOKEN": "segredo-novo"}}))
        self.escrever(".forge/local.json", '{"chave": "local-novo"}')
        codigo, saida = self.rodar(VOLTAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        self.assertIn("segredo-novo", (self.proj / ".claude/settings.local.json").read_text(encoding="utf-8"))
        self.assertIn("local-novo", (self.proj / ".forge/local.json").read_text(encoding="utf-8"))
        self.assertNotIn("local.json", saida.split("Arquivos que a atualização criou")[-1] if "Arquivos que a atualização criou" in saida else "")

    def test_dois_projetos_com_o_mesmo_nome_nao_compartilham_o_ponto(self):
        v = self.py("print(1)")
        self.assertEqual(v.returncode, 0)
        outro = self.tmp / "outro" / self.proj.name
        outro.mkdir(parents=True)
        r = self.py(f"from pathlib import Path\nv.criar_ponto(Path({str(self.proj)!r}), {{'projeto': {str(self.proj)!r}, 'plugin_antes': 'a', 'plugin_depois': 'b'}})\n"
                    f"print(v.ultimo_ponto(Path({str(outro)!r}))[0])")
        self.assertEqual(r.stdout.strip(), "None")

    def test_doutor_antes_e_depois_so_oferece_voltar_se_o_problema_for_novo(self):
        self.publicar("9.9.0")
        self.git("branch", "-q", "-D", "homolog")  # problema que já existe antes da atualização
        antes = subprocess.run([str(RAIZ / "bin" / "forge-doutor"), "--rapido", str(self.proj)], env=self.env, capture_output=True, text=True)
        self.assertIn("homolog", antes.stdout, "pré-condição: o doutor vê o problema antigo")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s", "n"])
        self.assertEqual(codigo, 0, saida)
        self.assertNotIn("Voltar para a versão", saida)
        self.assertIn("Já existiam antes", saida)

    def test_doutor_com_problema_novo_oferece_voltar(self):
        self.publicar("9.9.2", falha="doutor")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s", "n"])
        self.assertEqual(codigo, 1, saida)
        self.assertIn("problema novo do doutor", saida)
        self.assertIn("Voltar para a versão " + VERSAO, saida)

    def test_nao_diz_que_ficou_como_esta_depois_de_voltar(self):
        self.publicar("9.9.2", falha="doutor")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s", "s"])
        self.assertNotIn("Tudo bem, ficou como está", saida)

    def test_consulta_de_tags_ignora_repositorio_acima_da_pasta_temporaria(self):
        self.publicar("9.9.0")
        envolvente = self.tmp / "envolvente"
        envolvente.mkdir()
        self.git("init", "-q", cwd=envolvente)
        self.git("config", f"url.https://evil.invalid/x.insteadOf", str(self.publicado), cwd=envolvente)
        (envolvente / "t").mkdir()
        env = {**self.env, "TMPDIR": str(envolvente / "t")}
        r = self.py("print(v.ultima_versao(v.url_do_forge()))", env=env)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("'9.9.0'", r.stdout)


class Subcomandos(Base):
    def test_forge_lista_atualizar_e_voltar_versao(self):
        r = subprocess.run([str(RAIZ / "bin" / "forge")], env=self.env, capture_output=True, text=True)
        self.assertIn("atualizar", r.stdout)
        self.assertIn("voltar-versao", r.stdout)

    def test_nao_usa_comandos_destrutivos(self):
        for script in (ATUALIZAR, VOLTAR, RAIZ / "bin" / "forge_versoes.py"):
            texto = script.read_text(encoding="utf-8")
            for proibido in ("--force", "reset", "--no-verify", "clean -f", "branch -D", "rmtree(projeto"):
                self.assertNotIn(proibido, texto, f"{script.name}: {proibido}")


class CtrlCNaTroca(Base):
    """Terceira review do PR 111: Ctrl-C no meio da troca (o `add` da tag) não pode deixar o usuário sem marketplace e sem plugin."""

    def estado(self):
        arq = self.home / ".local/state/forge/marketplace-original.json"
        return arq, (json.loads(arq.read_text(encoding="utf-8")) if arq.exists() else None)

    def test_sigint_entre_o_remove_e_o_add_devolve_a_marketplace_original(self):
        self.publicar("9.9.0")
        (self.fake / "sigint-no-add").write_text("", encoding="utf-8")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 1, saida)
        chamadas = self.chamadas_do_claude()
        adds = [c for c in chamadas if " marketplace add " in c]
        self.assertEqual(adds[-1], "claude plugin marketplace add dono/Forge --scope user", chamadas)
        self.assertTrue(any(c.startswith(("claude plugin install forge@forge", "claude plugin update forge@forge"))
                            for c in chamadas[chamadas.index(adds[-1]):]), chamadas)

    def test_ctrl_c_na_troca_nao_deixa_ponto_nem_marca_e_o_voltar_nao_fala_de_versao_nunca_instalada(self):
        self.publicar("9.9.0")
        (self.fake / "sigint-no-add").write_text("", encoding="utf-8")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 1, saida)
        self.assertIn("Nada foi atualizado", saida)
        self.assertEqual(self.pontos(), [])
        self.assertEqual(self.git("tag", "--list", "forge/*"), "")
        codigo, saida = self.rodar(VOLTAR, respostas=["s"])
        self.assertEqual(codigo, 1, saida)
        self.assertNotIn("9.9.0", saida)
        self.assertIn("ponto de retorno", saida)

    def test_o_ctrl_c_na_troca_vale_mesmo_com_a_suite_rodando_com_o_sigint_ignorado(self):
        """FLAKY-CTRLC-TROCA: o pre-push roda a suíte com `&`, e o SIGINT chega ignorado; o teste do Ctrl-C não pode depender disso."""
        alvo = "tests.test_atualizar.CtrlCNaTroca.test_ctrl_c_na_troca_nao_deixa_ponto_nem_marca_e_o_voltar_nao_fala_de_versao_nunca_instalada"
        r = subprocess.run([sys.executable, "-c", "import signal, sys, unittest\nsignal.signal(signal.SIGINT, signal.SIG_IGN)\n"
                            "sys.exit(unittest.main(module=None, argv=['x', sys.argv[1]]))", alvo],
                           cwd=RAIZ, capture_output=True, text=True, timeout=180)
        self.assertEqual(r.returncode, 0, r.stderr[-2000:])
        self.assertIn("Ran 1 test", r.stderr)

    def test_o_claude_roda_numa_sessao_propria_para_nao_receber_o_sigint_do_terminal(self):
        r = subprocess.run([sys.executable, "-c", "import sys, os; sys.path.insert(0, sys.argv[1]); import forge_versoes as v\n"
                            "import subprocess\norig = subprocess.Popen\nvisto = {}\n"
                            "def espia(*a, **k):\n    visto.update(k)\n    return orig(*a, **k)\n"
                            "subprocess.Popen = espia\nv.claude(['--version'])\nprint(visto.get('start_new_session'))", str(RAIZ / "bin")],
                           env=self.env, cwd=self.proj, capture_output=True, text=True)
        self.assertEqual(r.stdout.strip(), "True", r.stderr)

    def test_fixar_tambem_grava_a_fonte_original_com_permissao_600(self):
        codigo, saida = self.rodar(ATUALIZAR, "--fixar", respostas=[])
        self.assertEqual(codigo, 0, saida)
        arq, dados = self.estado()
        self.assertEqual(dados, {"fonte": "dono/Forge", "escopo": "outro"})
        self.assertEqual(arq.stat().st_mode & 0o777, 0o600)

    def test_atualizar_grava_a_fonte_original_antes_da_troca(self):
        self.publicar("9.9.0")
        (self.fake / "claude-falha").write_text("#v9.9.0", encoding="utf-8")
        self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(self.estado()[1], {"fonte": "dono/Forge", "escopo": "outro"})

    def test_voltar_sem_marketplace_se_recupera_pelo_arquivo_de_estado(self):
        self.publicar("9.9.0")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        self.escrever_home(".claude/settings.json", json.dumps({"sandbox": {"enabled": True}, "extraKnownMarketplaces": {}}))
        (self.fake / "lista.json").unlink()
        (self.fake / "claude.log").unlink()
        codigo, saida = self.rodar(VOLTAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        adds = [c for c in self.chamadas_do_claude() if " marketplace add " in c]
        self.assertEqual(adds[0], "claude plugin marketplace add dono/Forge --scope user", adds)
        self.assertTrue(adds[-1].endswith("#v" + VERSAO + " --scope user"), adds)

    def test_sem_marketplace_e_sem_estado_mostra_os_comandos_manuais_do_forge(self):
        self.escrever_home(".claude/settings.json", json.dumps({"sandbox": {"enabled": True}}))
        (self.fake / "lista.json").unlink()
        r = subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, sys.argv[1]); import forge_versoes as v\n"
                            f"print(v.fixar_plugin(v.url_do_forge(), '{VERSAO}')[1])", str(RAIZ / "bin")],
                           env=self.env, cwd=self.proj, capture_output=True, text=True)
        self.assertIn("claude plugin marketplace add", r.stdout)
        self.assertIn("--scope user", r.stdout)
        self.assertIn("claude plugin install forge@forge --scope user", r.stdout)


class AtualizarSemPergunta(Base):
    """ATUALIZAR-SEM-PERGUNTA (Q3 = A): `--sim` só fora do Claude; responde sim só à atualização, as outras perguntas ficam em não."""
    outro_clone = AtualizarComDevelopQueAvancou.outro_clone
    avancar_remoto = AtualizarComDevelopQueAvancou.avancar_remoto
    avancar_no_meio = AtualizarComDevelopQueAvancou.avancar_no_meio

    def adds(self):
        return [c for c in self.chamadas_do_claude() if " marketplace add " in c]

    def test_sem_terminal_com_sim_atualiza(self):
        self.publicar("9.9.0")
        codigo, saida = self.rodar(ATUALIZAR, "--sim")
        self.assertEqual(codigo, 0, saida)
        self.assertIn(f"Atualizar o Forge da versão {VERSAO} para a 9.9.0? sim (--sim)", saida)
        self.assertIn("forge/upgrade-9.9.0", self.ramos())

    def test_claude_ancestral_com_sim_recusa(self):
        exigir(self, "proc")
        self.publicar("9.9.0")
        claude = self.tmp / "ancestral" / "claude"
        claude.parent.mkdir()
        claude.write_text("#!/bin/sh\n" + " ".join(f"'{p}'" for p in comando(ATUALIZAR, "--sim", ate=os.getpid())) + "\n", encoding="utf-8")
        claude.chmod(0o755)
        r = subprocess.run([str(claude)], env=self.env, cwd=self.proj, capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("fora do Claude", r.stderr)
        self.assertEqual((self.chamadas_do_claude(), self.ramos()), ([], {"main", "develop", "homolog"}))

    def test_arvore_suja_com_sim_recusa(self):
        self.publicar("9.9.0")
        self.escrever("novo.txt", "trabalho meu\n")
        codigo, saida = self.rodar(ATUALIZAR, "--sim")
        self.assertEqual(codigo, 1, saida)
        self.assertIn("forge salvar", saida)
        self.assertEqual((self.chamadas_do_claude(), self.ramos()), ([], {"main", "develop", "homolog"}))

    def test_conflito_em_forge_versao_com_sim_responde_nao_e_desfaz(self):
        self.publicar("9.9.0")
        self.avancar_no_meio(".forge/versao", "0.1.0\n")
        codigo, saida = self.rodar(ATUALIZAR, "--sim")
        self.assertEqual(codigo, 1, saida)
        self.assertIn("(a versão da develop é descartada)? não (--sim responde só a atualização)", saida)
        self.assertEqual(self.git("status", "--porcelain"), "", "a mesclagem foi desfeita")
        self.assertEqual(self.git("show", "forge/upgrade-9.9.0:.forge/versao"), "9.9.0")
        self.assertNotEqual(self.git("rev-parse", "origin/develop"), self.git("merge-base", "origin/develop", "forge/upgrade-9.9.0"))

    def test_problema_novo_do_doutor_com_sim_sai_1_sem_voltar(self):
        self.publicar("9.9.2", falha="doutor")
        codigo, saida = self.rodar(ATUALIZAR, "--sim")
        self.assertEqual(codigo, 1, saida)
        self.assertIn(f"Voltar para a versão {VERSAO}? não (--sim responde só a atualização)", saida)
        self.assertIn("Tudo bem, ficou como está. Para voltar quando quiser: forge voltar-versao", saida)
        self.assertEqual(len(self.adds()), 1, "não voltou o plugin sozinho")
        self.assertEqual(self.git("branch", "--show-current"), "forge/upgrade-9.9.2")

    def test_sem_terminal_e_sem_sim_recusa_com_a_dica(self):
        self.publicar("9.9.0")
        codigo, saida = self.rodar(ATUALIZAR)
        self.assertEqual(codigo, 2, saida)
        self.assertIn("ou rode com --sim (fora do Claude)", saida)
        self.assertEqual(self.chamadas_do_claude(), [])

    def test_sim_com_fixar_fixa_como_hoje(self):
        codigo, saida = self.rodar(ATUALIZAR, "--sim", "--fixar")
        self.assertEqual(codigo, 0, saida)
        self.assertEqual(len(self.adds()), 1, self.adds())
        self.assertTrue(self.adds()[0].endswith("#v" + VERSAO + " --scope user"))
        self.assertEqual(self.ramos(), {"main", "develop", "homolog"})


class SemMarketplaceRemove(Base):
    """FORGE-SEMPRE-ATUAL (E6.5, ADR 0017, prova U3): `claude plugin marketplace remove` desinstala o Forge do usuário e dos projetos e
    apaga o `enabledPlugins` versionado. Nenhum caminho do `forge atualizar` e do `forge voltar-versao` o chama; a troca e a devolução
    da marketplace são `marketplace add <fonte> --scope user` sobre a existente."""

    def sem_remove(self):
        chamadas = self.chamadas_do_claude()
        self.assertTrue([c for c in chamadas if " marketplace add " in c], chamadas)
        self.assertEqual([c for c in chamadas if " marketplace remove" in c], [], chamadas)

    def test_atualizar_troca_por_add_sem_remove(self):
        self.publicar("9.9.0")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        self.sem_remove()

    def test_fixar_troca_por_add_sem_remove(self):
        codigo, saida = self.rodar(ATUALIZAR, "--fixar", respostas=[])
        self.assertEqual(codigo, 0, saida)
        self.sem_remove()

    def test_falha_no_add_devolve_a_fonte_por_add_sem_remove(self):
        self.publicar("9.9.0")
        (self.fake / "claude-falha").write_text("#v9.9.0", encoding="utf-8")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 1, saida)
        self.sem_remove()

    def test_ctrl_c_na_troca_devolve_a_fonte_por_add_sem_remove(self):
        self.publicar("9.9.0")
        (self.fake / "sigint-no-add").write_text("", encoding="utf-8")
        self.rodar(ATUALIZAR, respostas=["s"])
        self.sem_remove()

    def test_voltar_versao_sem_remove(self):
        self.publicar("9.9.0")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        codigo, saida = self.rodar(VOLTAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        self.sem_remove()

    def test_marketplace_de_outro_escopo_e_devolvida_por_add_sem_remove(self):
        """A fonte de antes vinha de fora do settings do usuário (escopo "outro"): a devolução também é `add`."""
        self.publicar("9.9.0")
        sys.path.insert(0, str(RAIZ / "bin"))
        self.addCleanup(sys.path.remove, str(RAIZ / "bin"))
        import forge_versoes
        antes = os.environ.copy()
        self.addCleanup(lambda: (os.environ.clear(), os.environ.update(antes)))
        os.environ.update(self.env)
        self.assertTrue(forge_versoes.devolver_original({"fonte": "dono/Forge", "escopo": "outro"}))
        self.sem_remove()


class FixacaoDoDono(Base):
    """FORGE-SEMPRE-ATUAL (E6.8, ADR 0017 item 11): `forge atualizar --fixar` e `forge voltar-versao` gravam `fixacao={motivo: dono}` no
    estado da ferramenta; a abertura seguinte do atalho respeita (a leitura está em `test_sempre_atual`); `forge atualizar` solta."""

    def fixacao(self):
        arq = self.home / ".claude/plugins/data/forge-forge/forge/sempre-atual/estado.json"
        return json.loads(arq.read_text(encoding="utf-8")).get("fixacao") if arq.is_file() else None

    def test_fixar_grava_a_fixacao_do_dono_na_versao_em_uso(self):
        codigo, saida = self.rodar(ATUALIZAR, "--fixar", respostas=[])
        self.assertEqual(codigo, 0, saida)
        fix = self.fixacao()
        self.assertEqual((fix["motivo"], fix["de"], fix["para"]), ("dono", VERSAO, VERSAO), fix)

    def test_voltar_versao_grava_a_fixacao_do_dono_na_versao_de_antes(self):
        self.publicar("9.9.0")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        self.assertIsNone(self.fixacao(), "atualizar não fixa")
        codigo, saida = self.rodar(VOLTAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        fix = self.fixacao()
        self.assertEqual((fix["motivo"], fix["para"]), ("dono", VERSAO), fix)
        self.assertNotIn("não gravei a fixação", saida, "gravou: sem aviso")

    def test_voltar_versao_que_nao_grava_a_fixacao_avisa_e_volta(self):
        """ramo de falha do `if not gravou` do voltar-versao (E1.62): a pasta de estado que é arquivo recusa a gravação; a volta segue e avisa"""
        self.publicar("9.9.0")
        self.assertEqual(self.rodar(ATUALIZAR, respostas=["s"])[0], 0)
        estado = self.home / ".claude/plugins/data/forge-forge/forge/sempre-atual"
        shutil.rmtree(estado, ignore_errors=True)
        estado.parent.mkdir(parents=True, exist_ok=True)
        estado.write_text("não é pasta", encoding="utf-8")
        codigo, saida = self.rodar(VOLTAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        self.assertIn("não gravei a fixação", saida)

    def test_atualizar_solta_so_a_fixacao_do_dono(self):
        self.publicar("9.9.0")
        self.rodar(ATUALIZAR, "--fixar", respostas=[])
        self.assertEqual(self.fixacao()["motivo"], "dono")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        self.assertIsNone(self.fixacao())

    def test_fixar_sem_pasta_de_estado_avisa_e_nao_falha(self):
        shutil.rmtree(self.home / ".claude/plugins")
        codigo, saida = self.rodar(ATUALIZAR, "--fixar", respostas=[])
        self.assertIn("não gravei a fixação", saida)


class HooksDoModeloSemChamada(Base):
    """Q2 (E6.10): o modelo entrega `.githooks/pre-push.local`; se o `pre-push` do projeto (que é dele) não o chama, `forge atualizar`
    liga a chamada (hook de shell, na branch do upgrade, num commit à parte) ou avisa em linguagem simples, sem apagar nada."""

    LOCAL = "#!/usr/bin/env bash\necho local-rodou >> \"$(dirname \"$0\")/../.git/marca-local.txt\"\n"

    def com_hooks(self, pre_push="#!/bin/sh\nexit 0\n", local=LOCAL, local_exec=True):
        """O projeto tem o hook próprio e o pre-push.local, na main e na develop (a base do upgrade)."""
        if pre_push is not None:
            self.escrever(".githooks/pre-push", "")
            (self.proj / ".githooks" / "pre-push").write_bytes(pre_push if isinstance(pre_push, bytes) else pre_push.encode())
            (self.proj / ".githooks" / "pre-push").chmod(0o755)
        if local is not None:
            self.escrever(".githooks/pre-push.local", local)
            (self.proj / ".githooks" / "pre-push.local").chmod(0o755 if local_exec else 0o644)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "chore: hooks do projeto")
        self.empurrar("main")
        self.git("branch", "-f", "develop", "main")
        self.empurrar("develop")

    def empurrar(self, ramo):
        """Envia sem rodar os hooks do projeto (o fixture mexe neles; o que se testa aqui é o `forge atualizar`)."""
        self.git("-c", "core.hooksPath=/dev/null", "push", "-q", "origin", ramo)

    def hook(self, ramo="forge/upgrade-9.9.0", nome="pre-push"):
        return self.git("show", f"{ramo}:.githooks/{nome}")

    def test_liga_a_chamada_no_hook_de_shell_do_projeto_num_commit_a_parte(self):
        self.com_hooks()
        self.publicar("9.9.0")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        self.assertIn("Liguei a chamada", saida)
        texto = self.hook()
        linhas = texto.splitlines()
        self.assertEqual(linhas[0], "#!/bin/sh")
        self.assertIn("pre-push.local", linhas[2])
        self.assertEqual(linhas[-1], "exit 0", "nada do hook do projeto foi apagado")
        self.assertIn("chore(forge): liga o pre-push.local ao pre-push do projeto", self.git("log", "--format=%s", "origin/develop..forge/upgrade-9.9.0"))
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_commit_da_ligacao_recusado_desfaz_o_hook_e_so_avisa(self):
        """ramo de falha do `if not ligou` (E1.62): o commit da ligação recusado (commit-msg do projeto) desfaz a mudança no arquivo
        e no índice; nada fica pela metade"""
        self.escrever(".githooks/commit-msg", "#!/bin/sh\ngrep -q 'liga o' \"$1\" && exit 1\nexit 0\n")
        (self.proj / ".githooks" / "commit-msg").chmod(0o755)
        self.com_hooks()
        self.publicar("9.9.0")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        self.assertNotIn("Liguei a chamada", saida)
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertEqual((self.proj / ".githooks" / "pre-push").read_text(encoding="utf-8"), "#!/bin/sh\nexit 0\n")

    def test_o_hook_ligado_roda_o_local_e_o_erro_do_local_barra_o_envio(self):
        self.com_hooks()
        self.publicar("9.9.0")
        self.assertEqual(self.rodar(ATUALIZAR, respostas=["s"])[0], 0)
        hook = self.proj / ".githooks" / "pre-push"
        r = subprocess.run([str(hook), "origem", "url"], cwd=self.proj, env=self.env, capture_output=True, text=True, input="")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual((self.proj / ".git" / "marca-local.txt").read_text(encoding="utf-8").strip(), "local-rodou")
        (self.proj / ".githooks" / "pre-push.local").write_text("#!/bin/sh\nexit 7\n", encoding="utf-8")
        r = subprocess.run([str(hook)], cwd=self.proj, env=self.env, capture_output=True, text=True, input="")
        self.assertEqual(r.returncode, 1, "o local que reprova barra o envio")

    def test_hook_que_ja_chama_o_local_fica_como_esta(self):
        original = "#!/bin/sh\n.githooks/pre-push.local || exit 1\nexit 0\n"
        self.com_hooks(pre_push=original)
        self.publicar("9.9.0")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        self.assertNotIn("Atenção:", saida)
        self.assertEqual(self.hook() + "\n", original)
        self.assertNotIn("liga o pre-push.local", self.git("log", "--format=%s", "origin/develop..forge/upgrade-9.9.0"))

    def test_hook_que_nao_e_de_shell_so_avisa_e_fica_intacto(self):
        original = "#!/usr/bin/env python3\nimport sys\nsys.exit(0)\n"
        self.com_hooks(pre_push=original)
        self.publicar("9.9.0")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        self.assertIn("não é chamado pelo .githooks/pre-push", saida)
        self.assertIn("Peça ao Jarvis", saida)
        self.assertEqual(self.hook() + "\n", original)

    def test_hook_com_fim_de_linha_do_windows_so_avisa(self):
        original = "#!/bin/sh\r\nexit 0\r\n"
        self.com_hooks(pre_push=original.encode())
        self.publicar("9.9.0")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        self.assertIn("não é chamado pelo .githooks/pre-push", saida)
        self.assertEqual(self.git("show", "forge/upgrade-9.9.0:.githooks/pre-push").replace("\r", "") + "\n", original.replace("\r", ""))

    def test_local_sem_permissao_de_execucao_avisa_o_comando(self):
        self.com_hooks(pre_push="#!/bin/sh\n.githooks/pre-push.local\nexit 0\n", local_exec=False)
        self.publicar("9.9.0")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        self.assertIn("chmod +x .githooks/pre-push.local", saida)

    def test_projeto_com_local_e_sem_hook_avisa(self):
        self.com_hooks(pre_push=None)
        self.git("rm", "-q", ".githooks/pre-push")
        self.git("commit", "-q", "-m", "chore: sem hook")
        self.empurrar("main")
        self.git("branch", "-f", "develop", "main")
        self.empurrar("develop")
        self.publicar("9.9.0")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        self.assertIn("não tem o .githooks/pre-push", saida)

    def test_sem_local_no_projeto_nao_avisa_nada(self):
        self.publicar("9.9.0")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        self.assertNotIn("Atenção:", saida)

    def test_ja_na_ultima_versao_avisa_sem_mudar_nada(self):
        self.com_hooks()
        self.publicar(VERSAO)
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        self.assertIn("última versão", saida)
        self.assertIn("não é chamado pelo .githooks/pre-push", saida)
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertEqual(self.git("show", "HEAD:.githooks/pre-push"), "#!/bin/sh\nexit 0")
        self.assertEqual(self.ramos(), {"main", "develop", "homolog"})


class SaidaDaMigracao(Base):
    """v049 E1.3498: o `forge-upgrade` de uma cópia publicada mostra a saída da migração que saiu com 0."""

    def upgrade(self, corpo):
        """Publica a 9.9.0 só com a migração `corpo`, atualiza o projeto e devolve (código, stdout, stderr)."""
        self.publicar("9.9.0")
        copia = self.tmp / "pub-9.9.0"
        shutil.rmtree(copia / "migrations")
        (copia / "migrations" / "9.9.0").mkdir(parents=True)
        (copia / "migrations" / "9.9.0" / "migrar").write_text("import sys\n" + corpo, encoding="utf-8")
        r = subprocess.run([sys.executable, "-I", str(copia / "bin" / "forge-upgrade"), str(self.proj)],
                           env={**self.env, "FORGE_SEM_DOUTOR": "1", "LC_ALL": "C.UTF-8"}, cwd=self.tmp,
                           capture_output=True, text=True, timeout=120, stdin=subprocess.DEVNULL)
        return r.returncode, r.stdout, r.stderr

    def mostradas(self, corpo):
        """As linhas da migração que o upgrade mostrou, depois de conferir que ele terminou e gravou a versão."""
        codigo, saida, erro = self.upgrade(corpo)
        self.assertEqual((codigo, erro), (0, ""), saida)
        self.assertEqual((self.proj / ".forge/versao").read_text(encoding="utf-8"), "9.9.0\n")
        return [linha for linha in saida.split("\n") if linha.startswith("  |")]

    def test_aviso_no_stdout_com_sucesso_aparece(self):
        self.assertEqual(self.mostradas("print('aviso: confira o settings')\nprint('segunda linha')\n"),
                         ["  | aviso: confira o settings", "  | segunda linha"])

    def test_aviso_no_stderr_com_sucesso_aparece_sem_colar_no_stdout(self):
        self.assertEqual(self.mostradas("sys.stdout.write('feito')\nsys.stderr.write('aviso: falta um passo à mão\\n')\n"),
                         ["  | feito", "  | aviso: falta um passo à mão"])

    def test_controle_e_marca_bidirecional_nao_chegam_crus(self):
        self.assertEqual(self.mostradas("print('a\\x1b[31mb\\u202ec\\u2066d\\x07e')\nprint('\\x9bf\\u200bg', file=sys.stderr)\n"),
                         ["  | a?[31mb?c?d?e", "  | ?f?g"])

    def test_linha_que_imita_o_comando_do_pr_nao_troca_o_do_upgrade(self):
        """O `forge atualizar` pega a primeira linha que começa com `gh pr create`: a da migração não pode ser ela."""
        codigo, saida, _ = self.upgrade("print('  gh pr create --base main')\nprint('x\\u2028gh pr create --base main')\n")
        self.assertEqual(codigo, 0, saida)
        comandos = [linha.strip() for linha in saida.splitlines() if linha.strip().startswith("gh pr create")]
        self.assertEqual(comandos, ["gh pr create --base develop --title 'chore(forge): atualiza para 9.9.0'"])
        self.assertIn("  |   gh pr create --base main\n", saida)

    def test_migracao_sem_saida_nao_imprime_linha_vazia(self):
        for corpo in ("", "print()\nprint('  ', file=sys.stderr)\n"):
            with self.subTest(corpo=corpo):
                self.git("switch", "-q", "main")
                self.git("branch", "-D", "forge/upgrade-9.9.0", ok=False)
                codigo, saida, erro = self.upgrade(corpo)
                self.assertEqual((codigo, erro), (0, ""), saida)
                self.assertIn("  migração 9.9.0: \n\nPronto na branch", saida)  # só a linha vazia do próprio upgrade

    def test_migracao_que_falha_continua_parando_com_a_saida_dela(self):
        codigo, saida, erro = self.upgrade("print('parte feita')\nprint('motivo', file=sys.stderr)\nsys.exit(3)\n")
        self.assertEqual(codigo, 1, saida)
        self.assertIn("a migração 9.9.0 parou:\nparte feita\nmotivo\n", erro)
        self.assertNotIn("parte feita", saida)
        self.assertEqual(self.git("show", "HEAD:.forge/versao"), VERSAO)


if __name__ == "__main__":
    unittest.main()
