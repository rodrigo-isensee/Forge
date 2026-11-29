"""RITMO (0.45.7, E3): `ritmo` no .forge/config.json, lido pelo hook `agentes` e gravado pelo `forge ritmo`."""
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
sys.path.insert(0, str(RAIZ / "hooks"))
sys.path.insert(0, str(RAIZ / "tests"))
import agentes  # noqa: E402
from ambiente_git import sem_manutencao  # noqa: E402


def sem_excecao(funcao, *args, **kwargs):
    """O resultado, ou o texto da exceção: o hook nunca pode cair por causa do ritmo, e a falha vira asserção."""
    try:
        return funcao(*args, **kwargs)
    except Exception as erro:  # noqa: BLE001 - o teste compara o texto com o esperado
        return f"exceção: {erro!r}"


def pasta_temporaria(caso):
    pasta = Path(tempfile.mkdtemp(prefix="ritmo-"))
    caso.addCleanup(shutil.rmtree, pasta, True)
    return pasta


class RitmoNoHook(unittest.TestCase):
    def proc(self):
        pasta = pasta_temporaria(self)
        (pasta / "loadavg").write_text("0.1\n", encoding="utf-8")
        (pasta / "meminfo").write_text("MemTotal: 16777216 kB\nMemAvailable: 8388608 kB\n", encoding="utf-8")
        return pasta

    def projeto(self, texto):
        raiz = pasta_temporaria(self)
        (raiz / ".forge").mkdir()
        if texto is not None:
            (raiz / ".forge/config.json").write_text(texto, encoding="utf-8")
        return raiz

    def test_economico_limita_a_um_qualquer_teto(self):
        proc = self.proc()
        with mock.patch.dict(os.environ, {"FORGE_NPROC": "8"}):
            for config in ({}, {"teto_agentes": 4}, {"teto_maximo": 5}):
                with self.subTest(config=config):
                    teto, motivo = agentes.calcular_teto(config, proc, ritmo="econômico")
                    self.assertEqual(teto, 1)
                    self.assertIn("ritmo econômico", motivo)

    def test_equilibrado_e_acelerado_ficam_no_teto_de_sempre(self):
        proc = self.proc()
        with mock.patch.dict(os.environ, {"FORGE_NPROC": "8"}):
            for ritmo in ("equilibrado", "acelerado"):
                with self.subTest(ritmo=ritmo):
                    self.assertEqual(sem_excecao(agentes.calcular_teto, {}, proc, ritmo=ritmo), (8, "adaptativo: load 0.1 de 8 núcleos, 8.0 GB disponíveis"))
                    self.assertEqual(sem_excecao(agentes.calcular_teto, {"teto_maximo": 5}, proc, ritmo=ritmo), (5, mock.ANY))

    def test_le_o_ritmo_do_config_sem_caixa_nem_acento(self):
        for texto, esperado in (('{"ritmo": "econômico"}', "econômico"), ('{"ritmo": " Economico "}', "econômico"),
                                ('{"ritmo": "acelerado"}', "acelerado")):
            with self.subTest(texto=texto):
                self.assertEqual(agentes.ritmo_do_projeto(self.projeto(texto)), esperado)

    def test_ausente_invalido_ou_ilegivel_vale_o_padrao(self):
        for texto in (None, "{}", '{"ritmo": "turbo"}', '{"ritmo": 1}', '{"ritmo": null}', "[]", '"econômico"', "{ruim"):
            with self.subTest(texto=texto):
                self.assertEqual(sem_excecao(agentes.ritmo_do_projeto, self.projeto(texto)), "equilibrado")
        self.assertEqual(sem_excecao(agentes.ritmo_do_projeto, None), "equilibrado")


