"""LIMPEZA-CLONES-VELHOS, PR-10 de docs/arquitetura/limpeza-clones-velhos.md (corte C11 do COPIA-LEVE-DISCO): o atalho
`jarvis` dos projetos limpa <projeto>/.forge/wt ao fechar, pela `forge-copia varrer --apagar` do próprio plugin, rodada na
raiz do projeto num `python3 -I`, com teto, opt-out `FORGE_LIMPEZA=0` e o código de saída do claude preservado. Corte C10b
do COPIA-LEVE-DISCO (D3 = 4b): depois do `varrer --apagar`, o `varrer --apagar --enviadas`, no que sobra do mesmo teto.

Os ataques A1 a A11 da E1.773 que decidem o que sai (trabalho, outro repositório, link, corrida, gh, config, interrupção,
ociosa) são barrados pela própria `forge-copia varrer` (tests.test_forge_copia_varrer); aqui, os do atalho: a ferramenta é
só a do plugin (nunca a do projeto nem a do PATH, nunca de um work tree), só roda num projeto com `.forge/wt` pasta de
verdade, roda isolada, uma vez por sessão e sem decidir a saída (AR-6).

Mundo temporário: um plugin instalado falso (cópia do scripts/jarvis, `bin/forge-copia` falso em Python que grava cwd,
argumentos e se rodou isolado), HOME com o projeto, `claude`, `tmux` e `forge-doutor` falsos no PATH. Ambiente sem
`GIT_*`, `FORGE_*`, `XDG_*` nem `TMUX` herdados (AR-4). Nunca a rede, nunca o repositório real.
Rodar: python3 -m unittest tests.test_jarvis_limpa_wt
"""
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

TESTES = Path(__file__).resolve().parent
RAIZ = TESTES.parent
sys.path.insert(0, str(TESTES))
from ambiente_git import sem_git_herdado  # noqa: E402

# a fila dá o código de cada abertura (a última linha se repete); `claude plugin list` não conta como sessão
CLAUDE_FALSO = ('[ "${1:-}" = plugin ] && exit 0\necho sessao >> "$REGISTRO_CLAUDE"\n'
                '[ -n "${STUB_APAGA:-}" ] && rm -rf "$STUB_APAGA"\n'
                'c=$(head -n 1 "$FILA"); [ "$(wc -l < "$FILA")" -gt 1 ] && sed -i 1d "$FILA"\nexit "$c"')
# o tmux falso reentra no script como o de verdade: ambiente do servidor (não o do cliente), FORGE_* só pelo `env` do comando
TMUX_FALSO = """case "${1:-}" in
  has-session) exit 1 ;;
  new-session)
    while [ "$1" != -c ]; do shift; done; cd "$2"
    servidor=(PATH="$PATH" HOME="$HOME" XDG_STATE_HOME="$XDG_STATE_HOME" REGISTRO_COPIA="$REGISTRO_COPIA" TMUX=falso
              REGISTRO_CLAUDE="$REGISTRO_CLAUDE" FILA="$FILA" FORGE_JARVIS_ESPERA_TESTE=0)
    for v in $(compgen -e); do case "$v" in STUB_*) servidor+=("$v=${!v}") ;; esac; done
    exec env -i "${servidor[@]}" bash -c "${@: -1}" ;;
esac
exit 0"""
# STUB_*_ENVIADAS valem só no --enviadas, STUB_SONO_APAGAR (time.sleep) só no varrer --apagar
COPIA_FALSA = """#!/usr/bin/env python3
import os, sys, time
with open(os.environ["REGISTRO_COPIA"], "a", encoding="utf-8") as f:
    f.write(f"{os.getcwd()}|{' '.join(sys.argv[1:])}|isolado={sys.flags.isolated}\\n")
print("forge-copia: --apagar: 0 apagadas", flush=True)
sufixo = "_ENVIADAS" if sys.argv[-1] == "--enviadas" else ""
if not sufixo and os.environ.get("STUB_SONO_APAGAR"):
    time.sleep(float(os.environ["STUB_SONO_APAGAR"]))
if os.environ.get("STUB_COPIA_SONO" + sufixo):
    os.execvp("sleep", ["sleep", os.environ["STUB_COPIA_SONO" + sufixo]])
sys.exit(int(os.environ.get("STUB_COPIA_RC" + sufixo, os.environ.get("STUB_COPIA_RC", "0"))))
"""
# o timeout falso grava o teto que a forge-copia recebeu e roda o comando sem cortar (com STUB_TETO_CORTA, corta na hora)
TIMEOUT_FALSO = ('case "$*" in *forge-copia*) echo "$1" >> "$REGISTRO_TETO"; [ -z "${STUB_TETO_CORTA:-}" ] || exit 124 ;; esac\n'
                 'shift\nexec "$@"')


