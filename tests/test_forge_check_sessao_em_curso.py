"""FORGE-VERSAO-NOVA-NAO-TRAVA-SESSAO, PR-1e1 (E1.3370): `prova_de_sessao_em_curso` só devolve True com tudo provado.

Ataques de docs/security/ameacas/v049-versao-patch-v2.md (V1.1f, V1.2a, V1.2b, V1.2e-a, V1.3a, V1.3c, V1.3d) e os itens forjado,
em-curso e prazo da §6 do desenho, uma linha por forma. Cada tabela parte do projeto legítimo, conferido antes e depois das formas,
para nenhuma recusa vir de outro motivo. O relógio entra por troca de função (`agora_utc`), nunca por variável de ambiente."""
import datetime
import importlib.machinery
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import types
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_manutencao  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
VERSAO, ULTIMA = "0.50.0", "0.50.2"
AGORA = datetime.datetime(2026, 12, 20, 12, 0, tzinfo=datetime.timezone.utc)
ABERTURA = {"em": "2026-12-19T03:00:00", "versao": VERSAO, "ultima_vista": "0.50.1", "atras_desde": "2026-12-19"}
CACHE = {"data": "2026-12-20", "texto": "saiu a 0.50.2", "defasado": True, "atual": VERSAO, "ultima": ULTIMA,
         "patch_sem_guarda": True, "avisado": True}
REGISTROS = [".forge/run/abertura", ".forge/run/versao-nova"]
SANDBOX = {"enabled": True, "failIfUnavailable": True, "allowUnsandboxedCommands": False,
           "filesystem": {"denyWrite": [".forge/config.json", *REGISTROS]}}
SETTINGS, LOCAL, CONFIG = ".claude/settings.json", ".claude/settings.local.json", ".forge/config.json"
AUSENTE = object()


def carregar():
    carregador = importlib.machinery.SourceFileLoader("forge_check_em_curso", str(RAIZ / "bin/forge-check"))
    modulo = importlib.util.module_from_spec(importlib.util.spec_from_loader("forge_check_em_curso", carregador))
    carregador.exec_module(modulo)
    modulo.versao_da_propria_copia = lambda: VERSAO
    return modulo


FC = carregar()


def com(base, **campos):
    """Cópia de `base` com os campos trocados; `AUSENTE` tira o campo."""
    return {k: v for k, v in {**base, **campos}.items() if v is not AUSENTE}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(os.path.realpath(tempfile.mkdtemp()))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        limpo = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(self.tmp), "GIT_CONFIG_NOSYSTEM": "1",
                 "GIT_CONFIG_GLOBAL": os.devnull, "TZ": "UTC"}  # AR-4: nada do ambiente de quem roda
        self.env = sem_manutencao(limpo)
        ambiente = mock.patch.dict(os.environ, limpo, clear=True)
        self.addCleanup(time.tzset)  # roda depois do `stop`: devolve o fuso de quem chamou
        ambiente.start()
        self.addCleanup(ambiente.stop)
        time.tzset()
        self.relogio(AGORA)
        self.proj = self.tmp / "proj"
        for pasta in (".forge/run", ".claude"):
            (self.proj / pasta).mkdir(parents=True)
        (self.proj / ".gitignore").write_text(".forge/run/\n", encoding="utf-8")
        self.legitimo()
        self.git("init", "-q")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "base")

    def relogio(self, agora):
        troca = mock.patch.object(FC, "agora_utc", lambda: agora)
        troca.start()
        self.addCleanup(troca.stop)

    def git(self, *args):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "init.defaultBranch=main", *args],
                       cwd=self.proj, env=self.env, check=True, capture_output=True)

    def gravar(self, rel, dados):
        """Troca o arquivo: `AUSENTE` o tira, texto entra cru, o resto entra como JSON."""
        arq = self.proj / rel
        if arq.is_symlink() or arq.is_file():
            arq.unlink()
        elif arq.is_dir():
            shutil.rmtree(arq)
        if dados is not AUSENTE:
            arq.write_text(dados if isinstance(dados, str) else json.dumps(dados), encoding="utf-8")

    def legitimo(self):
        for rel, dados in ((REGISTROS[0], ABERTURA), (REGISTROS[1], CACHE), (SETTINGS, {"sandbox": SANDBOX}), (LOCAL, AUSENTE),
                           (CONFIG, {"hooks_desligados": []})):
            self.gravar(rel, dados)

    def prova(self, raiz=None):
        return FC.prova_de_sessao_em_curso(raiz or self.proj)

    def vale(self):
        self.assertIs(self.prova(), True, "o projeto legítimo tem de valer; sem isso a recusa não prova nada")

    def recusa(self, rel, formas):
        """Cada forma de `rel`, sozinha sobre o projeto legítimo, dá False."""
        self.vale()
        for nome, dados in formas.items():
            with self.subTest(arquivo=rel, forma=nome):
                self.gravar(rel, dados)
                self.assertIs(self.prova(), False)
            self.legitimo()
        self.vale()


