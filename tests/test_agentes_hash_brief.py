"""AGT-2 (R-BRIEF): a mensagem ao `forge:conferente` confere o hash do arquivo do brief, não só a forma do cabeçalho.
Módulo à parte do AGT-1 (cada commit se reverte sozinho): os apoios de execução do hook são repetidos aqui."""
import hashlib
import json
import os
import resource
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_manutencao  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401  (guarda do .git/config comum)

HOOKS = Path(__file__).resolve().parent.parent / "hooks"
PRAZO_GIT = "120"  # o git dos hooks tem 5 s em produção; com a suíte em paralelo a máquina carregada passaria disso
LANCADOR = ("import runpy, sys; sys.path.insert(0, sys.argv[1]); import _comum; "
            "_comum.forge_check().GIT_TIMEOUT_S = int(sys.argv[3]); "
            "sys.argv = [sys.argv[2]]; runpy.run_path(sys.argv[0], run_name='__main__')")
TETO = 256 * 1024


class Apoio(unittest.TestCase):
    def setUp(self):
        self.projeto = Path(tempfile.mkdtemp(prefix="forge-agt2-")).resolve()
        self.addCleanup(shutil.rmtree, self.projeto, True)
        self.home = self.projeto / "home"
        env = sem_manutencao(dict(os.environ, HOME=str(self.projeto)))
        subprocess.run(["git", "init", "-q"], cwd=self.projeto, check=True, env=env)
        (self.projeto / ".forge").mkdir()
        (self.projeto / ".forge" / "versao").write_text("0.0.0\n", encoding="utf-8")
        proc = self.projeto / "proc"
        proc.mkdir()
        (proc / "loadavg").write_text("0.1 0.1 0.1\n", encoding="utf-8")
        (proc / "meminfo").write_text(f"MemTotal: {16 * 1024 * 1024} kB\nMemFree: 1 kB\nMemAvailable: {8 * 1024 * 1024} kB\n",
                                      encoding="utf-8")
        self.proc = proc
        self.conteudo = b"# brief\ncorpo do brief\n"
        self.arquivo = self.gravar("docs/briefs/p-x-1.md", self.conteudo)

    def gravar(self, relativo, conteudo, base=None):
        caminho = (base or self.projeto) / relativo
        caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho.write_bytes(conteudo)
        return caminho

    def mensagem(self, arquivo="docs/briefs/p-x-1.md", sha=None, modo="modo: brief", extra_no_cabecalho=(), corpo="corpo"):
        sha = hashlib.sha256(self.conteudo).hexdigest() if sha is None else sha
        linhas = [modo, "Pedido: docs/pedidos/p.md   Agente destino: forge:x   Etapa: -", f"Arquivo: {arquivo}",
                  f"Brief-sha256: {sha}   Bytes: {len(self.conteudo)}", *extra_no_cabecalho]
        return "\n".join(linhas) + f"\n<<<BRIEF\n{corpo}\nBRIEF>>>\n"

    def lancar(self, prompt, tipo="forge:conferente", home=None, evento=None):
        self.chamadas = getattr(self, "chamadas", 0) + 1  # descrição única: a mesma duas vezes seria o duplicado do R-TETO
        entrada = {"hook_event_name": "PreToolUse", "tool_name": "Agent", "session_id": "s", "cwd": str(self.projeto),
                   "tool_input": {"subagent_type": tipo, "description": f"d{self.chamadas}", "prompt": prompt}, **(evento or {})}
        env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "FORGE_")) and k != "CLAUDE_PROJECT_DIR"}
        env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, FORGE_PROC=str(self.proc), FORGE_NPROC="8",
                   HOME=str(home or self.home))
        return subprocess.run([sys.executable, "-c", LANCADOR, str(HOOKS), str(HOOKS / "agentes.py"), PRAZO_GIT],
                              input=json.dumps(entrada), cwd=self.projeto, env=sem_manutencao(env), capture_output=True,
                              text=True, timeout=120)

    def recusado(self, prompt, trecho="R-BRIEF"):
        r = self.lancar(prompt)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn(trecho, r.stderr)
        self.assertIn("forge-check brief mensagem", r.stderr)
        return r

    def aceito(self, prompt, **kw):
        r = self.lancar(prompt, **kw)
        self.assertEqual(r.returncode, 0, r.stderr)