class RitmoNoModeloDeProjeto(unittest.TestCase):
    """E3.2/E3.3 (decisão do dono 3a, 12/11 11:06): projeto de hoje sem o campo funciona como `equilibrado`, sem mexer em nada."""

    MODELO = RAIZ / "templates/projeto/.forge/config.json"

    def projeto(self):
        raiz = pasta_temporaria(self)
        (raiz / ".forge").mkdir()
        return raiz

    def test_projeto_existente_sem_o_campo_vale_equilibrado_e_o_teto_de_antes(self):
        raiz = self.projeto()
        (raiz / ".forge/config.json").write_text('{\n  "pesados": ["make test"],\n  "caminhos_extra": [],\n  "teto_agentes": 3\n}\n', encoding="utf-8")
        ritmo = agentes.ritmo_do_projeto(raiz)
        self.assertEqual(ritmo, "equilibrado")
        self.assertEqual(agentes.calcular_teto({"teto_agentes": 3}, ritmo=ritmo)[0], 3)

    def test_config_que_nao_se_le_vale_equilibrado(self):
        casos = {"pasta no lugar do arquivo": lambda c: c.mkdir(), "bytes fora do UTF-8": lambda c: c.write_bytes(b'{"ritmo": "\xff"}')}
        for nome, preparo in casos.items():
            with self.subTest(caso=nome):
                raiz = self.projeto()
                preparo(raiz / ".forge/config.json")
                self.assertEqual(sem_excecao(agentes.ritmo_do_projeto, raiz), "equilibrado")

    def test_modelo_traz_o_ritmo_equilibrado_e_as_chaves_de_antes(self):
        dados = json.loads(self.MODELO.read_text(encoding="utf-8"))
        self.assertEqual(dados, {"pesados": [], "caminhos_extra": [], "ritmo": "equilibrado"})
        self.assertEqual(agentes.ritmo_valido(dados["ritmo"]), "equilibrado")