class Legitimo(Base):
    def test_sessao_em_curso_provada(self):
        self.vale()

    def test_atras_desde_de_hoje_e_do_dia_da_abertura(self):
        for em, desde in (("2026-12-20T00:00:00", "2026-12-20"), ("2026-12-01T00:00:00", "2026-12-20"),
                          ("2026-12-19T23:59:59", "2026-12-19")):
            with self.subTest(em=em, desde=desde):
                self.gravar(REGISTROS[0], com(ABERTURA, em=em, atras_desde=desde))
                self.vale()

    def test_settings_local_que_nao_mexe_no_sandbox(self):
        for local in ({}, {"permissions": {}}, {"sandbox": {}}, {"sandbox": {"enabled": True, "allowUnsandboxedCommands": False}},
                      {"sandbox": {"failIfUnavailable": True, "excludedCommands": []}}, {"disableAllHooks": False}):
            with self.subTest(local=local):
                self.gravar(LOCAL, local)
                self.vale()

    def test_settings_com_a_lista_de_excluidos_vazia_e_os_hooks_ligados(self):
        self.gravar(SETTINGS, {"disableAllHooks": False, "sandbox": com(SANDBOX, excludedCommands=[])})
        self.vale()

    def test_config_sem_a_chave_ou_com_outro_hook_desligado(self):
        for config in ({}, {"hooks_desligados": ["sugerir"]}):
            with self.subTest(config=config):
                self.gravar(CONFIG, config)
                self.vale()

    def test_registro_no_teto_de_4096_bytes(self):
        texto = json.dumps(ABERTURA)
        self.gravar(REGISTROS[0], texto + " " * (4096 - len(texto)))
        self.vale()

    def test_chave_do_relogio_no_cache_nao_atrapalha(self):
        self.gravar(REGISTROS[1], com(CACHE, relogio={"data": "2026-12-20"}, relogio_falhou_em=1.0))
        self.vale()