class HashDoBrief(Apoio):
    # O caminho feliz e o hash ---------------------------------------------------------------
    def test_hash_do_arquivo_passa_relativo_e_absoluto(self):
        self.aceito(self.mensagem())
        self.aceito(self.mensagem(arquivo=str(self.arquivo)))

    def test_hash_diferente_do_arquivo_bloqueia(self):
        r = self.recusado(self.mensagem(sha="a" * 64))
        self.assertIn("hash do brief não bate", r.stderr)

    def test_brief_editado_depois_de_gerar_a_mensagem_bloqueia(self):
        mensagem = self.mensagem()
        self.arquivo.write_bytes(self.conteudo + b"linha nova\n")
        self.recusado(mensagem)

    def curta(self, **kw):
        """TEMPO-B1: a mensagem sem o bloco do texto (cabeçalho, caminho e hash)."""
        return self.mensagem(**kw).split("<<<BRIEF")[0]

    def test_mensagem_curta_com_hash_certo_libera_nos_dois_modos(self):
        self.aceito(self.curta())
        self.aceito(self.curta(modo="modo: entrega"))

    def test_mensagem_curta_recusa_hash_errado_arquivo_ausente_fora_de_briefs_e_sem_modo(self):
        self.gravar("docs/fora.md", self.conteudo)
        for nome, prompt in (("hash errado", self.curta(sha="a" * 64)),
                             ("arquivo ausente", self.curta(arquivo="docs/briefs/nao-existe.md")),
                             ("fora de docs/briefs", self.curta(arquivo="docs/fora.md")),
                             ("sem modo", self.curta(modo="Pedido: x"))):
            with self.subTest(nome):
                self.recusado(prompt)

    def test_mensagem_de_entrega_tambem_confere_o_hash(self):
        self.aceito(self.mensagem(modo="modo: entrega"))
        self.recusado(self.mensagem(modo="modo: entrega", sha="b" * 64))

    def test_outro_agente_nao_e_conferido(self):
        """O hash da mensagem é só do conferente; desde a 0.43.1 (P1) o especialista do Forge é barrado pelo selo, que
        tests/test_selo_e_entrega.py cobre: o tipo só de leitura (D2 da 0.44.0) segue sem conferência."""
        self.aceito(self.mensagem(sha="a" * 64), tipo="Explore")
        r = self.lancar(self.mensagem(sha="a" * 64), tipo="forge:tech-lead")
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("forge-check brief selar", r.stderr)

    # Caminho -----------------------------------------------------------------------------
    def test_arquivo_inexistente_bloqueia(self):
        self.recusado(self.mensagem(arquivo="docs/briefs/nao-existe.md"))

    def test_atalho_de_docs_briefs_para_fora_bloqueia(self):
        fora = self.gravar("segredo.txt", self.conteudo)
        (self.projeto / "docs" / "briefs" / "atalho.md").symlink_to(fora)
        self.recusado(self.mensagem(arquivo="docs/briefs/atalho.md"))

    def test_travessia_com_ponto_ponto_bloqueia(self):
        self.gravar("docs/pedidos/p.md", self.conteudo)
        self.recusado(self.mensagem(arquivo="docs/briefs/../pedidos/p.md"))

    def test_dispositivo_por_atalho_bloqueia(self):
        (self.projeto / "docs" / "briefs" / "dev.md").symlink_to("/dev/null")
        self.recusado(self.mensagem(arquivo="docs/briefs/dev.md", sha=hashlib.sha256(b"").hexdigest()))

    def test_arquivo_de_nome_com_espaco_passa(self):
        caminho = self.gravar("docs/briefs/meu brief.md", self.conteudo)
        self.aceito(self.mensagem(arquivo=str(caminho)))

    def test_raiz_de_brief_do_forge_contrib_vale(self):
        caminho = self.gravar(".forge-contrib/docs/briefs/q-y-1.md", self.conteudo, base=self.home)
        self.aceito(self.mensagem(arquivo=str(caminho)))
        self.recusado(self.mensagem(arquivo=str(caminho), sha="c" * 64))

    def test_docs_briefs_de_outra_pasta_nao_vale(self):
        fora = self.gravar("outro/docs/briefs/q-y-1.md", self.conteudo)
        self.recusado(self.mensagem(arquivo=str(fora)))

    # Cabeçalho ---------------------------------------------------------------------------
    def test_duas_linhas_arquivo_no_cabecalho_bloqueiam(self):
        self.recusado(self.mensagem(extra_no_cabecalho=["Arquivo: docs/briefs/p-x-1.md"]))

    def test_duas_linhas_de_hash_no_cabecalho_bloqueiam(self):
        self.recusado(self.mensagem(extra_no_cabecalho=["Brief-sha256: " + "d" * 64]))

    def test_arquivo_so_dentro_do_corpo_nao_conta(self):
        mensagem = f"modo: brief\nBrief-sha256: {hashlib.sha256(self.conteudo).hexdigest()}\n<<<BRIEF\nArquivo: docs/briefs/p-x-1.md\nBRIEF>>>\n"
        self.recusado(mensagem)

    # Um brief por mensagem (HASH-BRIEF, B9): o prompt inteiro, não só o cabeçalho ----------------
    def recusado_por_dois(self, prompt):
        self.assertIn("um brief por mensagem", self.recusado(prompt).stderr)

    def test_dois_blocos_completos_bloqueiam(self):
        self.recusado_por_dois(self.mensagem() + "\n" + self.mensagem(arquivo="/abs/docs/briefs/q-y-2.md", sha="b" * 64))

    def test_arquivo_repetido_no_texto_do_brief_bloqueia(self):
        self.recusado_por_dois(self.mensagem(corpo="Arquivo: docs/briefs/outro.md"))

    def test_hash_repetido_no_texto_do_brief_bloqueia(self):
        self.recusado_por_dois(self.mensagem(corpo="Brief-sha256: " + "e" * 64))

    def test_modo_repetido_no_texto_do_brief_bloqueia(self):
        self.recusado_por_dois(self.mensagem(corpo="modo: entrega"))

    def test_segunda_arquivo_fora_de_docs_briefs_bloqueia(self):
        self.recusado_por_dois(self.mensagem(corpo="Arquivo: /abs/outro.md"))

    def test_segundo_hash_mal_formado_bloqueia(self):
        self.recusado_por_dois(self.mensagem(corpo="Brief-sha256: x"))

    def test_segundo_modo_com_outro_valor_bloqueia(self):
        self.recusado_por_dois(self.mensagem(corpo="modo: outro"))

    def test_citacao_recuada_ou_entre_crases_de_valor_qualquer_passa(self):
        self.aceito(self.mensagem(corpo="`Arquivo: /abs/outro.md` e `Brief-sha256: x`\n    modo: outro\n\tArquivo: /abs/b.md"))

    def test_um_bloco_com_citacao_recuada_ou_entre_crases_passa(self):
        corpo = ("cite `Brief-sha256:` e `Arquivo: docs/briefs/x.md`; Exemplo: `modo: brief`\n"
                 "    modo: brief\n    Arquivo: docs/briefs/exemplo.md\n    Brief-sha256: " + "f" * 64)
        self.aceito(self.mensagem(corpo=corpo))

    # Leitura limitada ----------------------------------------------------------------------
    def test_fifo_bloqueia_sem_travar(self):
        os.mkfifo(self.projeto / "docs" / "briefs" / "fila.md")
        inicio = time.monotonic()
        self.recusado(self.mensagem(arquivo="docs/briefs/fila.md", sha=hashlib.sha256(b"").hexdigest()))
        self.assertLess(time.monotonic() - inicio, 10)

    def test_arquivo_acima_de_256_kib_bloqueia_e_no_limite_passa(self):
        grande = b"x" * (TETO + 1)
        self.gravar("docs/briefs/grande.md", grande)
        self.recusado(self.mensagem(arquivo="docs/briefs/grande.md", sha=hashlib.sha256(grande).hexdigest()))
        limite = b"y" * TETO
        self.gravar("docs/briefs/limite.md", limite)
        self.aceito(self.mensagem(arquivo="docs/briefs/limite.md", sha=hashlib.sha256(limite).hexdigest()))


