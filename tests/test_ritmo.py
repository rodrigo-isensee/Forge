"""RITMO (0.45.7, E3): `ritmo` no .forge/config.json, lido pelo hook `agentes` e gravado pelo `forge ritmo`."""
import contextlib
import datetime
import io
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "hooks"))
sys.path.insert(0, str(RAIZ / "tests"))
import agentes  # noqa: E402
import vigia  # noqa: E402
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


def proc_simulado(caso):
    pasta = pasta_temporaria(caso)
    (pasta / "loadavg").write_text("0.1\n", encoding="utf-8")
    (pasta / "meminfo").write_text("MemTotal: 16777216 kB\nMemAvailable: 8388608 kB\n", encoding="utf-8")
    return pasta


class RitmoNoHook(unittest.TestCase):
    def test_economico_limita_a_um_qualquer_teto(self):
        proc = proc_simulado(self)
        with mock.patch.dict(os.environ, {"FORGE_NPROC": "8"}):
            for config in ({}, {"teto_agentes": 4}, {"teto_maximo": 5}):
                with self.subTest(config=config):
                    teto, motivo = agentes.calcular_teto(config, proc, ritmo="econômico")
                    self.assertEqual(teto, 1)
                    self.assertIn("ritmo econômico", motivo)

    def test_equilibrado_e_acelerado_ficam_no_teto_de_sempre(self):
        proc = proc_simulado(self)
        with mock.patch.dict(os.environ, {"FORGE_NPROC": "8"}):
            for ritmo in ("equilibrado", "acelerado"):
                with self.subTest(ritmo=ritmo):
                    self.assertEqual(sem_excecao(agentes.calcular_teto, {}, proc, ritmo=ritmo), (8, "adaptativo: load 0.1 de 8 núcleos, 8.0 GB disponíveis"))
                    self.assertEqual(sem_excecao(agentes.calcular_teto, {"teto_maximo": 5}, proc, ritmo=ritmo), (5, mock.ANY))

    def test_le_o_ritmo_do_config_sem_caixa_nem_acento(self):
        for valor, esperado in (("econômico", "econômico"), (" Economico ", "econômico"), ("acelerado", "acelerado")):
            with self.subTest(valor=valor):
                self.assertEqual(agentes.ritmo_do_projeto({"ritmo": valor}), esperado)

    def test_ausente_ou_invalido_vale_o_padrao(self):
        """O config que não se lê ou não é objeto não chega aqui: recusa o disparo (`RitmoDoConfigJaLido`)."""
        for config in ({}, {"ritmo": "turbo"}, {"ritmo": 1}, {"ritmo": None}, {"ritmo": ["econômico"]}):
            with self.subTest(config=config):
                self.assertEqual(sem_excecao(agentes.ritmo_do_projeto, config), "equilibrado")


class Esperou(BaseException):
    """Fora de OSError e ValueError: o alarme não se confunde com a leitura recusada."""