class Forjado(Base):
    """Item `forjado`: sem a barreira do sandbox (condição 6), nenhum registro prova nada."""

    def test_settings_sem_a_barreira(self):
        def settings(**campos):
            return {"sandbox": com(SANDBOX, **campos)}
        self.recusa(SETTINGS, {
            "ausente": AUSENTE, "vazio": "", "ilegível": "{", "lista": [], "sem sandbox": {}, "sandbox lista": {"sandbox": []},
            "enabled ausente": settings(enabled=AUSENTE), "enabled false": settings(enabled=False), "enabled 1": settings(enabled=1),
            "enabled texto": settings(enabled="true"),
            "sem sandbox liberado": settings(allowUnsandboxedCommands=True),
            "sem sandbox ausente": settings(allowUnsandboxedCommands=AUSENTE),
            "sem sandbox 0": settings(allowUnsandboxedCommands=0),
            # S1: projeto legítimo do teste, `settings.json` com `sandbox.excludedCommands: ["*"]`
            "exclui tudo": settings(excludedCommands=["*"]), "exclui um comando": settings(excludedCommands=["docker *"]),
            "exclui null": settings(excludedCommands=None), "exclui texto": settings(excludedCommands="*"),
            # S3: projeto legítimo do teste, `settings.json` com `sandbox.failIfUnavailable: false` (e a chave ausente, que é o legítimo do teste)
            "falha aberta": settings(failIfUnavailable=False), "falha ausente": settings(failIfUnavailable=AUSENTE),
            "falha null": settings(failIfUnavailable=None), "falha 1": settings(failIfUnavailable=1),
            "sem filesystem": settings(filesystem=AUSENTE), "filesystem lista": settings(filesystem=[]),
            "sem denyWrite": settings(filesystem={}),
            "só abertura": settings(filesystem={"denyWrite": [REGISTROS[0]]}),
            "só versao-nova": settings(filesystem={"denyWrite": [REGISTROS[1]]}),
            "denyWrite texto": settings(filesystem={"denyWrite": " ".join(REGISTROS)}),
            "denyWrite objeto": settings(filesystem={"denyWrite": dict.fromkeys(REGISTROS, True)}),
            "entradas no allowWrite": settings(filesystem={"allowWrite": REGISTROS})})

    def test_settings_local_que_afrouxa(self):
        self.recusa(LOCAL, {
            "desliga": {"sandbox": {"enabled": False}}, "desliga com null": {"sandbox": {"enabled": None}},
            "libera sem sandbox": {"sandbox": {"allowUnsandboxedCommands": True}}, "sandbox lista": {"sandbox": []},
            # S2: projeto legítimo do teste, `settings.local.json` com `{"sandbox": {"excludedCommands": ["*"]}}`
            "exclui tudo": {"sandbox": {"excludedCommands": ["*"]}}, "exclui null": {"sandbox": {"excludedCommands": None}},
            "exclui um comando": {"sandbox": {"excludedCommands": ["docker *"]}},
            # S4: projeto legítimo do teste, `settings.local.json` com `{"sandbox": {"failIfUnavailable": false}}`
            "falha aberta": {"sandbox": {"failIfUnavailable": False}}, "falha null": {"sandbox": {"failIfUnavailable": None}},
            "ilegível": "{", "vazio": "", "lista": []})

    def test_settings_local_link_ou_pasta(self):
        self.vale()
        (self.proj / LOCAL).symlink_to("nao-existe.json")
        self.assertIs(self.prova(), False)
        for leitura in (FC.sandbox_guarda_os_registros, FC.registros_do_doutor):  # cada uma sozinha: na prova, uma encobre a outra
            with self.subTest(leitura=leitura.__name__), self.assertRaises(ValueError):
                leitura(self.proj)
        self.gravar(LOCAL, AUSENTE)
        (self.proj / LOCAL).mkdir()
        self.assertIs(self.prova(), False)

    def test_cache_forjado_ou_herdado(self):
        self.recusa(REGISTROS[1], {
            "ausente": AUSENTE, "vazio": "", "null": "null", "objeto vazio": {}, "lista": [CACHE], "ilegível": "{",
            "marca false": com(CACHE, patch_sem_guarda=False), "marca ausente": com(CACHE, patch_sem_guarda=AUSENTE),
            "marca 1": com(CACHE, patch_sem_guarda=1), "marca texto": com(CACHE, patch_sem_guarda="true"),
            "consulta desligada": com(CACHE, consulta="desligada"), "consulta null": com(CACHE, consulta=None),
            "falhou_em": com(CACHE, falhou_em=1.0), "falhou_em null": com(CACHE, falhou_em=None),
            "de ontem": com(CACHE, data="2026-12-19"), "de amanhã": com(CACHE, data="2026-12-21"), "sem data": com(CACHE, data=AUSENTE),
            "defasado false": com(CACHE, defasado=False), "defasado 1": com(CACHE, defasado=1),
            "defasado ausente": com(CACHE, defasado=AUSENTE),
            "atual de outra versão": com(CACHE, atual="0.49.9"), "atual ausente": com(CACHE, atual=AUSENTE),
            "ultima fora da forma": com(CACHE, ultima="v0.50.2"), "ultima ausente": com(CACHE, ultima=AUSENTE),
            "ultima em outros dígitos": com(CACHE, ultima="0.50.\u0662"), "ultima lista": com(CACHE, ultima=[0, 50, 2]),
            "maior que 4 KiB": com(CACHE, texto="x" * 4096), "aninhado": "[" * 4000})


