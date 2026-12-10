"""GIT-SEM-LAZY-FETCH-ANTIGO (v048 E14.305): `preparar-estacao.sh` confere, pelo comportamento num clone parcial descartável, que o git
respeita GIT_NO_LAZY_FETCH, e recusa (rc 1, com o que atualizar) o git que a ignora. O git do teste é um invólucro do git real: o
"antigo" apaga a variável; o "novo" falha a leitura do blob ausente quando ela está ligada (o git da máquina pode ser de qualquer idade)."""
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_ferramentas_portoes import SCRIPT, executavel, rodar  # noqa: E402

ANTIGO = "#!/bin/bash\nunset GIT_NO_LAZY_FETCH\nexec /usr/bin/git \"$@\"\n"
NOVO = """#!/bin/bash
for a in "$@"; do [ "$a" = cat-file ] && [ -n "${GIT_NO_LAZY_FETCH:-}" ] && exit 128; done
exec /usr/bin/git "$@"
"""


class GitSemLazyFetch(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name) / "home"
        self.falsos = Path(self.tmp.name) / "falsos"
        self.home.mkdir()
        self.falsos.mkdir()
        executavel(self.falsos / "dpkg-query", "#!/bin/bash\nprintf 'install ok installed'\n")  # pacotes do apt em dia
        executavel(self.falsos / "sudo", "#!/bin/bash\nexit 1\n")

    def preparar(self, git: str):
        executavel(self.falsos / "git", git)
        return rodar(self.home, self.falsos, "--simular")

    def test_git_que_ignora_a_variavel_e_recusado_com_o_que_atualizar(self):
        r = self.preparar(ANTIGO)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("ignora GIT_NO_LAZY_FETCH", r.stderr)
        self.assertIn("2.43.4", r.stderr)
        self.assertNotIn("GitHub CLI", r.stdout)  # parou antes dos passos seguintes

    def test_git_que_respeita_a_variavel_segue(self):
        r = self.preparar(NOVO)
        self.assertIn("respeita GIT_NO_LAZY_FETCH", r.stdout, r.stdout + r.stderr)
        self.assertIn("GitHub CLI", r.stdout)

    def test_a_conferencia_e_pelo_comportamento_nao_pela_versao(self):
        """Versão antiga declarada, mas que respeita (backport da distro), passa; versão nova que ignora, não."""
        r = self.preparar(NOVO.replace('exec /usr/bin/git "$@"', '[ "$1" = --version ] && { echo git version 2.39.2; exit 0; }\nexec /usr/bin/git "$@"'))
        self.assertIn("respeita GIT_NO_LAZY_FETCH", r.stdout, r.stdout + r.stderr)
        r = self.preparar(ANTIGO.replace('exec /usr/bin/git "$@"', '[ "$1" = --version ] && { echo git version 2.50.0; exit 0; }\nexec /usr/bin/git "$@"'))
        self.assertEqual(r.returncode, 1)

    def test_clone_parcial_que_nao_sai_nao_conta_como_respeito(self):
        """Falha ao montar o repositório de prova (git quebrado) não pode virar aprovação."""
        r = self.preparar("#!/bin/bash\n[ \"$1\" = --version ] && { echo git version 2.0; exit 0; }\nexit 1\n")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("passo que falhou: git init", r.stderr)
        self.assertNotIn("ignora GIT_NO_LAZY_FETCH", r.stderr)  # erro de montagem não se passa por git antigo

    def test_commit_que_falha_e_erro_de_montagem_com_o_passo(self):
        r = self.preparar(NOVO.replace('for a in', '[ "$1" = -c ] && for a in "$@"; do [ "$a" = commit ] && exit 1; done\nfor a in', 1))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("passo que falhou: git commit", r.stderr)
        self.assertNotIn("ignora GIT_NO_LAZY_FETCH", r.stderr)

    def test_mktemp_que_falha_e_erro_de_montagem(self):
        executavel(self.falsos / "mktemp", "#!/bin/bash\nexit 1\n")
        r = self.preparar(NOVO)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("passo: mktemp", r.stderr)
        self.assertNotIn("passo que falhou", r.stderr)  # parou no mktemp, sem seguir montando em pasta vazia
        self.assertNotIn("ignora GIT_NO_LAZY_FETCH", r.stderr)

    def test_sem_controle_positivo_a_falha_nao_aprova(self):
        """Busca preguiçosa que não funciona nem sem a variável (S3): a falha com a variável não prova que o git a respeita."""
        r = self.preparar('#!/bin/bash\nfor a in "$@"; do [ "$a" = cat-file ] && exit 128; done\nexec /usr/bin/git "$@"\n')
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("controlar a prova", r.stderr)
        self.assertNotIn("respeita GIT_NO_LAZY_FETCH", r.stdout)

    def test_config_global_do_usuario_nao_entra_na_prova(self):
        """S1/S3/S4: gpgsign, protocol.file.allow=never e hook global do usuário não mudam o resultado nem rodam."""
        hooks = self.home / "hooks"
        hooks.mkdir()
        executavel(hooks / "pre-commit", f"#!/bin/bash\necho rodou > {self.home}/hook.log\n")
        (self.home / ".gitconfig").write_text(
            "[commit]\n gpgsign = true\n[gpg]\n program = false\n[protocol \"file\"]\n allow = never\n[core]\n hooks" + "Path = " + str(hooks) + "\n")
        r = self.preparar(NOVO)
        self.assertIn("respeita GIT_NO_LAZY_FETCH", r.stdout, r.stdout + r.stderr)
        r = self.preparar(ANTIGO)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("ignora GIT_NO_LAZY_FETCH", r.stderr)
        self.assertFalse((self.home / "hook.log").exists(), "o hook da config do usuário rodou")

    def test_sem_git_o_passo_e_pulado(self):
        import os, shutil, subprocess
        bins = Path(self.tmp.name) / "bins"
        bins.mkdir()
        for f in ("dpkg-query", "sudo"):
            shutil.copy(self.falsos / f, bins / f)
        for f in ("awk", "grep", "sed", "cat", "env", "uname", "dirname", "basename", "mkdir", "rm", "mktemp", "tr", "head", "id", "date", "sort", "wc", "cut"):
            alvo = shutil.which(f, path="/usr/bin:/bin")
            if alvo:
                (bins / f).symlink_to(alvo)
        from test_ferramentas_portoes import SCRIPT
        r = subprocess.run(["/bin/bash", str(SCRIPT), "--simular"], env={"HOME": str(self.home), "PATH": str(bins), "TMPDIR": str(self.home)},
                           capture_output=True, text=True, stdin=subprocess.DEVNULL)
        self.assertNotIn("passo que falhou", r.stderr, r.stderr)
        self.assertNotIn("respeita GIT_NO_LAZY_FETCH", r.stdout)
        self.assertNotIn("ignora GIT_NO_LAZY_FETCH", r.stderr)