class LimpaAoFechar(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)
        self.plugin = self.tmp / "plugin"
        (self.plugin / "scripts").mkdir(parents=True)
        (self.plugin / "bin").mkdir()
        shutil.copy(RAIZ / "scripts" / "jarvis", self.plugin / "scripts" / "jarvis")
        self.escrever(self.plugin / "bin" / "forge-copia", COPIA_FALSA, bash=False)
        self.home = self.tmp / "home"
        bin_falso = self.tmp / "bin"
        bin_falso.mkdir()
        for nome, corpo in (("claude", CLAUDE_FALSO), ("tmux", TMUX_FALSO), ("forge-doutor", "exit 0"),
                            ("forge-copia", COPIA_FALSA.replace("isolado=", "do-path=isolado="))):
            self.escrever(bin_falso / nome, corpo, bash=nome != "forge-copia")
        self.reg_copia, self.reg_claude, self.fila = self.tmp / "copia.log", self.tmp / "claude.log", self.tmp / "fila"
        self.reg_teto = self.tmp / "teto.log"
        self.estado = self.tmp / "estado"
        env = {k: v for k, v in os.environ.items()
               if not k.startswith(("FORGE_", "STUB_", "XDG_", "CLAUDE_")) and k not in ("TMUX", "PYTHONPATH")}
        self.env = sem_git_herdado(env, HOME=str(self.home), PATH=f"{bin_falso}:{env['PATH']}", XDG_STATE_HOME=str(self.estado),
                                   REGISTRO_COPIA=str(self.reg_copia), REGISTRO_CLAUDE=str(self.reg_claude),
                                   FILA=str(self.fila), REGISTRO_TETO=str(self.reg_teto), FORGE_JARVIS_ESPERA_TESTE="0",
                                   FORGE_BASE="0")  # a base na abertura é de tests.test_jarvis_base_abertura
        self.projeto = self.criar_projeto("proj")

    def criar_projeto(self, nome, git=True):
        """o projeto é a raiz de um git (a forge-copia escolhe a pasta pela raiz do git), com .forge/config.json e .forge/wt"""
        projeto = self.home / nome
        (projeto / ".forge" / "wt").mkdir(parents=True)
        (projeto / ".forge" / "config.json").write_text("{}\n", encoding="utf-8")
        if git:
            self.git_init(projeto)
        return projeto

    def git_init(self, pasta):
        subprocess.run(["git", "init", "-q", str(pasta)], env=self.env, check=True, capture_output=True, timeout=30)

    @staticmethod
    def escrever(caminho, corpo, bash=True):
        caminho.write_text(f"#!/usr/bin/env bash\n{corpo}\n" if bash else corpo, encoding="utf-8")
        caminho.chmod(0o755)

    def rodar(self, *args, codigos=(0,), tmux=False, **env):
        self.fila.write_text("".join(f"{c}\n" for c in codigos), encoding="utf-8")
        base = {**self.env, **env}
        if not tmux:
            args = ("--sem-tmux", *args)
        return subprocess.run(["bash", str(self.plugin / "scripts" / "jarvis"), *args], env=base, capture_output=True,
                              text=True, stdin=subprocess.DEVNULL, timeout=60, cwd=self.home)

    def chamadas(self):
        return self.reg_copia.read_text(encoding="utf-8").splitlines() if self.reg_copia.exists() else []

    def sessoes(self):
        return len(self.reg_claude.read_text(encoding="utf-8").splitlines()) if self.reg_claude.exists() else 0

    def limpeza(self, projeto=None):
        """as chamadas esperadas: a forge-copia do plugin, varrer --apagar e depois varrer --apagar --enviadas (C10b), na raiz do
        projeto, num python3 -I (AR-5)"""
        return [f"{projeto or self.projeto}|varrer --apagar|isolado=1", f"{projeto or self.projeto}|varrer --apagar --enviadas|isolado=1"]

    # ataque 1 (AR-6): sem exec, a sessão fecha, limpa uma vez e sai com o código do claude
    def test_fechar_limpa_uma_vez_na_raiz_do_projeto_e_preserva_o_rc(self):
        r = self.rodar("proj", codigos=(7,))
        self.assertEqual(r.returncode, 7, r.stderr)
        self.assertEqual((self.sessoes(), self.chamadas()), (1, self.limpeza()))
        self.assertIn("FORGE_LIMPEZA=0 desliga", r.stderr)

    # ataque 2 (AR-6): limpeza que falha avisa numa linha e não vira o código da sessão
    def test_limpeza_que_falha_avisa_e_nao_decide_a_saida(self):
        r = self.rodar("proj", STUB_COPIA_RC="1")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(sum("aviso: a limpeza das cópias saiu com 1" in linha for linha in r.stderr.splitlines()), 1, r.stderr)

    # ataque 3: teto (A9: a interrupção é segura na forge-copia; o atalho só a corta)
    def test_limpeza_que_passa_do_teto_e_cortada_e_avisa(self):
        inicio = time.monotonic()
        r = self.rodar("proj", codigos=(5,), STUB_COPIA_SONO="20", FORGE_LIMPEZA_TETO="1")
        self.assertLess(time.monotonic() - inicio, 15, "o teto não cortou a limpeza")
        self.assertEqual(r.returncode, 5, r.stderr)
        self.assertIn("passou do teto de 1 s", r.stderr)

    # ataque 4: opt-out e valores estranhos recusam antes de abrir o claude
    def test_forge_limpeza_0_desliga_e_valor_estranho_recusa_antes_de_abrir(self):
        r = self.rodar("proj", FORGE_LIMPEZA="0")
        self.assertEqual((r.returncode, self.sessoes(), self.chamadas()), (0, 1, []), r.stderr)
        for var, valor in (("FORGE_LIMPEZA", "abc"), ("FORGE_LIMPEZA_TETO", "0"), ("FORGE_LIMPEZA_TETO", "301"),
                           ("FORGE_LIMPEZA_TETO", "1e3"), ("FORGE_LIMPEZA_TETO", "-5")):
            with self.subTest(var=var, valor=valor):
                r = self.rodar("proj", **{var: valor})
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertIn(var, r.stderr)
        self.assertEqual((self.sessoes(), self.chamadas()), (1, []), "recusa antes de abrir o claude e sem limpar")
        self.assertEqual(self.rodar("proj", FORGE_LIMPEZA_TETO="300").returncode, 0)

    # ataque 5 (A3, A8): fora de um projeto (sem .forge/config.json, ou o próprio Forge) a forge-copia varreria a
    # ~/.forge-contrib/wt; sem .forge/wt não há o que limpar; .forge/wt como link (A4) nunca é seguido
    def test_so_limpa_num_projeto_com_forge_wt_pasta_de_verdade(self):
        solto = self.home / "solto"
        solto.mkdir()
        forge = self.criar_projeto("Forge")
        (forge / ".claude-plugin").mkdir()
        sem_wt = self.criar_projeto("sem-wt")
        (sem_wt / ".forge" / "wt").rmdir()
        com_link = self.criar_projeto("com-link")
        (com_link / ".forge" / "wt").rmdir()
        (com_link / ".forge" / "wt").symlink_to(self.projeto / ".forge" / "wt")
        sem_config = self.criar_projeto("sem-config")  # .forge/wt pasta de verdade, sem config.json (QA A1)
        (sem_config / ".forge" / "config.json").unlink()
        forge_link = self.home / "forge-link"  # .forge inteiro como link para o de outro projeto (security A2)
        forge_link.mkdir()
        self.git_init(forge_link)
        (forge_link / ".forge").symlink_to(self.projeto / ".forge")
        casos = ("solto", "Forge", "sem-wt", "com-link", "sem-config", "forge-link")
        for nome in casos:
            with self.subTest(nome=nome):
                r = self.rodar(nome, codigos=(3,))
                self.assertEqual(r.returncode, 3, r.stderr)
                self.assertNotIn("limpando", r.stderr)
        self.assertEqual((self.sessoes(), self.chamadas()), (len(casos), []))
        self.assertEqual(self.rodar("proj").returncode, 0)
        self.assertEqual(self.chamadas(), self.limpeza(), "o projeto de verdade, ao lado dos casos, limpa")

    # sonda S1 da segurança (A1): em mono/proj (mono: git com origin, sem .forge; proj: .forge/config.json e .forge/wt
    # pasta), a forge-copia varreria a pasta da raiz do git (~/.forge-contrib/wt); o atalho só limpa na raiz do git
    def test_projeto_numa_subpasta_de_outro_git_nao_limpa(self):
        mono = self.home / "mono"
        mono.mkdir()
        self.git_init(mono)
        subprocess.run(["git", "-C", str(mono), "remote", "add", "origin", "https://example.invalid/mono.git"], env=self.env,
                       check=True, capture_output=True, timeout=30)
        self.criar_projeto("mono/proj", git=False)
        r = self.rodar("mono/proj", codigos=(3,))
        self.assertEqual((r.returncode, self.sessoes(), self.chamadas()), (3, 1, []), r.stderr)
        self.assertNotIn("limpando", r.stderr)

    # ataque 6 (A7): a ferramenta é só a do plugin; a do projeto e a do PATH nunca rodam, e o plugin num work tree não limpa
    def test_ferramenta_so_do_plugin_instalado(self):
        (self.projeto / "bin").mkdir()
        self.escrever(self.projeto / "bin" / "forge-copia", COPIA_FALSA.replace("isolado=", "do-projeto="), bash=False)
        r = self.rodar("proj")
        self.assertEqual((r.returncode, self.chamadas()), (0, self.limpeza()), r.stderr)
        self.reg_copia.unlink()
        (self.plugin / ".git").mkdir()
        r = self.rodar("proj")
        self.assertEqual((r.returncode, self.sessoes(), self.chamadas()), (0, 2, []), r.stderr)
        self.assertNotIn("limpando", r.stderr)
        (self.plugin / ".git").rmdir()
        (self.plugin / "bin" / "forge-copia").unlink()
        r = self.rodar("proj")
        self.assertEqual((r.returncode, self.sessoes(), self.chamadas()), (0, 3, []), r.stderr)
        self.assertNotIn("limpando", r.stderr)

    # ataque 6b (AR-6): o plugin trocado durante a sessão (a atualização apaga o installPath velho) não derruba a saída
    def test_plugin_apagado_durante_a_sessao_sai_com_o_codigo_do_claude(self):
        r = self.rodar("proj", codigos=(4,), STUB_APAGA=str(self.plugin))
        self.assertEqual((r.returncode, self.chamadas()), (4, []), r.stderr)

    # AR-6 (E1.3242): a tela que recusa a escrita (terminal fechado; aqui /dev/full) faz a linha da limpeza falhar,
    # e a falha não vira o código da sessão nem corta a limpeza
    @unittest.skipUnless(os.path.exists("/dev/full"), "sem /dev/full")
    def test_tela_que_recusa_a_escrita_sai_com_o_codigo_do_claude(self):
        self.fila.write_text("4\n", encoding="utf-8")
        (self.home / "proj" / ".claude").mkdir(exist_ok=True)  # sandbox ligado: sem o aviso da abertura na tela
        (self.home / "proj" / ".claude" / "settings.json").write_text('{"sandbox": {"enabled": true}}\n', encoding="utf-8")
        with open("/dev/full", "w", encoding="utf-8") as cheio:
            r = subprocess.run(["bash", str(self.plugin / "scripts" / "jarvis"), "--sem-tmux", "proj"], env=self.env,
                               stdout=subprocess.PIPE, stderr=cheio, stdin=subprocess.DEVNULL, timeout=60, cwd=self.home)
        self.assertEqual((r.returncode, self.chamadas()), (4, self.limpeza()))

    # ataque 7 (A7, AR-5): roda num python3 -I, que ignora PYTHONPATH e o site do usuário
    def test_ferramenta_roda_isolada_mesmo_com_pythonpath(self):
        injetado = self.tmp / "injetado"
        injetado.mkdir()
        (injetado / "sitecustomize.py").write_text("raise SystemExit(99)\n", encoding="utf-8")
        r = self.rodar("proj", PYTHONPATH=str(injetado))
        self.assertEqual((r.returncode, self.chamadas()), (0, self.limpeza()), r.stderr)

    # ataque 8 (A10): nome hostil do projeto; a pasta certa e o registro sem o nome cru
    def test_projeto_com_nome_hostil(self):
        hostil = self.criar_projeto("p $(touch x) -x")
        r = self.rodar(hostil.name)
        self.assertEqual((r.returncode, self.chamadas()), (0, self.limpeza(hostil)), r.stderr)
        self.assertFalse((hostil / "x").exists())
        self.assertEqual([p.name for p in (self.estado / "forge").iterdir() if p.name.startswith("limpeza")],
                         ["limpeza-ao-fechar-p___touch_x__-x.log"])

    # ataque 9 (A5): dentro do tmux, a queda que reabre não limpa no meio; limpa uma vez, no fim, e o opt-out e o teto
    # chegam à sessão do tmux (o servidor não herda o ambiente do terminal)
    def test_no_tmux_limpa_so_no_fim_e_recebe_o_opt_out_e_o_teto(self):
        r = self.rodar("proj", codigos=(137, 6), tmux=True)
        self.assertEqual((r.returncode, self.sessoes(), self.chamadas()), (6, 2, self.limpeza()), r.stderr)
        self.reg_copia.unlink()
        r = self.rodar("proj", tmux=True, FORGE_LIMPEZA="0")
        self.assertEqual((r.returncode, self.chamadas()), (0, []), "FORGE_LIMPEZA=0 perdido na reentrada do tmux")
        inicio = time.monotonic()
        r = self.rodar("proj", codigos=(5,), tmux=True, STUB_COPIA_SONO="20", FORGE_LIMPEZA_TETO="1")
        self.assertLess(time.monotonic() - inicio, 15, "FORGE_LIMPEZA_TETO perdido na reentrada do tmux")
        self.assertEqual(r.returncode, 5, r.stderr)

    # ataque 10: no teto de quedas o atalho também sai pela limpeza
    def test_no_teto_de_quedas_limpa_e_sai_com_o_codigo(self):
        r = self.rodar("proj", codigos=(137,), tmux=True)
        self.assertEqual((r.returncode, self.sessoes(), self.chamadas()), (137, 4, self.limpeza()), r.stderr)

    def test_ajuda_mostra_a_limpeza(self):
        r = self.rodar("--help")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("FORGE_LIMPEZA=0", r.stdout)
        self.assertIn("-h, --help", r.stdout)


    # C10b (D3 = 4b): os ataques da tabela "Ataques antes do código" que cabem ao atalho. A URL fora da lista positiva e a
    # cópia recém-usada são da própria forge-copia (tests.test_forge_copia_varrer); a ferramenta e o modo vêm do mesmo
    # plugin que o atalho, então não há "vigente antiga sem o modo" aqui.
    def tetos(self):
        return [int(t) for t in self.reg_teto.read_text().split()] if self.reg_teto.exists() else []

    # ataque: ls-remote ou gh sem rede ou sem credencial (o --enviadas sai 2 sem apagar); o fim do item já rodou
    def test_enviadas_que_falha_avisa_e_nao_vira_o_rc_da_sessao(self):
        r = self.rodar("proj", codigos=(7,), STUB_COPIA_RC_ENVIADAS="2")
        self.assertEqual((r.returncode, self.chamadas()), (7, self.limpeza()), r.stderr)
        self.assertIn("aviso: a limpeza das cópias saiu com 2", r.stderr)

    # ataque: o --apagar falho não impede o --enviadas, e o aviso dá o rc dele
    def test_apagar_que_falha_ainda_roda_o_enviadas_e_avisa(self):
        r = self.rodar("proj", STUB_COPIA_RC="1", STUB_COPIA_RC_ENVIADAS="0")
        self.assertEqual((r.returncode, self.chamadas()), (0, self.limpeza()), r.stderr)
        self.assertIn("aviso: a limpeza das cópias saiu com 1", r.stderr)

    # ataque: ls-remote ou gh pendurado; o teto corta o --enviadas
    def test_enviadas_pendurado_e_cortado_pelo_teto(self):
        inicio = time.monotonic()
        r = self.rodar("proj", codigos=(5,), STUB_COPIA_SONO_ENVIADAS="20", FORGE_LIMPEZA_TETO="2")
        self.assertLess(time.monotonic() - inicio, 15, "o teto não cortou o --enviadas")
        self.assertEqual((r.returncode, self.chamadas()), (5, self.limpeza()), r.stderr)
        self.assertIn("passou do teto de 2 s", r.stderr)

    # ataque: o mesmo teto para os dois; o --enviadas recebe só o que sobrou do varrer --apagar
    def test_o_enviadas_recebe_o_que_sobrou_do_teto(self):
        self.escrever(self.tmp / "bin" / "timeout", TIMEOUT_FALSO)
        r = self.rodar("proj", STUB_SONO_APAGAR="2.3", FORGE_LIMPEZA_TETO="9")
        self.assertEqual((r.returncode, self.chamadas()), (0, self.limpeza()), r.stderr)
        self.assertEqual(self.tetos()[0], 9)
        self.assertIn(self.tetos()[1], (5, 6, 7), self.tetos())  # o SECONDS arredonda; máquina carregada gasta mais de 3 s

    # ataque: o --apagar gastou o teto todo sem ser cortado; o --enviadas não roda (o `timeout 0` não teria teto)
    def test_sem_sobra_do_teto_o_enviadas_nao_roda(self):
        self.escrever(self.tmp / "bin" / "timeout", TIMEOUT_FALSO)
        r = self.rodar("proj", codigos=(3,), STUB_SONO_APAGAR="1.5", FORGE_LIMPEZA_TETO="1")
        self.assertEqual((r.returncode, self.chamadas()[1:], self.tetos()), (3, [], [1]), r.stderr)
        self.assertIn("passou do teto de 1 s", r.stderr)


    # ataque: o varrer --apagar cortado pelo teto encerra a limpeza, mesmo que o relógio em segundos diga que sobrou tempo
    def test_apagar_cortado_pelo_teto_nao_roda_o_enviadas(self):
        self.escrever(self.tmp / "bin" / "timeout", TIMEOUT_FALSO)
        r = self.rodar("proj", codigos=(3,), STUB_TETO_CORTA="1", FORGE_LIMPEZA_TETO="9")
        self.assertEqual((r.returncode, self.tetos()), (3, [9]), r.stderr)
        self.assertIn("passou do teto de 9 s", r.stderr)

    # sonda S1 da segurança (c90d224): FORGE_LIMPEZA_TETO=080 jarvis --sem-tmux proj, claude falso sai 7 · espera: rc 7,
    # 1 sessão, 1 limpeza (o --apagar e o --enviadas); a conta do resto é em base 10
    def test_teto_080_fecha_com_o_rc_do_claude_e_as_duas_limpezas(self):
        r = self.rodar("proj", codigos=(7,), FORGE_LIMPEZA_TETO="080")
        self.assertEqual((r.returncode, self.sessoes(), self.chamadas()), (7, 1, self.limpeza()), r.stderr)
        self.assertNotIn("aviso: a limpeza", r.stderr)

    # A2 do QA (c90d224): 010 é teto de 10 s, não de 8 (octal); sem sono no --apagar, sobram 10 ou 9
    def test_teto_010_e_dez_segundos_no_enviadas(self):
        self.escrever(self.tmp / "bin" / "timeout", TIMEOUT_FALSO)
        r = self.rodar("proj", FORGE_LIMPEZA_TETO="010")
        self.assertEqual((r.returncode, self.chamadas()), (0, self.limpeza()), r.stderr)
        self.assertIn(self.tetos()[1], (9, 10), self.tetos())


if __name__ == "__main__":
    unittest.main()