class EmCurso(Base):
    """Item `em-curso`: a abertura ausente, plantada, de outra versão ou posterior à versão vista."""

    def test_abertura_fora_da_forma(self):
        texto = json.dumps(ABERTURA)
        self.recusa(REGISTROS[0], {
            "ausente": AUSENTE, "0 byte": "", "null": "null", "objeto vazio": {}, "lista": [ABERTURA], "ilegível": "{",
            "maior que 4 KiB": texto + " " * (4097 - len(texto)), "aninhado": "[" * 4000, "chave a mais": com(ABERTURA, x=1),
            "sem em": com(ABERTURA, em=AUSENTE), "sem atras_desde": com(ABERTURA, atras_desde=AUSENTE)})

    def test_versoes_da_abertura(self):
        self.recusa(REGISTROS[0], {
            "de outra versão": com(ABERTURA, versao="0.49.9"), "versao null": com(ABERTURA, versao=None),
            "vista null": com(ABERTURA, ultima_vista=None), "vista igual": com(ABERTURA, ultima_vista=ULTIMA),
            "vista acima": com(ABERTURA, ultima_vista="0.50.3"), "vista número": com(ABERTURA, ultima_vista=50),
            "vista com v": com(ABERTURA, ultima_vista="v0.50.1"), "vista com fim de linha": com(ABERTURA, ultima_vista="0.50.1\n"),
            "vista em outros dígitos": com(ABERTURA, ultima_vista="0.50.\u0661")})

    def test_copia_em_uso_sem_versao_estrita(self):
        for versao in ("", None, "0.50.0-dev"):
            with self.subTest(versao=versao), mock.patch.object(FC, "versao_da_propria_copia", lambda v=versao: v):
                self.gravar(REGISTROS[0], com(ABERTURA, versao=versao))
                self.gravar(REGISTROS[1], com(CACHE, atual=versao))
                self.assertIs(self.prova(), False)

    def test_copia_em_uso_ja_na_ultima(self):
        with mock.patch.object(FC, "versao_da_propria_copia", lambda: ULTIMA):
            self.gravar(REGISTROS[0], com(ABERTURA, versao=ULTIMA))
            self.gravar(REGISTROS[1], com(CACHE, atual=ULTIMA))
            self.assertIs(self.prova(), False)

    def test_registro_link_pasta_ou_fila(self):
        for rel in (*REGISTROS, SETTINGS, CONFIG):
            arq, fora = self.proj / rel, self.proj / "fora.json"
            with self.subTest(arquivo=rel, forma="link para arquivo legítimo"):
                self.vale()
                shutil.copy(arq, fora)
                arq.unlink()
                arq.symlink_to(fora)
                self.assertIs(self.prova(), False)
            with self.subTest(arquivo=rel, forma="pasta"):
                arq.unlink()
                arq.mkdir()
                self.assertIs(self.prova(), False)
            with self.subTest(arquivo=rel, forma="fila"):
                arq.rmdir()
                os.mkfifo(arq)
                self.assertIs(self.prova(), False)
            arq.unlink()
            self.legitimo()

    def test_pasta_que_e_link(self):
        for rel in (".forge/run", ".forge", ".claude"):
            with self.subTest(pasta=rel):
                self.vale()
                pasta, fora = self.proj / rel, self.tmp / "fora"
                pasta.rename(fora)
                pasta.symlink_to(fora)
                self.assertIs(self.prova(), False)
                pasta.unlink()
                fora.rename(pasta)

    def test_registro_versionado(self):
        for rel in REGISTROS:
            with self.subTest(arquivo=rel):
                self.vale()
                self.git("add", "-f", rel)
                self.assertIs(self.prova(), False)
                self.git("rm", "-q", "--cached", rel)

    def test_git_que_nao_responde(self):
        self.vale()
        for resposta in ((128, ""), (0, "")):
            with self.subTest(resposta=resposta), mock.patch.object(FC, "git", lambda *a, r=resposta, **k: r):
                self.assertIs(self.prova(), False)
        with mock.patch.object(FC, "git", side_effect=subprocess.TimeoutExpired("git", 1)):
            self.assertIs(self.prova(), False)

    def test_so_na_worktree(self):
        copia = self.tmp / "copia"
        self.git("worktree", "add", "-q", "--detach", str(copia))
        (copia / ".forge/run").mkdir(parents=True)
        for rel in REGISTROS:
            shutil.copy(self.proj / rel, copia / rel)
        self.assertIs(self.prova(copia), False)  # a worktree nunca vale, nem com tudo no lugar
        self.vale()
        for rel in REGISTROS:
            self.gravar(rel, AUSENTE)
        self.assertIs(self.prova(FC.raiz_principal(copia)), False)

    def test_doutor_desligado(self):
        self.recusa(CONFIG, {"desligado": {"hooks_desligados": ["sugerir", "doutor"]}, "texto": {"hooks_desligados": "nenhum"},
                             "null": {"hooks_desligados": None}, "ausente": AUSENTE, "ilegível": "{", "lista": []})

    def test_todos_os_hooks_desligados_no_settings(self):
        self.recusa(SETTINGS, {repr(v): {"disableAllHooks": v, "sandbox": SANDBOX} for v in (True, None, 1, 0, "false")})

    def test_todos_os_hooks_desligados_no_settings_local(self):
        self.recusa(LOCAL, {repr(v): {"disableAllHooks": v} for v in (True, None, 1, 0, "false")})

    def test_objeto_estrito_diz_o_que_recusa(self):
        arq = self.proj / REGISTROS[0]
        for nome, dados in {"ausente": AUSENTE, "lista": [], "null": "null", "maior que o teto": "{}" + " " * 9}.items():
            with self.subTest(forma=nome):
                self.gravar(REGISTROS[0], dados)
                with self.assertRaisesRegex(ValueError, "abertura fora da forma"):
                    FC.objeto_estrito(arq, 10)
        self.gravar(REGISTROS[0], "{}" + " " * 8)
        self.assertEqual(FC.objeto_estrito(arq, 10), {})

    def test_pasta_que_nao_existe(self):
        self.assertIs(self.prova(self.tmp / "nada"), False)