# E14.1373 (AMBIENTE-CAMINHOS-DO-ISOLAMENTO): o isolamento do Bash monta uma pasta vazia sobre cada caminho da lista de leitura negada
# dos settings; caminho ausente ou atalho sem destino derruba todo comando. O bwrap do teste é falso e emula só isso (montar sobre
# caminho que não existe falha como o de verdade) e depois roda o comando de prova; a pasta/atalho do home é o de um container novo.
SETTINGS_REAL = Path(__file__).resolve().parent.parent / ".claude" / "settings.json"
BWRAP_EMULADO = """#!/bin/bash
falha() { echo "bwrap: Can't mount tmpfs on /newroot$1: No such file or directory" >&2; exit 1; }
montagens="$(mktemp "$HOME/.montagens.XXXXXX")"
monta() { echo "1 1 0:1 / $(readlink -m -- "$1") rw - tmpfs x rw" >> "$montagens"; }  # o que o bwrap real mostra em /proc/self/mountinfo
while [ $# -gt 0 ]; do
  case "$1" in
    --ro-bind) [ "$2" = / ] || { [ -e "$3" ] || falha "$3"; monta "$3"; }; shift 3 ;;
    --tmpfs) [ -e "$2" ] || falha "$2"; monta "$2"; shift 2 ;;
    --dev) shift 2 ;;
    --) shift; FORGE_MONTAGENS="$montagens" "$@"; rc=$?; rm -f "$montagens"; exit $rc ;;
    *) shift ;;
  esac
done
"""
SEM_ESCONDER = '#!/bin/bash\nwhile [ "$1" != -- ]; do shift; done\nshift\nexec "$@"\n'