class BranchesDaReserva(Apoio):
    """AG-1a (E10, adendo E1.3): a reserva grava as `Branch:` do cabeçalho dos briefs citados; só registro, sem recusa."""

    def brief(self, nome, branch, corpo="", base=None):
        return self.gravar(f"docs/briefs/{nome}.md", f"Agente destino: forge:x\nBranch: {branch}   Base: develop\n\n## Objetivo\n{corpo}\n"
                           .encode(), base=base)

    def reserva(self, prompt, tipo="Explore", agentes=()):  # tipo só de leitura: o selo (0.43.1, D2 da 0.44.0) é de test_selo_e_entrega
        estado = self.projeto / ".forge" / "run" / "agentes.json"
        estado.parent.mkdir(parents=True, exist_ok=True)
        estado.write_text(json.dumps({"agentes": list(agentes)}), encoding="utf-8")
        r = self.lancar(prompt, tipo=tipo)
        self.assertEqual(r.returncode, 0, r.stderr)
        gravados = json.loads(estado.read_text(encoding="utf-8"))["agentes"]
        self.assertEqual(len(gravados), len(agentes) + 1, "a reserva não foi gravada")
        return r, gravados[-1].get("branches")

    def test_g3_erro_na_leitura_nao_pula_o_teto_e_grava_a_reserva_vazia(self):
        (self.projeto / ".forge" / "config.json").write_text('{"teto_agentes": 10}', encoding="utf-8")
        self.brief("b", "melhoria/a")
        prompt = f"leia docs/briefs/{'n' * 300}.md e docs/briefs/b.md"  # ENAMETOOLONG: o OSError real do os.lstat
        outros = [{"id": f"a{i}", "tipo": "t", "descricao": f"o{i}", "desde": time.time()} for i in range(10)]
        estado = self.projeto / ".forge" / "run" / "agentes.json"
        estado.parent.mkdir(parents=True, exist_ok=True)
        estado.write_text(json.dumps({"agentes": outros}), encoding="utf-8")
        r = self.lancar(prompt, tipo="Explore")
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("R-TETO", r.stderr)
        self.assertEqual(self.reserva(prompt, agentes=outros[:9])[1], [])

    LONGO = ("docs/briefs/" * 5000)[:60000]  # A1 da segurança g2: um token de 60 mil sem branco; sem o corte, passa de 10 s

    def reserva_cronometrada(self, prompt):
        cpu = resource.getrusage(resource.RUSAGE_CHILDREN)
        r, branches = self.reserva(prompt)
        depois = resource.getrusage(resource.RUSAGE_CHILDREN)
        self.assertLess(depois.ru_utime + depois.ru_stime - cpu.ru_utime - cpu.ru_stime, 2, "a busca de brief passou de 2 s de CPU")
        return branches

    def test_token_de_60_mil_sem_branco_grava_a_reserva_em_menos_de_2_s(self):
        self.assertEqual(self.reserva_cronometrada(self.LONGO), [])

    def test_brief_ao_lado_do_token_longo_continua_contado(self):
        self.brief("a", "melhoria/a")
        self.assertEqual(self.reserva_cronometrada(f"{self.LONGO} docs/briefs/a.md\n{self.LONGO}"), ["melhoria/a"])

    def test_token_acima_do_limite_fica_fora_da_busca_e_no_limite_conta(self):
        self.brief("a", "melhoria/a")
        no_limite = "./" * 2040 + "docs/briefs/a.md"  # o mesmo brief, com o caminho alongado; sem relógio, que varia com a máquina
        self.assertEqual(len(no_limite), 4096)
        self.assertEqual(self.reserva(no_limite)[1], ["melhoria/a"])
        self.assertEqual(self.reserva("./" + no_limite)[1], [])

    def test_todos_os_briefs_contam_e_nenhuma_fica_fora(self):
        self.brief("n", "nenhuma")
        self.brief("a", "melhoria/a")
        self.assertEqual(self.reserva("docs/briefs/n.md e depois docs/briefs/a.md")[1], ["melhoria/a"])

    def test_caminho_com_til_e_lido(self):
        self.brief("t", "melhoria/t", base=self.home / ".forge-contrib")
        self.assertEqual(self.reserva("Arquivo: ~/.forge-contrib/docs/briefs/t.md")[1], ["melhoria/t"])

    def test_branch_so_no_corpo_nao_conta(self):
        self.gravar("docs/briefs/c.md", b"Agente destino: forge:x\n\n## Objetivo\nBranch: melhoria/corpo\n")
        self.assertEqual(self.reserva("docs/briefs/c.md")[1], [])

    def test_cinco_briefs_avisam_e_gravam_vazio(self):
        for i in range(5):
            self.brief(f"b{i}", f"melhoria/b{i}")
        r, branches = self.reserva(" ".join(f"docs/briefs/b{i}.md" for i in range(5)))
        self.assertEqual(branches, [])
        self.assertIn("aviso", r.stderr)
        self.assertEqual(self.reserva(" ".join(f"docs/briefs/b{i}.md" for i in range(4)))[1], [f"melhoria/b{i}" for i in range(4)])

    def test_brief_ausente_ou_fora_de_docs_briefs_e_pulado_sem_perder_os_outros(self):
        self.brief("a", "melhoria/a")
        self.gravar("docs/fora/docs-briefs.md", b"Branch: melhoria/fora\n")
        prompt = "docs/briefs/sumiu.md docs/briefs/../fora/docs-briefs.md docs/briefs/a.md"
        self.assertEqual(self.reserva(prompt)[1], ["melhoria/a"])

    def test_conferente_e_prompt_sem_brief_gravam_vazio(self):
        self.brief("p-x-1", "melhoria/a")
        self.conteudo = self.arquivo.read_bytes()
        self.assertEqual(self.reserva(self.mensagem(), tipo="forge:conferente")[1], [])
        self.assertEqual(self.reserva("sem brief nenhum")[1], [])