class RitmoDoConfigJaLido(unittest.TestCase):
    """TETO-RITMO-LEITURA-DUPLA (v049 E1.3555): o ritmo sai do config que o hook já leu, sem abrir o arquivo de novo. Em link ou
    grande, o config vale como o regular: sem o campo, `equilibrado` (dono, 12/11 11:06); `econômico`, 1 agente (segurança G1)."""

    FORMAS = ("regular", "grande", "link")
    DISPARO = {"subagent_type": "Explore", "description": "Ler", "prompt": "..."}

    def setUp(self):
        self.raiz, self.fora = pasta_temporaria(self), pasta_temporaria(self)
        self.env = sem_manutencao({"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(self.fora), "LANG": "C.UTF-8",
                                   "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull, "FORGE_NPROC": "4",
                                   "FORGE_PROC": str(proc_simulado(self)), "FORGE_MAQUINA": str(self.fora / "maquina")})
        subprocess.run(["git", "init", "-q", str(self.raiz)], env=self.env, check=True)
        (self.raiz / ".forge" / "run").mkdir(parents=True)
        (self.raiz / ".forge" / "versao").write_text("0.5.0\n", encoding="utf-8")
        self.config = self.raiz / ".forge" / "config.json"

    def escrever(self, forma, **valores):
        """O config com `teto_agentes` 6 e os `valores`: arquivo regular, acima de 64 KiB ou link."""
        self.config.unlink(missing_ok=True)
        texto = json.dumps({"teto_agentes": 6, **valores}) + " " * (agentes._maquina.TETO_DE_BYTES if forma == "grande" else 0)
        destino = self.fora / "config.json" if forma == "link" else self.config
        destino.write_text(texto, encoding="utf-8")
        if forma == "link":
            self.config.symlink_to(destino)

    def disparar_com_um_ativo(self):
        """O hook inteiro, noutro processo, com 1 agente ativo: o segundo só sai fora do `econômico`."""
        ativo = {"id": "a0", "tipo": "forge:x", "descricao": "d0", "desde": time.time()}
        (self.raiz / ".forge" / "run" / "agentes.json").write_text(json.dumps({"agentes": [ativo]}), encoding="utf-8")
        entrada = {"cwd": str(self.raiz), "hook_event_name": "PreToolUse", "tool_name": "Agent", "tool_use_id": "toolu_1",
                   "tool_input": self.DISPARO}
        return subprocess.run([sys.executable, str(RAIZ / "hooks/agentes.py")], input=json.dumps(entrada), cwd=self.raiz,
                              env=self.env, capture_output=True, text=True, timeout=60)

    def trocar_por_fifo(self):
        self.config.unlink()
        os.mkfifo(self.config)

    def no_prazo(self, funcao, *args):
        def esperou(*_):
            raise Esperou

        antes = signal.signal(signal.SIGALRM, esperou)
        signal.alarm(3)
        try:
            return funcao(*args)
        except Esperou:
            self.fail("a leitura do ritmo esperou o FIFO")
        finally:
            signal.alarm(0)
            signal.signal(signal.SIGALRM, antes)

    def test_fora_do_economico_o_teto_fica_em_link_ou_grande(self):
        """N1: sem o campo `ritmo` (projeto de antes) ou com outro valor, o segundo agente sai nas três formas."""
        for forma in self.FORMAS:
            for valores in ({}, {"ritmo": "equilibrado"}, {"ritmo": "acelerado"}):
                with self.subTest(forma=forma, **valores):
                    self.escrever(forma, **valores)
                    r = self.disparar_com_um_ativo()
                    self.assertEqual(r.returncode, 0, r.stderr)

    def test_economico_em_link_ou_grande_mantem_o_limite_de_um_agente(self):
        for forma in self.FORMAS:
            with self.subTest(forma=forma):
                self.escrever(forma, ritmo="econômico")
                r = self.disparar_com_um_ativo()
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertIn("1 agentes ativos, teto 1", r.stderr)
                self.assertIn("ritmo econômico", r.stderr)

    def test_config_que_nao_se_le_recusa_e_diz_a_causa(self):
        """N2: a recusa cita a configuração ilegível, não o ritmo, que `forge ritmo equilibrado` não resolveria."""
        for nome, conteudo in (("bytes fora do UTF-8", b'{"ritmo": "\xff"}'), ("JSON cortado", b"{ruim"), ("lista", b"[]"),
                               ("texto", '"econômico"'.encode()), ("pasta", None)):
            with self.subTest(nome):
                if conteudo is None:
                    self.config.unlink()
                    self.config.mkdir()
                else:
                    self.config.write_bytes(conteudo)
                r = self.disparar_com_um_ativo()
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertIn("configuração ilegível", r.stderr)
                self.assertNotIn("ritmo", r.stderr)

    @unittest.skipUnless(hasattr(os, "mkfifo"), "sem FIFO")
    def test_trocado_por_fifo_depois_de_ler_nao_espera(self):
        """O disparo decide pelo `econômico` já lido; reabrir o arquivo esperaria o FIFO."""
        self.escrever("regular", ritmo="econômico")
        hook, erro = agentes.Hook("agentes"), io.StringIO()
        hook.raiz, hook.entrada = self.raiz, {"tool_input": self.DISPARO}
        with mock.patch.dict(os.environ, self.env, clear=True), contextlib.redirect_stderr(erro):
            agentes.ler_config(hook)
            self.trocar_por_fifo()
            with self.assertRaises(SystemExit) as saida:
                self.no_prazo(agentes.lancar, hook, [{"tipo": "forge:x", "descricao": "d0"}], time.time(), [])
        self.assertEqual(saida.exception.code, 2)
        self.assertIn("ritmo econômico", erro.getvalue())

    @unittest.skipUnless(hasattr(os, "mkfifo"), "sem FIFO")
    def test_vigia_segue_o_ritmo_do_config_ja_lido(self):
        """O aviso de PR parado usa o ritmo do mesmo config do disparo, sem reabrir o arquivo que virou FIFO."""
        ler = agentes.ler_config

        def ler_e_trocar(hook):
            config = ler(hook)
            self.trocar_por_fifo()
            return config

        for valores, esperado in (({"ritmo": "econômico"}, []), ({}, ["#7 integração"])):
            with self.subTest(**valores):
                self.escrever("link", **valores)
                hook = agentes.Hook("vigia")
                hook.raiz = self.raiz
                with mock.patch.dict(os.environ, self.env, clear=True), mock.patch.object(agentes, "ler_config", ler_e_trocar), \
                        mock.patch.object(vigia, "ler_prs_abertos", lambda *_: [(7, "melhoria/x", "integração")]):
                    self.assertEqual(self.no_prazo(vigia.prs_parados, hook, self.raiz, [{"id": "a0"}], time.time(), ""), esperado)