class Prazo(Base):
    """Item `prazo`: `atras_desde` só vale na forma estrita, entre a abertura e hoje, com menos de 2 dias, em UTC do sistema."""

    def test_atras_desde_fora_da_forma_ou_do_intervalo(self):
        antiga = com(ABERTURA, em="2026-12-01T03:00:00")  # para só a regra do prazo recusar as datas velhas
        self.recusa(REGISTROS[0], {
            "null": com(antiga, atras_desde=None), "futuro": com(antiga, atras_desde="2026-12-21"),
            "muito futuro": com(antiga, atras_desde="2099-01-01"), "2 dias": com(antiga, atras_desde="2026-12-18"),
            "3 dias": com(antiga, atras_desde="2026-12-17"),
            "anterior a em": com(ABERTURA, em="2026-12-20T03:00:00"),
            "sem traços": com(antiga, atras_desde="20261219"), "semana ISO": com(antiga, atras_desde="2026-W51-6"),
            "com hora": com(antiga, atras_desde="2026-12-19T00:00:00"), "fim de linha": com(antiga, atras_desde="2026-12-19\n"),
            "outros dígitos": com(antiga, atras_desde="2026-12-1\u0669"), "dia que não existe": com(antiga, atras_desde="2026-12-32"),
            "número": com(antiga, atras_desde=20261219), "lista": com(antiga, atras_desde=["2026-12-19"])})

    def test_em_fora_da_forma(self):
        self.recusa(REGISTROS[0], {
            "null": com(ABERTURA, em=None), "só data": com(ABERTURA, em="2026-12-19"), "número": com(ABERTURA, em=1),
            "com fuso": com(ABERTURA, em="2026-12-19T03:00:00+14:00"), "hora que não existe": com(ABERTURA, em="2026-12-19T25:00:00"),
            "fim de linha": com(ABERTURA, em="2026-12-19T03:00:00\n"), "sem traços": com(ABERTURA, em="20261219T030000")})

    def test_forge_hoje_no_ambiente_nao_segura_o_prazo(self):
        self.relogio(AGORA + datetime.timedelta(days=2))  # 3 dias depois de `atras_desde`
        for hoje in (ABERTURA["atras_desde"], CACHE["data"], "2026-12-22"):
            with self.subTest(forge_hoje=hoje), mock.patch.dict(os.environ, {"FORGE_HOJE": hoje}):
                for data in ("2026-12-22", hoje):  # o cache do dia do sistema ou o do dia da variável
                    self.gravar(REGISTROS[1], com(CACHE, data=data))
                    self.assertIs(self.prova(), False)

    def test_forge_hoje_no_ambiente_nao_derruba_a_prova(self):
        with mock.patch.dict(os.environ, {"FORGE_HOJE": "2030-01-01"}):
            self.vale()

    def test_tz_no_ambiente_nao_segura_o_prazo(self):
        antiga = com(ABERTURA, em="2026-12-01T03:00:00", atras_desde="2026-12-18")  # 2 dias em UTC; 1 no fuso atrasado
        for tz, hora, local in (("XXX+12", 3, "2026-12-19"), ("XXX-14", 12, "2026-12-21")):
            with self.subTest(tz=tz), mock.patch.dict(os.environ, {"TZ": tz}):
                time.tzset()
                self.relogio(AGORA.replace(hour=hora))
                self.gravar(REGISTROS[1], com(CACHE, data=local))
                self.gravar(REGISTROS[0], antiga)
                self.assertIs(self.prova(), False)
                self.gravar(REGISTROS[0], com(antiga, atras_desde="2026-12-19"))
                self.vale()  # o cache é do dia local (resíduo da §3 item 4): só o prazo recusou acima
        time.tzset()

    def test_relogio_do_sistema_em_utc(self):
        real = carregar().agora_utc
        with mock.patch.dict(os.environ, {"FORGE_HOJE": "2000-01-01", "TZ": "XXX-14"}):
            time.tzset()
            agora = real()
        self.assertEqual(agora.utcoffset(), datetime.timedelta(0))
        self.assertLess(abs(agora.timestamp() - time.time()), 60)

    def test_prazo_nao_vem_do_projeto(self):
        self.assertEqual(FC.PRAZO_SESSAO_EM_CURSO, 2)
        self.gravar(CONFIG, {"hooks_desligados": [], "prazo_sessao_em_curso": 99, "PRAZO_SESSAO_EM_CURSO": 99})
        self.gravar(REGISTROS[0], com(ABERTURA, em="2026-12-01T03:00:00", atras_desde="2026-12-18"))
        with mock.patch.dict(os.environ, {"PRAZO_SESSAO_EM_CURSO": "99"}):
            self.assertIs(self.prova(), False)


class SemChamador(Base):
    def test_a_guarda_nao_chama_a_prova(self):
        with mock.patch.object(FC, "prova_de_sessao_em_curso", side_effect=AssertionError("a guarda chamou a prova")):
            estado = FC.comparar_com_o_cache_do_projeto(self.proj)[0]
            nivel = FC.avaliar_versao(types.SimpleNamespace(cmd="pr", alvo=None, base=None), self.proj)[0]
        self.assertEqual((estado, nivel), ("atrasada", "bloqueio"))  # o PR-1e2 é quem muda isto


if __name__ == "__main__":
    unittest.main()