class RecusaPorBranch(Apoio):
    """Z10 (0.43.2, AG-1b do adendo E1.3, R-TETO): uma delegação de escrita vigente por branch; a exceção vem só do arquivo do brief.
    Os tipos são só de leitura (`Explore`, `Plan`): o selo (0.43.1, D2 da 0.44.0) é de test_selo_e_entrega."""
    reserva = BranchesDaReserva.reserva

    def brief(self, nome, branch, corpo="", etapa=None):
        linha = f"Etapa: {etapa}\n" if etapa else ""
        return self.gravar(f"docs/briefs/{nome}.md", f"Agente destino: forge:x\nBranch: {branch}   Base: develop\n{linha}\n## Objetivo\n"
                                                     f"{corpo}\n".encode())

    def ocupada(self, branch, **registro):
        return {"id": "a1", "tipo": "forge:qa-engineer", "descricao": "o", "desde": time.time(), "branches": [branch], **registro}

    def estado(self, agentes):
        estado = self.projeto / ".forge" / "run" / "agentes.json"
        estado.parent.mkdir(parents=True, exist_ok=True)
        estado.write_text(json.dumps({"agentes": list(agentes)}), encoding="utf-8")
        return estado

    def barrado(self, prompt, agentes):
        estado = self.estado(agentes)
        r = self.lancar(prompt, tipo="Explore")
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("R-TETO", r.stderr)
        self.assertIn("SubagentStop", r.stderr)
        self.assertIn(str(estado), r.stderr)
        return r.stderr

    def test_duas_delegacoes_de_escrita_na_mesma_branch_a_segunda_bloqueia(self):
        self.brief("a", "melhoria/a", etapa="codigo")
        self.brief("b", "melhoria/a")
        self.assertEqual(self.lancar("docs/briefs/a.md", tipo="Explore").returncode, 0)
        r = self.lancar("docs/briefs/b.md", tipo="Plan")
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("R-TETO: melhoria/a ocupada por Explore (uma delegação de escrita por branch): espere o `SubagentStop`",
                      r.stderr)

    def test_parecer_nao_ocupa_nem_e_barrado(self):
        self.brief("c", "melhoria/a", etapa="codigo")
        for etapa in ("review", "seguranca", "qa"):
            self.brief(etapa, "melhoria/a", etapa=etapa)
        r, branches = self.reserva("docs/briefs/review.md", agentes=[self.ocupada("melhoria/a", escrita=["melhoria/a"])])
        self.assertEqual(branches, ["melhoria/a"])
        estado = json.loads((self.projeto / ".forge" / "run" / "agentes.json").read_text(encoding="utf-8"))["agentes"]
        self.assertEqual(estado[-1]["escrita"], [])
        pareceres = [self.ocupada("melhoria/a", escrita=[]), self.ocupada("melhoria/a", id="a2", escrita=[])]
        self.assertEqual(self.reserva("docs/briefs/qa.md docs/briefs/seguranca.md", agentes=pareceres)[1], ["melhoria/a"])
        self.assertEqual(self.reserva("docs/briefs/c.md", agentes=pareceres)[1], ["melhoria/a"])

    def test_etapa_de_merge_e_brief_sem_etapa_sao_de_escrita(self):
        self.brief("m", "melhoria/a", etapa="merge-integracao")
        self.brief("s", "melhoria/a")
        for nome in ("m", "s"):
            self.barrado(f"docs/briefs/{nome}.md", [self.ocupada("melhoria/a", escrita=["melhoria/a"])])

    def test_registro_antigo_sem_escrita_ocupa_as_branches(self):
        self.brief("a", "melhoria/a", etapa="codigo")
        self.barrado("docs/briefs/a.md", [self.ocupada("melhoria/a")])

    def test_hora_da_expiracao_segue_o_prazo_do_registro(self):
        self.brief("a", "melhoria/a")
        desde = time.time()
        for registro, prazo in (({}, 2 * 3600), ({"id": None}, 300)):
            hora = time.strftime("%H:%M", time.localtime(desde + prazo))
            self.assertIn(f"expiração às {hora}", self.barrado("docs/briefs/a.md", [self.ocupada("melhoria/a", desde=desde, **registro)]))
        self.assertIn("expiração às ?", self.barrado("docs/briefs/a.md", [self.ocupada("melhoria/a", desde=1e300)]))

    def test_excecao_no_brief_com_motivo_de_dez_passa_e_de_nove_bloqueia(self):
        self.brief("dez", "melhoria/a", corpo="paralelo na mesma branch: 0123456789")
        self.brief("nove", "melhoria/a", corpo="paralelo na mesma branch: \u202e012345678\x07")
        self.assertEqual(self.reserva("docs/briefs/dez.md", agentes=[self.ocupada("melhoria/a")])[1], ["melhoria/a"])
        self.barrado("docs/briefs/nove.md", [self.ocupada("melhoria/a")])

    def test_excecao_escrita_no_prompt_e_nao_no_brief_bloqueia(self):
        self.brief("a", "melhoria/a")
        self.barrado("docs/briefs/a.md\nparalelo na mesma branch: pareceres do mesmo sha", [self.ocupada("melhoria/a")])

    def test_outra_branch_prefixo_nenhuma_e_registro_sem_lista_passam(self):
        self.brief("a", "melhoria/a")
        self.brief("n", "nenhuma")
        self.assertEqual(self.reserva("docs/briefs/a.md", agentes=[self.ocupada("melhoria/a-recusa")])[1], ["melhoria/a"])
        self.assertEqual(self.reserva("docs/briefs/n.md", agentes=[self.ocupada("nenhuma")])[1], [])
        self.assertEqual(self.reserva("docs/briefs/a.md", agentes=[self.ocupada("x", branches="melhoria/a")])[1], ["melhoria/a"])

    def test_conferente_e_brief_fora_de_docs_briefs_passam(self):
        self.brief("p-x-1", "melhoria/a")
        self.conteudo = self.arquivo.read_bytes()
        self.gravar("docs/fora/b.md", b"Branch: melhoria/a\n")
        self.assertEqual(self.reserva(self.mensagem(), tipo="forge:conferente", agentes=[self.ocupada("melhoria/a")])[1], [])
        self.assertEqual(self.reserva("docs/fora/b.md", agentes=[self.ocupada("melhoria/a")])[1], [])

    def test_depois_do_subagentstop_passa(self):
        self.brief("a", "melhoria/a")
        self.barrado("docs/briefs/a.md", [self.ocupada("melhoria/a")])
        self.assertEqual(self.lancar("", evento={"hook_event_name": "SubagentStop", "agent_id": "a1"}).returncode, 0)
        self.assertEqual(self.lancar("docs/briefs/a.md", tipo="Explore").returncode, 0)

    def test_nome_na_recusa_sai_sem_controle_e_cortado_em_80(self):
        nome = "melhoria/\u202ex\x1b[31m" + "y" * 100
        self.gravar("docs/briefs/c.md", f"Branch: {nome}\nlinha forjada\n\n## Objetivo\n".encode())
        self.estado([self.ocupada(nome)])
        r = self.lancar("docs/briefs/c.md", tipo="Explore")
        saida = r.stderr  # o corte em 80 vale antes do limite de 200 da mensagem do hook
        self.assertEqual(r.returncode, 2, saida)
        self.assertIn("R-TETO: melhoria/ x [31m" + "y" * 64 + " ocupada por", saida)
        self.assertNotIn("\u202e", saida)
        self.assertNotIn("\x1b", saida)
        self.assertNotIn("linha forjada", saida)


if __name__ == "__main__":
    unittest.main()