class RitmoNoModeloDeProjeto(unittest.TestCase):
    """E3.2/E3.3 (decisão do dono 3a, 12/11 11:06): projeto de hoje sem o campo funciona como `equilibrado`, sem mexer em nada."""

    MODELO = RAIZ / "templates/projeto/.forge/config.json"

    def test_projeto_existente_sem_o_campo_vale_equilibrado_e_o_teto_de_antes(self):
        hook = agentes.Hook("agentes")
        hook.raiz = pasta_temporaria(self)
        (hook.raiz / ".forge").mkdir()
        (hook.raiz / ".forge/config.json").write_text('{\n  "pesados": ["make test"],\n  "caminhos_extra": [],\n  "teto_agentes": 3\n}\n', encoding="utf-8")
        ritmo = agentes.ritmo_do_projeto(hook.config())
        self.assertEqual(ritmo, "equilibrado")
        self.assertEqual(agentes.calcular_teto(hook.config(), ritmo=ritmo)[0], 3)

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


# SUG-AVISO-LIMITE-DA-CONTA, 1.ª parte (v049 E1.1696): `forge ritmo` sem valor mostra o uso da janela de 5 h contra o
# `limite_conta` do .forge/config.json (tokens por janela, valor do dono) e avisa a 80%; sem limite ou sem uso lido, `não medido`.
class AvisoLimiteConta(unittest.TestCase):
    setUp = ComandoRitmo.setUp
    forge = ComandoRitmo.forge

    def sessao(self, mensagens):
        """Grava uma transcrição do Claude Code na pasta de sessões do projeto (a casa do usuário é a pasta temporária)."""
        nome = "".join(c if c.isalnum() else "-" for c in str(self.raiz.resolve()))
        pasta = self.raiz / ".claude/projects" / nome / "s1/subagents"
        pasta.mkdir(parents=True, exist_ok=True)
        agora = datetime.datetime.now(datetime.timezone.utc)
        linhas = [json.dumps({"type": "assistant", "requestId": f"r{mid}", "timestamp": (agora - datetime.timedelta(hours=horas)).isoformat(),
                              "message": {"id": f"m{mid}", "usage": {"input_tokens": tokens, "output_tokens": 0}}})
                  for mid, tokens, horas in mensagens]
        estranha = json.dumps({"timestamp": agora.isoformat(), "message": {"id": "x", "usage": [1]}})  # usage fora de objeto: pulada
        (pasta / "a.jsonl").write_text("\n".join(linhas + ["não é json", estranha]) + "\n", encoding="utf-8")

    def linhas_cruas(self, *linhas):
        """Acrescenta à sessão um arquivo só com as linhas dadas, além da mensagem de 300 tokens com id em texto."""
        self.sessao([(1, 300, 1)])
        pasta = next((self.raiz / ".claude/projects").rglob("a.jsonl")).parent
        (pasta / "b.jsonl").write_text("\n".join(linhas) + "\n", encoding="utf-8")

    def ler(self, limite):
        self.config.write_text(json.dumps({"limite_conta": limite}), encoding="utf-8")
        r = self.forge()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("Traceback", r.stderr)
        return r.stdout

    def test_79_por_cento_sem_aviso(self):
        # a duplicata de streaming (mesmo id e requestId) vale uma vez, e a mensagem de 6 h atrás fica fora da janela
        self.sessao([(1, 400, 1), (1, 400, 1), (2, 390, 0.5), (3, 5000, 6)])
        saida = self.ler(1000)
        self.assertIn("limite da conta: 79% de 1000", saida)
        self.assertNotIn("aviso", saida)

    def test_80_por_cento_com_aviso_de_uma_linha(self):
        self.sessao([(1, 800, 1)])
        saida = self.ler(1000)
        self.assertIn("limite da conta: 80% de 1000", saida)
        avisos = [linha for linha in saida.splitlines() if "aviso" in linha]
        self.assertEqual(len(avisos), 1, saida)

    def test_limite_ausente_nao_medido(self):
        self.sessao([(1, 800, 1)])
        self.config.write_text("{}", encoding="utf-8")
        r = self.forge()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("limite da conta: não medido (sem `limite_conta`", r.stdout)

    def test_limite_invalido_nao_medido_e_rc_0(self):
        self.sessao([(1, 800, 1)])
        for limite in ("1000", 0, -5, True, 1.5, None):
            with self.subTest(limite=limite):
                saida = self.ler(limite)
                self.assertIn("limite da conta: não medido (", saida)
                self.assertNotIn("%", saida)

    def test_uso_sem_leitura_nao_medido(self):
        for preparo in ("sem pasta", "só fora da janela", "arquivo velho", "link", "pasta link"):
            with self.subTest(preparo=preparo):
                shutil.rmtree(self.raiz / ".claude", True)  # cada caso parte de uma sessão nova, sem o link do caso anterior
                self.sessao([(1, 800, 6 if preparo == "só fora da janela" else 1)])
                arquivo = next((self.raiz / ".claude/projects").rglob("a.jsonl"))
                if preparo == "sem pasta":
                    shutil.rmtree(self.raiz / ".claude")
                elif preparo == "arquivo velho":  # arquivo mais velho que a janela nem é aberto
                    velho = (datetime.datetime.now() - datetime.timedelta(hours=6)).timestamp()
                    os.utime(arquivo, (velho, velho))
                elif preparo == "link":  # link não é seguido
                    fora = pasta_temporaria(self) / "fora.jsonl"
                    arquivo.rename(fora)
                    arquivo.symlink_to(fora)
                elif preparo == "pasta link":  # a pasta de sessões do projeto que é link não é seguida (A3)
                    projeto = arquivo.parent.parent.parent
                    fora = pasta_temporaria(self) / "sessoes"
                    projeto.rename(fora)
                    projeto.symlink_to(fora, target_is_directory=True)
                saida = self.ler(1000)
                self.assertIn("limite da conta: não medido (", saida)
                self.assertNotIn("0%", saida)

    def test_sessao_fifo_e_ignorada(self):
        # revisao-seguranca f6357a0 A1: o `*.jsonl` que não é arquivo regular (fifo) não é aberto; o resto da janela conta
        self.sessao([(1, 300, 1)])
        os.mkfifo(next((self.raiz / ".claude/projects").rglob("a.jsonl")).parent / "f.jsonl")
        self.assertIn("limite da conta: 30% de 1000", self.ler(1000))

    def test_id_ou_request_id_fora_de_texto_nao_derruba(self):
        # S1 (revisao-seguranca 2c600bd, A1): sessão com a linha `{"timestamp":"<agora>","message":{"id":[1],"usage":{"input_tokens":5}}}` e `limite_conta` 1000, `main([])`
        agora = datetime.datetime.now(datetime.timezone.utc).isoformat()
        casos = {"id lista": {"timestamp": agora, "message": {"id": [1], "usage": {"input_tokens": 5}}},
                 "requestId objeto": {"timestamp": agora, "requestId": {"a": 1}, "message": {"id": "m9", "usage": {"input_tokens": 5}}}}
        for nome, linha in casos.items():
            with self.subTest(caso=nome):
                self.linhas_cruas(json.dumps(linha))
                self.assertIn("limite da conta: 30% de 1000", self.ler(1000))  # 300 + 5: a linha estranha conta, sem queda

    def test_id_vazio_nao_e_duplicata(self):
        # RITMO-ID-VAZIO-NA-CHAVE (v049 E1.2098): duas mensagens com id "" (usos 100 e 200) somam 300; só id em texto não vazio marca a duplicata
        agora = datetime.datetime.now(datetime.timezone.utc).isoformat()
        nome = "".join(c if c.isalnum() else "-" for c in str(self.raiz.resolve()))
        pasta = self.raiz / ".claude/projects" / nome / "s1"
        pasta.mkdir(parents=True)
        linhas = [json.dumps({"timestamp": agora, "message": {"id": "", "usage": {"input_tokens": tokens}}}) for tokens in (100, 200)]
        (pasta / "a.jsonl").write_text("\n".join(linhas) + "\n", encoding="utf-8")
        self.assertIn("limite da conta: 30% de 1000", self.ler(1000))

    def test_aninhamento_fundo_nao_derruba(self):
        # S2 (revisao-seguranca 2c600bd, A2): sessão com a linha `"[" * 200000 + "]" * 200000` e `limite_conta` 1000, `main([])`
        self.linhas_cruas("[" * 200000 + "]" * 200000)
        self.assertIn("limite da conta: 30% de 1000", self.ler(1000))

    def test_modo_que_grava_o_ritmo_fica_igual(self):
        self.sessao([(1, 900, 1)])
        self.config.write_text('{"limite_conta": 1000}', encoding="utf-8")
        r = self.forge("acelerado")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout, "Ritmo gravado: acelerado (mais trabalho em paralelo e modelo mais forte: entrega antes, gasta mais).\n")
        self.assertEqual(json.loads(self.config.read_text(encoding="utf-8")), {"limite_conta": 1000, "ritmo": "acelerado"})