class ComandoRitmo(unittest.TestCase):
    def setUp(self):
        self.raiz = pasta_temporaria(self)
        self.env = sem_manutencao({"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(self.raiz), "LANG": "C.UTF-8",
                                   "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull})
        subprocess.run(["git", "init", "-q", str(self.raiz)], env=self.env, check=True)
        (self.raiz / ".forge").mkdir()
        self.config = self.raiz / ".forge/config.json"

    def forge(self, *args, cwd=None):
        return subprocess.run([sys.executable, "-I", str(RAIZ / "bin/forge-ritmo"), *args], cwd=cwd or self.raiz,
                              env=self.env, capture_output=True, text=True, timeout=30)

    def test_grava_o_valor_canonico_e_guarda_as_outras_chaves(self):
        self.config.write_text('{"pesados": ["make test"]}\n', encoding="utf-8")
        r = self.forge("economico")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(self.config.read_text(encoding="utf-8")), {"pesados": ["make test"], "ritmo": "econômico"})
        self.assertIn("Ritmo de agora: econômico", self.forge().stdout)

    def test_sem_valor_mostra_o_padrao_e_as_tres_opcoes(self):
        r = self.forge()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("equilibrado (padrão)", r.stdout)
        for nome in ("econômico", "equilibrado", "acelerado", "uma por vez"):
            self.assertIn(nome, r.stdout)
        self.assertFalse(self.config.exists())

    def test_valor_desconhecido_sai_2_sem_gravar(self):
        self.config.write_text('{"ritmo": "acelerado"}', encoding="utf-8")
        r = self.forge("turbo")
        self.assertEqual(r.returncode, 2)
        self.assertIn("valor desconhecido", r.stderr)
        self.assertNotIn("Traceback", r.stderr)
        self.assertEqual(self.config.read_text(encoding="utf-8"), '{"ritmo": "acelerado"}')
        self.assertEqual(self.forge("acelerado", "x").returncode, 2)

    def test_config_ilegivel_ou_nao_objeto_sai_1_sem_gravar(self):
        for texto in ("{ruim", "[]"):
            with self.subTest(texto=texto):
                self.config.write_text(texto, encoding="utf-8")
                r = self.forge("acelerado")
                self.assertEqual(r.returncode, 1)
                self.assertIn("nada gravado", r.stderr)
                self.assertNotIn("Traceback", r.stderr)
                self.assertEqual(self.config.read_text(encoding="utf-8"), texto)

    def test_fora_de_projeto_do_forge_sai_1(self):
        shutil.rmtree(self.raiz / ".forge")
        fora = pasta_temporaria(self)
        for preparo, cwd in ((None, None), ("arquivo", None), (None, fora)):
            with self.subTest(preparo=preparo, cwd=cwd):
                if preparo:  # `.forge` como arquivo, como no clone do Forge
                    (self.raiz / ".forge").write_text("arquivo\n", encoding="utf-8")
                r = self.forge("acelerado", cwd=cwd)
                self.assertEqual(r.returncode, 1)
                self.assertIn("projeto do Forge", r.stderr)
                self.assertNotIn("Traceback", r.stderr)

    def test_ritmo_gravado_que_nao_e_texto_mostra_o_padrao(self):
        self.config.write_text('{"ritmo": 1}', encoding="utf-8")
        r = self.forge()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("equilibrado (padrão)", r.stdout)

    def test_ajuda_sai_0_e_mostra_o_uso(self):
        r = self.forge("--help")
        self.assertEqual(r.returncode, 0)
        self.assertIn("forge ritmo <valor>", r.stdout)


# MEDIDA-TETOS-RETRO (v048 E14.431): `forge ritmo tetos --desde <ref>` lista, na retrospectiva, cada teto que subiu ou
# sumiu (limite_linhas em tests/config.json; tetos de docs/regras/orcamento.json) com o commit e o motivo; sem motivo sai 1.
CONFIG = "tests/config.json"
ORCAMENTO = "docs/regras/orcamento.json"


def orcamento(teto=100, alvo=50, nucleo=1000):
    return {"nucleo": {"teto_caracteres": nucleo},
            "agentes": {"x": {"teto": {"agente_caracteres": teto, "marcadores": 10}, "alvo": {"agente_caracteres": alvo}}}}


class Tetos(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix="tetos-"))
        self.addCleanup(shutil.rmtree, self.dir, True)
        self.env = sem_manutencao({"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(self.dir), "LANG": "C.UTF-8",
                                   "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null", "GIT_AUTHOR_NAME": "t",
                                   "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"})
        self.git("init", "-q", "-b", "develop")
        self.salvar("base", {CONFIG: {"limite_linhas": {"agente": 110, "skill": 133}}, ORCAMENTO: orcamento()})
        self.git("tag", "retro")

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.dir, env=self.env, capture_output=True, text=True, check=True).stdout

    def salvar(self, assunto, arquivos):
        for nome, dados in arquivos.items():
            (self.dir / nome).parent.mkdir(parents=True, exist_ok=True)
            (self.dir / nome).write_text(dados if isinstance(dados, str) else json.dumps(dados), encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", assunto)

    def tetos(self, *args, cwd=None):
        return subprocess.run([sys.executable, "-I", str(RAIZ / "bin/forge-ritmo"), "tetos", *args], cwd=cwd or self.dir, env=self.env,
                              capture_output=True, text=True, timeout=60)

    def sobe_no_ramo_e_mescla(self, corpo_do_merge):
        self.git("switch", "-q", "-c", "ramo")
        self.salvar("feat: sobe no ramo", {CONFIG: {"limite_linhas": {"agente": 300, "skill": 133}}})
        self.git("switch", "-q", "develop")
        self.salvar("docs: outro", {"leia.md": "x"})
        self.git("merge", "-q", "--no-ff", "ramo", "-m", "Merge pull request #1 from x/ramo", "-m", corpo_do_merge)

    def test_rodado_de_subpasta_acha_o_teto_que_subiu(self):
        self.salvar("feat: mais espaço", {CONFIG: {"limite_linhas": {"agente": 200, "skill": 133}}, "sub/leia.md": "x"})
        r = self.tetos("--desde", "HEAD~1", cwd=self.dir / "sub")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("limite_linhas.agente 110->200", r.stdout)

    def test_afrouxa_regra_no_corpo_do_merge_que_trouxe_o_commit_e_motivo(self):
        self.sobe_no_ramo_e_mescla("feat: sobe [afrouxa-regra: decisão do dono]")
        r = self.tetos("--desde", "retro")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("110->300", r.stdout)
        self.assertIn("motivo=afrouxa-regra · feat: sobe no ramo", r.stdout)

    def test_merge_sem_afrouxa_regra_segue_sem_motivo(self):
        self.sobe_no_ramo_e_mescla("feat: sobe")
        r = self.tetos("--desde", "retro")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("sem-motivo · feat: sobe no ramo", r.stdout)

    def test_merge_posterior_nao_da_motivo_a_commit_da_linha_principal(self):
        self.salvar("feat: sobe direto", {CONFIG: {"limite_linhas": {"agente": 300, "skill": 133}}})
        self.git("switch", "-q", "-c", "outro")
        self.salvar("docs: alheio", {"leia.md": "x"})
        self.git("switch", "-q", "develop")
        self.salvar("docs: mais", {"mais.md": "x"})
        self.git("merge", "-q", "--no-ff", "outro", "-m", "Merge pull request #2", "-m", "chore: x [afrouxa-regra: outro caso]")
        r = self.tetos("--desde", "retro")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("sem-motivo · feat: sobe direto", r.stdout)

    def test_commit_depois_do_que_sobe_o_teto_ainda_acha_o_merge(self):
        self.git("switch", "-q", "-c", "ramo")
        self.salvar("feat: sobe no ramo", {CONFIG: {"limite_linhas": {"agente": 300, "skill": 133}}})
        self.salvar("docs: depois", {"depois.md": "x"})
        self.git("switch", "-q", "develop")
        self.salvar("docs: outro", {"leia.md": "x"})
        self.git("merge", "-q", "--no-ff", "ramo", "-m", "Merge pull request #1", "-m", "[afrouxa-regra: decisão do dono]")
        r = self.tetos("--desde", "retro")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("motivo=afrouxa-regra · feat: sobe no ramo", r.stdout)

    def test_ramo_que_mesclou_a_develop_ainda_acha_o_merge(self):
        self.git("switch", "-q", "-c", "ramo")
        self.salvar("feat: sobe no ramo", {CONFIG: {"limite_linhas": {"agente": 300, "skill": 133}}})
        self.git("switch", "-q", "develop")
        self.salvar("docs: outro", {"leia.md": "x"})
        self.git("switch", "-q", "ramo")
        self.git("merge", "-q", "--no-ff", "develop", "-m", "Merge develop")
        self.git("switch", "-q", "develop")
        self.git("merge", "-q", "--no-ff", "ramo", "-m", "Merge pull request #1", "-m", "[afrouxa-regra: y]")
        r = self.tetos("--desde", "retro")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("motivo=afrouxa-regra · feat: sobe no ramo", r.stdout)

    def test_merge_alheio_anterior_nao_da_motivo_ao_commit_do_ramo(self):
        self.git("switch", "-q", "-c", "ramo")
        self.salvar("feat: sobe no ramo", {CONFIG: {"limite_linhas": {"agente": 300, "skill": 133}}})
        self.git("switch", "-q", "-c", "outro", "develop")
        self.salvar("docs: alheio", {"leia.md": "x"})
        self.git("switch", "-q", "develop")
        self.git("merge", "-q", "--no-ff", "outro", "-m", "Merge pull request #2", "-m", "[afrouxa-regra: outro caso]")
        self.git("merge", "-q", "--no-ff", "ramo", "-m", "Merge pull request #1", "-m", "feat: sobe")
        r = self.tetos("--desde", "retro")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("sem-motivo · feat: sobe no ramo", r.stdout)

    def test_limite_que_sobe_sem_motivo_sai_1_com_o_commit(self):
        self.salvar("feat: mais espaço", {CONFIG: {"limite_linhas": {"agente": 120, "skill": 133}}})
        r = self.tetos("--desde", "retro")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("tetos: tests/config.json limite_linhas.agente 110->120 em ", r.stdout)
        self.assertIn("sem-motivo · feat: mais espaço", r.stdout)
        self.assertIn("tetos: subiram=1 sem-motivo=1", r.stdout)

    def test_limite_que_sobe_com_afrouxa_regra_no_assunto_sai_0(self):
        self.salvar("feat: mais espaço [Afrouxa-Regra: decisão do dono]", {CONFIG: {"limite_linhas": {"agente": 120, "skill": 133}}})
        r = self.tetos("--desde", "retro")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("motivo=afrouxa-regra", r.stdout)
        self.assertIn("tetos: subiram=1 sem-motivo=0", r.stdout)

    def test_teto_que_desce_ou_nasce_nao_conta(self):
        self.salvar("feat: aperta", {CONFIG: {"limite_linhas": {"agente": 100, "skill": 133, "hooks": 300}},
                                     ORCAMENTO: orcamento(teto=90, nucleo=900)})
        r = self.tetos("--desde", "retro")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(r.stdout, "tetos: subiram=0 sem-motivo=0\n")

    def test_limite_removido_conta_como_afrouxado(self):
        self.salvar("chore: limpa", {CONFIG: {"limite_linhas": {"agente": 110}}})
        r = self.tetos("--desde", "retro")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("limite_linhas.skill 133->removido", r.stdout)

    def test_orcamento_conta_teto_do_agente_e_do_nucleo_e_ignora_o_alvo(self):
        self.salvar("docs: alvo novo", {ORCAMENTO: orcamento(alvo=80)})
        self.salvar("docs: textos", {ORCAMENTO: orcamento(teto=150, alvo=80, nucleo=1200)})
        r = self.tetos("--desde", "retro")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("docs/regras/orcamento.json agentes.x.agente_caracteres 100->150", r.stdout)
        self.assertIn("docs/regras/orcamento.json nucleo.teto_caracteres 1000->1200", r.stdout)
        self.assertNotIn("alvo", r.stdout)
        self.assertIn("tetos: subiram=2 sem-motivo=2", r.stdout)

    def test_subida_antes_do_desde_fica_fora(self):
        self.salvar("feat: mais espaço", {CONFIG: {"limite_linhas": {"agente": 120, "skill": 133}}})
        self.git("tag", "-f", "retro")
        self.assertEqual(self.tetos("--desde", "retro").stdout, "tetos: subiram=0 sem-motivo=0\n")

    def test_json_ilegivel_ou_valor_nao_inteiro_nao_derruba(self):
        self.salvar("wip: tipos", {CONFIG: {"limite_linhas": {"agente": True, "skill": "200"}}})
        self.salvar("wip: quebrado", {CONFIG: "{", ORCAMENTO: "[]"})
        r = self.tetos("--desde", "retro")
        self.assertNotIn("Traceback", r.stderr)
        self.assertIn("limite_linhas.agente 110->removido", r.stdout)
        self.assertIn("nucleo.teto_caracteres 1000->removido", r.stdout)
        self.assertNotIn("->200", r.stdout)
        self.assertNotIn("->True", r.stdout)

    def test_ref_invalida_sai_2(self):
        r = self.tetos("--desde", "nao-existe")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("ref inválida: nao-existe", r.stderr)

    def test_uso_errado_sai_2(self):
        for args in ((), ("--desde",), ("--ate", "retro"), ("--desde", "--help"), ("--desde", "retro", "x")):
            with self.subTest(args=args):
                r = self.tetos(*args)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("uso: forge ritmo tetos --desde <ref>", r.stderr)


if __name__ == "__main__":
    unittest.main()