class CaminhosDoIsolamento(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        base = Path(self.tmp.name)
        self.home, self.falsos, self.persist, self.fora = (base / n for n in ("home", "falsos", "persist", "fora"))
        for d in (self.home, self.falsos, self.persist / "Forge" / ".claude", self.fora):
            d.mkdir(parents=True)
        self.lista = json.loads(SETTINGS_REAL.read_text(encoding="utf-8"))["sandbox"]["filesystem"]["denyRead"]
        self.settings = self.persist / "Forge" / ".claude" / "settings.json"
        self.settings.write_text(json.dumps({"sandbox": {"enabled": True, "filesystem": {"denyRead": self.lista}}}), encoding="utf-8")
        for nome in ("sudo", "apt-get", "curl"):
            executavel(self.falsos / nome, "#!/bin/bash\nexit 1\n")
        executavel(self.falsos / "dpkg-query", "#!/bin/bash\nprintf 'install ok installed'\n")
        executavel(self.falsos / "bwrap", BWRAP_EMULADO)
        self.conserto = f"bash {self.persist}/Forge/scripts/preparar-estacao.sh --container"

    def rodar(self, *args, umask=None, extra=None):
        env = {"HOME": str(self.home), "PATH": f"{self.falsos}:/usr/bin:/bin", "TMPDIR": str(self.home),
               "FORGE_PERSISTENTE": str(self.persist), "FORGE_PREPARO_ESSENCIAL": "1", **(extra or {})}
        return subprocess.run(["bash", str(SCRIPT), *args], env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL,
                              preexec_fn=(lambda: os.umask(umask)) if umask is not None else None)

    def provar(self):
        return self.rodar("--prova-isolamento", str(self.settings))

    def caminhos(self):
        return [Path(str(i).replace("~", str(self.home), 1)) for i in self.lista if str(i).startswith("~/")]

    def modo(self, p: Path) -> int:
        return stat.S_IMODE(p.stat().st_mode)

    def test_container_novo_sem_as_pastas_cria_todas_da_lista_e_a_prova_passa(self):
        r = self.rodar("--container")
        self.assertIn("isolamento: ok", r.stdout + r.stderr, r.stdout + r.stderr)
        alvos = self.caminhos()
        self.assertTrue(alvos)
        for p in alvos:
            self.assertTrue(p.exists(), p)
            if p.is_dir():
                self.assertEqual(self.modo(p), 0o700, p)
            else:
                self.assertEqual((self.modo(p), p.stat().st_size), (0o600, 0), p)
        self.assertTrue((self.home / ".git-credentials").is_file())  # a lista tem arquivo: nasce arquivo vazio, não pasta
        self.assertNotIn("erro: o isolamento", r.stderr)

    def test_lista_vem_so_dos_settings_do_clone(self):
        """Fonte única: um caminho novo na lista ganha pasta sem tocar no script; fora do home não se cria."""
        self.settings.write_text(json.dumps({"sandbox": {"filesystem": {"denyRead": ["~/.so-no-teste", "/etc/fora-do-home"]}}}), encoding="utf-8")
        self.rodar("--container")
        self.assertEqual(self.modo(self.home / ".so-no-teste"), 0o700)
        self.assertFalse((self.home / ".ssh").exists())

    def test_atalho_sem_destino_ganha_o_destino_e_a_prova_antes_falhava(self):
        (self.home / ".config").mkdir()
        (self.home / ".config" / "gh").symlink_to(self.home / ".claude" / "gh")  # o estado de 02/12: atalho para o nada
        antes = self.provar()
        self.assertEqual(antes.returncode, 1, antes.stdout + antes.stderr)
        self.assertIn("No such file or directory", antes.stderr)
        r = self.rodar("--container")
        self.assertIn("isolamento: ok", r.stdout + r.stderr, r.stdout + r.stderr)
        self.assertEqual(self.modo(self.home / ".claude" / "gh"), 0o700)
        self.assertTrue((self.home / ".config" / "gh").is_symlink())
        depois = self.provar()
        self.assertEqual(depois.returncode, 0, depois.stdout + depois.stderr)

    def test_atalho_valido_e_o_que_ha_dentro_ficam_como_estao(self):
        (self.home / ".claude" / "gh").mkdir(parents=True, mode=0o700)
        (self.home / ".claude" / "gh" / "hosts.yml").write_text("login", encoding="utf-8")
        (self.home / ".config").mkdir()
        (self.home / ".config" / "gh").symlink_to(self.home / ".claude" / "gh")
        self.rodar("--container")
        self.assertEqual((self.home / ".config" / "gh" / "hosts.yml").read_text(encoding="utf-8"), "login")
        self.assertEqual(os.readlink(self.home / ".config" / "gh"), str(self.home / ".claude" / "gh"))

    def test_prova_que_falha_mostra_a_causa_e_o_comando_de_conserto_exato(self):
        executavel(self.falsos / "bwrap", "#!/bin/bash\necho 'bwrap: sem permissao' >&2\nexit 1\n")
        (self.home / ".ssh").mkdir()
        r = self.provar()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("o isolamento do Bash não abre (bwrap rc=1): bwrap: sem permissao", r.stderr)
        self.assertIn(f"Conserto: {self.conserto}", r.stderr)

    def test_container_com_prova_falhando_sai_com_1(self):
        executavel(self.falsos / "bwrap", "#!/bin/bash\nexit 1\n")
        r = self.rodar("--container")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("o isolamento do Bash não abre", r.stderr)

    def test_prova_sem_bwrap_falha_com_o_conserto(self):
        bins = Path(self.tmp.name) / "bins"
        bins.mkdir()
        for f in ("python3", "dirname", "readlink", "cat"):
            (bins / f).symlink_to(shutil.which(f, path="/usr/bin:/bin"))
        (self.home / ".ssh").mkdir()
        r = subprocess.run(["/bin/bash", str(SCRIPT), "--prova-isolamento", str(self.settings)],
                           env={"HOME": str(self.home), "PATH": str(bins), "FORGE_PERSISTENTE": str(self.persist)},
                           capture_output=True, text=True, stdin=subprocess.DEVNULL)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("bubblewrap (bwrap) ausente", r.stderr)
        self.assertIn(f"Conserto: {self.conserto}", r.stderr)

    def test_prova_nao_da_verde_falso_com_o_isolamento_desligado(self):
        """Um bwrap que roda o comando sem esconder nada (isolamento desligado) não passa: o conteúdo escondido aparece lá dentro."""
        executavel(self.falsos / "bwrap", SEM_ESCONDER)
        (self.home / ".ssh").mkdir()
        (self.home / ".ssh" / "id_x").write_text("segredo", encoding="utf-8")
        r = self.provar()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("não escondeu", r.stderr)
        self.assertNotIn("isolamento: ok", r.stdout)

    def test_prova_nao_da_verde_falso_com_pastas_vazias_e_isolamento_que_nao_esconde(self):
        """Pasta vazia não denuncia um bwrap que não esconde nada: o caminho precisa ser ponto de montagem lá dentro."""
        executavel(self.falsos / "bwrap", SEM_ESCONDER)
        (self.home / ".ssh").mkdir()
        r = self.provar()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("não escondeu", r.stderr)
        self.assertNotIn("isolamento: ok", r.stdout)

    def test_prova_nao_da_verde_falso_se_o_conteudo_aparece_mesmo_montado(self):
        """O caminho está montado, mas o conteúdo continua visível lá dentro: não escondeu."""
        (self.home / ".ssh").mkdir()
        (self.home / ".ssh" / "id_x").write_text("segredo", encoding="utf-8")
        r = self.provar()  # o bwrap emulado registra a montagem e não esvazia nada
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("não escondeu", r.stderr)

    def test_atalho_para_a_area_persistente_nao_e_seguido(self):
        """Só o home vale: atalho para /workspaces (onde o agente grava) não ganha destino."""
        (self.home / ".config").mkdir()
        alvo = self.persist / ".forge-contrib" / "nao-criar"
        (self.home / ".config" / "gh").symlink_to(alvo)
        r = self.rodar("--container")
        self.assertFalse(alvo.exists(), "o atalho para a área persistente foi seguido e o destino criado")
        self.assertIn("conflito: isolamento:", r.stderr)

    def test_prova_nao_da_verde_falso_se_o_comando_nao_rodou_dentro(self):
        executavel(self.falsos / "bwrap", "#!/bin/bash\nexit 0\n")  # sai 0 sem rodar nada: sem a marca, vermelho
        (self.home / ".ssh").mkdir()
        r = self.provar()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertNotIn("isolamento: ok", r.stdout)

    def test_atalho_plantado_para_fora_do_home_nao_e_seguido_nem_ganha_destino(self):
        (self.home / ".config").mkdir()
        alvo = self.fora / "nao-criar"
        (self.home / ".config" / "gh").symlink_to(alvo)
        r = self.rodar("--container")
        self.assertFalse(alvo.exists(), "o atalho para fora do home foi seguido e o destino criado")
        self.assertIn("conflito: isolamento:", r.stderr)
        self.assertEqual(r.returncode, 1)

    def test_atalho_cuja_pasta_pai_sai_do_home_nao_e_seguido(self):
        self.settings.write_text(json.dumps({"sandbox": {"filesystem": {"denyRead": ["~/.config/escondida"]}}}), encoding="utf-8")
        (self.home / ".config").symlink_to(self.fora)  # ~/.config -> fora: ~/.config/escondida nasceria fora do home
        r = self.rodar("--container")
        self.assertFalse((self.fora / "escondida").exists())
        self.assertIn("conflito: isolamento:", r.stderr)

    def test_destino_nasce_0700_mesmo_com_umask_aberta_e_pasta_larga_e_apertada(self):
        (self.home / ".ssh").mkdir()
        (self.home / ".ssh").chmod(0o755)
        self.settings.write_text(json.dumps({"sandbox": {"filesystem": {"denyRead": [*self.lista, "~/.so-aqui"]}}}), encoding="utf-8")
        self.rodar("--container", umask=0)
        self.assertEqual(self.modo(self.home / ".so-aqui"), 0o700)  # criada pelo script (as do gh nascem do passo do link)
        self.assertEqual(self.modo(self.home / ".claude" / "gh"), 0o700)
        self.assertEqual(self.modo(self.home / ".git-credentials"), 0o600)
        self.assertEqual(self.modo(self.home / ".ssh"), 0o700)

    def test_destino_existente_fora_do_home_nao_e_apertado(self):
        (self.home / ".config").mkdir()
        alvo = self.fora / "existente"
        alvo.mkdir()
        alvo.chmod(0o755)
        (self.home / ".config" / "gh").symlink_to(alvo)
        self.rodar("--container")
        self.assertEqual(self.modo(alvo), 0o755, "o destino fora do home foi chmodado")

    def test_simular_nao_cria_nada(self):
        r = self.rodar("--container", "--simular")
        self.assertFalse(any(p.exists() or p.is_symlink() for p in self.caminhos()), r.stdout + r.stderr)

    # E1.575 (ISOLAMENTO-PROVA-VERDE-FALSO): a variável do bwrap falso vinda de fora e a pasta que já era volume montado davam verde.
    def test_forge_montagens_vinda_de_fora_e_recusada_com_a_causa(self):
        """Fora de teste ninguém define FORGE_MONTAGENS: definida no ambiente, um arquivo forjado fazia o caminho parecer montado."""
        executavel(self.falsos / "bwrap", SEM_ESCONDER)  # isolamento desligado, que passa o ambiente adiante como o bwrap real
        (self.home / ".ssh").mkdir()
        forjado = self.home / "forjado"
        forjado.write_text(f"1 1 0:1 / {self.home / '.ssh'} rw - tmpfs x rw\n", encoding="utf-8")
        r = self.rodar("--prova-isolamento", str(self.settings), extra={"FORGE_MONTAGENS": str(forjado)})
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("FORGE_MONTAGENS", r.stderr)
        self.assertIn("unset FORGE_MONTAGENS", r.stderr)
        self.assertNotIn("isolamento: ok", r.stdout)

    def test_pasta_ja_montada_fora_que_o_isolamento_nao_cobre_reprova_com_a_causa(self):
        """Volume vazio já montado em ~/.ssh: o ponto de montagem aparece lá dentro sem o isolamento montar nada por cima."""
        executavel(self.falsos / "bwrap", JA_MONTADA + SEM_ESCONDER_COM_MONTAGENS)
        (self.home / ".ssh").mkdir()
        r = self.provar()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn(f"{self.home / '.ssh'} já era ponto de montagem fora do isolamento", r.stderr)
        self.assertIn(f"Conserto: {self.conserto}", r.stderr)
        self.assertNotIn("isolamento: ok", r.stdout)

    def test_pasta_ja_montada_fora_que_o_isolamento_cobre_passa(self):
        """O volume não condena a prova para sempre: com o isolamento montando por cima, a contagem sobe e a prova passa."""
        executavel(self.falsos / "bwrap", BWRAP_EMULADO.replace("monta() {", JA_MONTADA.splitlines()[2] + "\nmonta() {", 1))
        (self.home / ".ssh").mkdir()
        r = self.provar()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("isolamento: ok", r.stdout)

    def test_abertura_de_contagem_que_falha_reprova_com_a_causa_dela(self):
        """A abertura sem nada escondido (a contagem de antes) falha: vermelho com a mensagem dela, sem seguir para a prova."""
        recusa = '#!/bin/bash\ncase " $* " in *" --tmpfs "*) ;; *) echo "bwrap: contagem recusada" >&2; exit 1 ;; esac\n'
        executavel(self.falsos / "bwrap", recusa + BWRAP_EMULADO.split("\n", 1)[1])
        (self.home / ".ssh").mkdir()
        r = self.provar()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("(bwrap rc=1): bwrap: contagem recusada", r.stderr)


# Volume já montado em ~/.ssh antes do isolamento: o --ro-bind / / do bwrap o copia, e ele aparece em toda abertura.
JA_MONTADA = """#!/bin/bash
montagens="$(mktemp "$HOME/.montagens.XXXXXX")"
echo "2 1 8:1 / $HOME/.ssh rw - ext4 /dev/volume rw" >> "$montagens"
"""
SEM_ESCONDER_COM_MONTAGENS = """while [ "$1" != -- ]; do shift; done
shift
FORGE_MONTAGENS="$montagens" "$@"; rc=$?; rm -f "$montagens"; exit $rc
"""


if __name__ == "__main__":
    unittest.main()