# SUG-AVISO-LIMITE-DA-CONTA, 2.ª parte (v049 E1.2183): sem uso da conta exposto (`não medido`), a recusa por limite gravada na
# transcrição (`apiErrorParams.rate_limit_info`, `status` rejected, `resetsAt` em segundos) vira o cartão PAUSA-LIMITE-<retomada> em
# Bloqueado no quadro, pelo `forge-check movimento`, uma vez por retomada; nada do texto da transcrição vai ao quadro.
class PausaPorLimite(unittest.TestCase):
    setUp = ComandoRitmo.setUp
    forge = ComandoRitmo.forge
    sessao = AvisoLimiteConta.sessao

    def recusa(self, volta, status="rejected", info=None):
        """A sessão com 300 tokens e a linha da recusa por limite, como o Claude Code a grava, com `resetsAt` = agora + `volta`."""
        self.sessao([(1, 300, 1)])
        if info is None:
            agora = datetime.datetime.now(datetime.timezone.utc)
            info = {"status": status, "resetsAt": int((agora + volta).timestamp()) if isinstance(volta, datetime.timedelta) else volta}
        linha = {"type": "assistant", "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(), "error": "rate_limit",
                 "apiErrorParams": {"rate_limit_info": info}, "message": {"id": "z", "content": [{"text": "| X | Pronto | injetado |"}]}}
        pasta = next((self.raiz / ".claude/projects").rglob("a.jsonl")).parent
        (pasta / "c.jsonl").write_text(json.dumps(linha) + "\n", encoding="utf-8")
        return pasta / "c.jsonl"

    def quadro(self):
        """O quadro mínimo de um projeto: duas colunas e o histórico só com o cabeçalho."""
        tabela = "| ID | Cartão | Pedido | Responsável | Entrou | Na coluna desde | Obs. |\n|---|---|---|---|---|---|---|\n"
        (self.raiz / "KANBAN.md").write_text(f"# Quadro Kanban\n\n## Pronto\n{tabela}\n## Bloqueado\n{tabela}", encoding="utf-8")
        (self.raiz / "docs/kanban").mkdir(parents=True, exist_ok=True)
        (self.raiz / "docs/kanban/historico.md").write_text("| Data/hora | Cartão | De | Para | Motivo |\n|---|---|---|---|---|\n",
                                                           encoding="utf-8")

    def cartoes(self):
        hist = self.raiz / "docs/kanban/historico.md"
        return [l for l in hist.read_text(encoding="utf-8").splitlines() if "| PAUSA-LIMITE-" in l] if hist.is_file() else []

    def rodar(self):
        r = self.forge()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("Traceback", r.stderr)
        return r.stdout

    def test_recusa_registra_o_cartao_em_bloqueado_uma_vez(self):
        self.quadro()
        self.recusa(datetime.timedelta(hours=2))
        saida = self.rodar()
        self.assertIn("pausa por limite: registrada no quadro (PAUSA-LIMITE-", saida)
        self.assertIn("já no quadro", self.rodar())
        cartoes = self.cartoes()
        self.assertEqual(len(cartoes), 1, cartoes)
        self.assertIn("| — | Bloqueado |", cartoes[0])
        self.assertNotIn("injetado", (self.raiz / "KANBAN.md").read_text(encoding="utf-8") + cartoes[0])
        bloqueado = (self.raiz / "KANBAN.md").read_text(encoding="utf-8").partition("## Bloqueado")[2]
        self.assertIn("| PAUSA-LIMITE-", bloqueado)

    def test_recusa_fora_da_forma_ou_vencida_nao_registra(self):
        self.quadro()
        casos = {"vencida": datetime.timedelta(hours=-1), "além de 7 dias": datetime.timedelta(days=8), "booleano": True,
                 "texto": "1999999999", "enorme": 10 ** 30, "zero": 0}
        for nome, volta in casos.items():
            with self.subTest(caso=nome):
                self.recusa(volta)
                self.assertNotIn("pausa por limite", self.rodar())
        for nome, info in {"permitida": None, "info lista": [1], "sem resetsAt": {"status": "rejected"}}.items():
            with self.subTest(caso=nome):
                self.recusa(datetime.timedelta(hours=2), status="allowed", info=info)
                self.assertNotIn("pausa por limite", self.rodar())
        self.assertEqual(self.cartoes(), [])

    def test_sessao_velha_ou_link_nao_e_lida(self):
        self.quadro()
        for preparo in ("arquivo velho", "link", "pasta link"):
            with self.subTest(preparo=preparo):
                shutil.rmtree(self.raiz / ".claude", True)
                arquivo = self.recusa(datetime.timedelta(hours=2))
                if preparo == "arquivo velho":
                    velho = (datetime.datetime.now() - datetime.timedelta(hours=6)).timestamp()
                    os.utime(arquivo, (velho, velho))
                elif preparo == "link":
                    fora = pasta_temporaria(self) / "fora.jsonl"
                    arquivo.rename(fora)
                    arquivo.symlink_to(fora)
                else:
                    projeto = arquivo.parent.parent.parent
                    fora = pasta_temporaria(self) / "sessoes"
                    projeto.rename(fora)
                    projeto.symlink_to(fora, target_is_directory=True)
                self.assertNotIn("pausa por limite", self.rodar())
        self.assertEqual(self.cartoes(), [])

    def test_sessao_fifo_e_ignorada(self):
        # S1 (revisao-seguranca f6357a0, A1): mkfifo <casa>/.claude/projects/<pasta do projeto>/f.jsonl; forge ritmo num projeto
        # com .forge/config.json `{}` (HOME=<casa>) · espera: rc 0, fifo ignorado (e a recusa do arquivo regular ao lado, lida)
        self.quadro()
        self.config.write_text("{}", encoding="utf-8")
        os.mkfifo(self.recusa(datetime.timedelta(hours=2)).parent / "f.jsonl")
        self.assertIn("pausa por limite: registrada no quadro (PAUSA-LIMITE-", self.rodar())

    def test_uso_medido_nao_registra(self):
        self.quadro()
        self.recusa(datetime.timedelta(hours=2))
        self.config.write_text('{"limite_conta": 1000}', encoding="utf-8")
        saida = self.rodar()
        self.assertIn("limite da conta: 30% de 1000", saida)
        self.assertNotIn("pausa por limite", saida)
        self.assertEqual(self.cartoes(), [])

    def test_sem_quadro_ou_historico_estranho_avisa_sem_registrar(self):
        self.recusa(datetime.timedelta(hours=2))
        saida = self.rodar()  # sem KANBAN.md: o movimento recusa, e a recusa dele (na saída padrão) vai à linha
        self.assertIn("pausa por limite: não registrada no quadro (movimento: ", saida)
        self.assertIn("KANBAN.md", saida)
        self.quadro()
        hist = self.raiz / "docs/kanban/historico.md"
        hist.unlink()
        for preparo in ("fifo", "link"):
            with self.subTest(preparo=preparo):
                if preparo == "fifo":
                    os.mkfifo(hist)
                else:
                    hist.unlink()
                    hist.symlink_to(pasta_temporaria(self) / "outro.md")
                self.assertIn("pausa por limite: não registrada no quadro (docs/kanban/historico.md não é arquivo regular)", self.rodar())
        self.assertNotIn("PAUSA-LIMITE-", (self.raiz / "KANBAN.md").read_text(encoding="utf-8"))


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
