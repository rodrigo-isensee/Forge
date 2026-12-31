"""v052 E900.907 (corte 1 do ARQUIVAR-REGISTRO-PEDIDO-GRANDE): quem procura prova no pedido lê também as partes arquivadas, conferidas.

Cada leitor, do `bin/forge-check` e de fora dele (E900.929), responde o mesmo antes e depois de as provas irem para a parte, muda de
resposta se elas somem e diz o motivo se a parte não confere. As recusas da parte e da referência (N1 a N5) são do
`bin/forge_check_provas.py`. Sem rede."""
import ast
import contextlib
import datetime
import hashlib
import importlib.machinery
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_agente_encerra as encerra  # noqa: E402  (os módulos, não as classes: a classe seria coletada de novo aqui)
import test_fechar_sha_conferido as fechar  # noqa: E402
import test_forge_fechar as auxiliares  # noqa: E402
import test_selo_e_entrega as base  # noqa: E402
from ambiente_git import sem_manutencao  # noqa: E402

COBRE = ("bin/forge_check_provas.py", "bin/forge-fechar", "bin/forge-placar", "bin/forge_governanca.py", "bin/forge_voltas.py", "hooks/agentes.py")
RAIZ, fc = base.RAIZ, base.fc
provas = fc.modulo_do_bin("forge_check_provas")
CABECA = "# Histórico arquivado do pedido\n\n## Histórico\n"
SELO = "- 2026-01-01 09:05: brief selado docs/briefs/exemplo-dev-1.md " + "a" * 64
CONFERIDA = "- 2026-01-01 09:20: entrega conferida " + "b" * 40
AMEACA, PARECER = "docs/security/ameacas/m.md", "docs/security/x.md"
# Quem abre o pedido direto e pode: não procura prova. Leitor novo que procure prova usa o `bin/forge_check_provas.py`, não entra aqui.
SEM_PROVA = {
    # leem decisão do dono, etapa ou `Depende de:`, que não saem do pedido
    "bin/forge-check:dependencias_do_pedido", "bin/forge-check:cmd_retro", "bin/forge-check:ler_registro", "bin/forge-check:cmd_decisoes",
    "bin/forge-check:decisoes_cobradas", "bin/forge-vigia:vigiar",
    # leem pergunta ao dono, `ERRO-JARVIS` ou a última linha: não são prova, mas somem daqui se quem move as levar para a parte (E900.958)
    "bin/forge_dono.py:cmd_resposta", "bin/forge_dono.py:cmd_abertas", "hooks/meta.py:espera_o_dono", "bin/forge-check:falhas_de_autorrelato",
    "bin/forge-status:linhas",
    "bin/forge_erros.py:erros_dos_pedidos",  # já lê a pasta arquivo/ por conta própria: pelas partes, contaria em dobro
    # escrevem no pedido, ou comparam o arquivo com o que vai ser escrito nele
    "bin/forge-adotar:registrar_pedido", "bin/forge-check:anotar_no_pedido", "bin/forge_check_provas.py:cmd_arquivar_historico",
    # citam a pasta dos pedidos e abrem outro arquivo
    "bin/forge-check:cmd_transcricao_custo", "bin/forge_patch.py:preparar", "bin/forge_voltas.py:cmd_voltas", "bin/forge_dono.py:cmd_fala",
}
PELAS_PARTES = {"expandir", "expandir_com_aviso", "com_as_partes", "ler_pedido", "ler_pedido_inteiro"}


def carregar(nome, rel):
    carregador = importlib.machinery.SourceFileLoader(nome, str(RAIZ / rel))
    modulo = importlib.util.module_from_spec(importlib.util.spec_from_loader(nome, carregador))
    carregador.exec_module(modulo)
    return modulo


def arquivar(pedido, da_linha):
    """Leva as linhas do arquivo `pedido`, da que começa por `da_linha` até o fim, para a parte 1; devolve (a parte, a referência)."""
    antes, meio, provas_ = pedido.read_text(encoding="utf-8").partition(da_linha)
    dados = (CABECA + meio + provas_).encode()
    parte = pedido.parent / "arquivo" / f"{pedido.stem}-historico-1.md"
    parte.parent.mkdir(exist_ok=True)
    parte.write_bytes(dados)
    ref = referencia(parte.name, dados, (meio + provas_).count("\n"))
    pedido.write_text(f"{antes}{ref}\n", encoding="utf-8")
    return parte, ref


def referencia(nome, dados, linhas, sha=None):
    return f"Provas arquivadas: docs/pedidos/arquivo/{nome} {sha or hashlib.sha256(dados).hexdigest()} ({linhas} linhas)"


class Leitor(unittest.TestCase):
    """O `expandir`: a troca da referência pelas linhas da parte e cada recusa."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="forge-provas-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.arquivo = self.tmp / "docs" / "pedidos" / "arquivo"
        self.arquivo.mkdir(parents=True)
        self.caminho = self.arquivo.parent / "exemplo.md"

    def parte(self, linhas=(SELO, CONFERIDA), nome="exemplo-historico-1.md"):
        """Grava a parte e devolve a referência dela."""
        dados = (CABECA + "".join(linha + "\n" for linha in linhas)).encode()
        (self.arquivo / nome).write_bytes(dados)
        return referencia(nome, dados, len(linhas))

    def pedido(self, *historico, antes=""):
        return f"# Pedido\n\n{antes}## Histórico\n" + "".join(linha + "\n" for linha in historico) + "\n## Depois\nfim\n"

    def expandir(self, texto):
        return provas.expandir(texto, self.caminho)

    def assert_recusa(self, texto, motivo):
        with self.assertRaises(provas.ParteInvalida) as erro:
            self.expandir(texto)
        self.assertIn(motivo, erro.exception.strerror)
        self.assertEqual(erro.exception.filename, str(self.caminho))  # N4: motivo e caminho, nunca None
        return erro.exception.strerror

    def test_troca_a_referencia_pelas_linhas_na_mesma_posicao(self):
        r1, r2 = self.parte(), self.parte(["- 2026-01-02 10:00: nota"], "exemplo-historico-2.md")
        self.assertEqual(self.expandir(self.pedido("- a", r1, "- b", r2, "- c")),
                         self.pedido("- a", SELO, CONFERIDA, "- b", "- 2026-01-02 10:00: nota", "- c"))

    def test_sem_referencia_nada_muda(self):
        for texto in ("", "sem fim de linha", self.pedido(SELO), "a\r\nb\u2028c\n", "Arquivo: docs/pedidos/arquivo/exemplo-historico-1.md (3 linhas)"):
            with self.subTest(texto=texto):
                self.assertEqual(self.expandir(texto), texto)

    def test_parte_sem_referencia_nao_conta(self):  # N12: a parte plantada não dá prova
        self.parte()
        self.assertEqual(self.expandir(self.pedido("- a")), self.pedido("- a"))

    def test_referencia_com_data_nao_vale(self):  # N1: a forma que a ferramenta antiga move ou aceita gravar
        texto = self.pedido("- 2026-01-03 10:00: " + self.parte())
        self.assertEqual(self.expandir(texto), texto)

    def test_arquivar_comum_nao_move_a_referencia(self):  # N1: o `arquivar-historico` de hoje deixa a referência no pedido
        ref = self.parte()
        self.caminho.write_text(self.pedido("- 2026-01-01 08:00: aberto", ref), encoding="utf-8")
        with mock.patch.object(fc, "RAIZES_DE_BRIEF", ()):
            linhas, rc = fc.cmd_arquivar_historico(self.tmp, "exemplo", "2026-12-31 23:59")
        self.assertEqual(rc, 0, linhas)
        self.assertIn(f"\n{ref}\n", self.caminho.read_text(encoding="utf-8"))
        self.assertIn(SELO, fc.ler_pedido_inteiro(self.caminho))

    def test_referencia_fora_da_forma(self):
        ref = self.parte()
        for ruim in (ref + " x", " " + ref, ref + "\r", ref.replace("(2 linhas)", ""), ref[:-20]):
            with self.subTest(ruim=ruim):
                self.assert_recusa(self.pedido(ruim), "fora da forma ou de outro pedido, na linha 4")

    def test_parte_de_outro_pedido_ou_nome_inexato(self):  # N2
        for nome in ("outro-historico-1.md", "exemplo-historico-0.md", "exemplo-historico-1.md.md", "x-exemplo-historico-1.md", "exemplo.md"):
            with self.subTest(nome=nome):
                self.assert_recusa(self.pedido(self.parte(nome=nome)), "de outro pedido")

    def test_parte_repetida(self):  # N2: pelo nome e pelo conteúdo com outro nome
        ref = self.parte()
        self.assert_recusa(self.pedido(ref, ref), "repetida, na linha 5")
        self.assert_recusa(self.pedido(ref, self.parte(nome="exemplo-historico-2.md")), "exemplo-historico-2.md repetida")
        self.assert_recusa(self.pedido(ref, self.parte([SELO])), "exemplo-historico-1.md: o sha256 não confere")  # a 1ª já não confere

    def test_referencia_fora_do_historico(self):  # N2: antes da seção, em outra seção e no `## Histórico` repetido
        ref = self.parte()
        self.assert_recusa(f"{ref}\n" + self.pedido("- a"), "fora do ## Histórico")
        self.assert_recusa(self.pedido("- a", antes=f"## Etapas\n{ref}\n\n"), "fora do ## Histórico")
        self.assert_recusa(self.pedido("- a") + f"## Histórico\n{ref}\n", "fora do ## Histórico")

    def test_um_nivel_so(self):  # N2: a referência ou a seção dentro da parte
        dentro = self.parte([CONFERIDA], "exemplo-historico-2.md")
        self.assert_recusa(self.pedido(self.parte([SELO, dentro])), "outra referência dentro")
        self.assert_recusa(self.pedido(self.parte([SELO, "## Etapas"])), "outra seção")

    def test_contagem_das_linhas(self):  # N2
        ref = self.parte()
        self.assert_recusa(self.pedido(ref.replace("(2 linhas)", "(3 linhas)")), "não tem as 3 linhas")
        sem_secao = SELO.encode()
        (self.arquivo / "exemplo-historico-1.md").write_bytes(sem_secao)
        self.assert_recusa(self.pedido(referencia("exemplo-historico-1.md", sem_secao, 1)), "não tem as 1 linhas")

    def test_parte_trocada_diz_o_sha256_esperado(self):  # N4
        ref = self.parte()
        (self.arquivo / "exemplo-historico-1.md").write_bytes(b"outra")
        motivo = self.assert_recusa(self.pedido(ref), "parte arquivada exemplo-historico-1.md: o sha256 não confere")
        self.assertIn(ref.split(" ")[3], motivo)

    def test_parte_fora_de_utf8(self):
        dados = CABECA.encode() + b"\xff\n"
        (self.arquivo / "exemplo-historico-1.md").write_bytes(dados)
        self.assert_recusa(self.pedido(referencia("exemplo-historico-1.md", dados, 1)), "exemplo-historico-1.md: 'utf-8'")

    def test_parte_link_fifo_ausente_ou_pasta_recusa(self):
        ref, parte = self.parte(), self.arquivo / "exemplo-historico-1.md"
        real = self.tmp / "real.md"
        parte.rename(real)
        self.assert_recusa(self.pedido(ref), f"exemplo-historico-1.md: {os.strerror(2)} (sha256 esperado")  # ausente
        parte.symlink_to(real)
        self.assert_recusa(self.pedido(ref), "exemplo-historico-1.md")
        parte.unlink()
        os.mkfifo(parte)
        self.assert_recusa(self.pedido(ref), "não é arquivo regular")  # sem escritor, não trava
        parte.unlink()
        parte.mkdir()
        self.assert_recusa(self.pedido(ref), "exemplo-historico-1.md")

    def test_pasta_arquivo_por_link_recusa(self):
        ref, fora = self.parte(), self.tmp / "fora"
        self.arquivo.rename(fora)
        self.arquivo.symlink_to(fora)
        self.assert_recusa(self.pedido(ref), "exemplo-historico-1.md")

    def test_parte_no_teto_e_acima(self):
        folga = provas.TETO_DA_PARTE - len((CABECA + "- \n").encode())
        self.assertIn("x" * folga, self.expandir(self.pedido(self.parte(["- " + "x" * folga]))))
        self.assert_recusa(self.pedido(self.parte(["- " + "x" * (folga + 1)])), f"passa de {provas.TETO_DA_PARTE} bytes")

    def test_soma_das_partes_no_teto(self):  # N5: o pedido mais as partes
        refs = [self.parte([f"- {n}" + "x" * 1000], f"exemplo-historico-{n}.md") for n in (1, 2)]
        texto = self.pedido(*refs)
        soma = len(texto.encode()) + sum(f.stat().st_size for f in self.arquivo.iterdir())
        with mock.patch.object(provas, "TETO_DO_TOTAL", soma):
            self.expandir(texto)
        with mock.patch.object(provas, "TETO_DO_TOTAL", soma - 1):
            self.assert_recusa(texto, f"passa de {soma - 1} bytes, na parte exemplo-historico-2.md")

    def test_tetos_iguais_aos_do_selo_e_do_hook(self):
        self.assertEqual(provas.TETO_DO_TOTAL, fc.TETO_DO_PEDIDO_NO_SELO)
        self.assertEqual(provas.CABECALHO.pattern, fc.CABECALHO_PEDIDO.pattern)


class CadaLeitor(base.Repositorio):
    """Os leitores do `bin/forge-check` num repositório com o selo do código, a conferida e o selo da segurança no Histórico."""

    def setUp(self):
        super().setUp()
        self.gravar("docs/pedidos/exemplo.md", base.PEDIDO.replace("## Histórico", "## Critério de pronto\n- C-1 sai X\n\n## Histórico"))
        self.brief(pq_extra="- PQ-5 (cmd): `true` · espera: rc=0 · cobre: C-1\n")
        self.assertEqual(self.selar()[0], 0)
        self.revisado = self.entregar()
        self.anotar(f"entrega conferida {self.revisado}")
        self.selar_seguranca("exemplo")
        self.gravar("docs/pedidos/release-1.0.0.md", "# Pedido\n\n## Histórico\n- 2026-01-01 09:00: aberto\n")
        self.selar_seguranca("release-1.0.0")
        self.gravar(PARECER, f"---\ntipo: revisao-seguranca\npedido: exemplo\nbranch: melhoria/x\ncommit: {self.revisado}\nparecer: aprovado\n---\n")
        self.gravar(AMEACA, "# ameaças\n")
        self.git("add", PARECER, AMEACA)
        self.head = self.commit("docs(security): parecer")
        self.enviar()
        self.gravar("docs/retomada.md", "nada\n")
        self.docs = self.tmp / "docs-guardados"

    def anotar(self, texto, pedido="exemplo"):
        arq = self.proj / "docs" / "pedidos" / f"{pedido}.md"
        arq.write_text(arq.read_text(encoding="utf-8") + f"- 2026-01-02 10:00: {texto}\n", encoding="utf-8")

    def selar_seguranca(self, pedido):
        arq = self.gravar(f"docs/briefs/{pedido}-security-engineer-1.md",
                          f"Agente destino: forge:security-engineer\nPedido: {pedido}\nBranch: melhoria/x   Base: develop\nEtapa: seguranca\n"
                          f"Revisar-sha: {self.revisado}\n\n## Entregar\n- arquivos: {PARECER}, {AMEACA}\n")
        self.anotar(f"brief selado docs/briefs/{arq.name} {hashlib.sha256(arq.read_bytes()).hexdigest()}", pedido)

    def arquivar(self, pedido="exemplo"):
        """Pela ferramenta (v052 E900.1417): todas as provas, também as de agora, vão para a parte. Devolve a referência que fica."""
        ate = (datetime.datetime.now() + datetime.timedelta(hours=1)).strftime("%Y-%m-%d %H:%M")
        with mock.patch.object(fc, "RAIZES_DE_BRIEF", ()), mock.patch.object(provas, "DIAS_NO_PEDIDO", -1):
            linhas, rc = fc.cmd_arquivar_historico(self.proj, pedido, ate, provas=True)
        self.assertEqual(rc, 0, linhas)
        texto = (self.proj / "docs" / "pedidos" / f"{pedido}.md").read_text(encoding="utf-8")
        return next(linha for linha in texto.split("\n") if linha.startswith(provas.MARCA))

    def cli(self, *args):
        """O `main` do forge-check neste processo (80 processos custam mais de um minuto); exceção que escapa dele reprova o teste."""
        def rodar():
            with mock.patch.object(sys, "argv", ["forge-check", "--raiz", str(self.proj), *args]):
                return self.direto("main")()
        return rodar

    def direto(self, nome, *args):
        """A função do forge-check, com o que ela imprime; a exceção da parte vira texto só fora do `main`, que tem de a tratar."""
        def rodar():
            saida = io.TextIOWrapper(io.BytesIO(), encoding="utf-8", write_through=True)
            with mock.patch.object(fc, "RAIZES_DE_BRIEF", ()), mock.patch.dict(os.environ, self.env, clear=True), \
                    contextlib.redirect_stderr(saida), contextlib.redirect_stdout(saida):
                try:
                    resposta = repr(getattr(fc, nome)(*args))
                except provas.ParteInvalida as erro:
                    if nome == "main":
                        raise
                    resposta = f"ParteInvalida: {erro.strerror}"
            return resposta, saida.buffer.getvalue().decode("utf-8")
        return rodar

    def leitores(self):
        """{leitor: (chamada, se a resposta muda sem as provas)}: os que só repassam o texto a outra checagem não mudam neste cenário."""
        dev, branch = "docs/briefs/exemplo-node-backend-1.md", ("--branch", "melhoria/x")
        antiga = ("entrega", "exemplo", *branch, "--base", "develop", "--base-sha", self.base, "--etapa", "codigo")
        gerar = ("brief", "gerar", "--pedido", "exemplo", *branch)
        do_portao = (self.proj, self.base, self.head)
        return {
            "pedido_da_conferencia": (self.direto("linhas_da_conferencia", self.proj, "exemplo", self.head, None, "melhoria/x"), True),
            "pedidos_que_se_reconhecem": (self.direto("pedidos_que_se_reconhecem", self.proj, "exemplo", "melhoria/x"), True),
            "parecer_mandado_pelo_portao": (self.direto("parecer_mandado_pelo_portao", *do_portao, PARECER, "revisao-seguranca", "melhoria/x",
                                                        "exemplo", {"node-backend"}, {}), True),
            "anexo_do_brief_do_portao": (self.direto("anexo_do_brief_do_portao", *do_portao, AMEACA, "melhoria/x", "exemplo"), True),
            "entrega (forma antiga)": (self.cli(*antiga), True),
            "linhas_de_entrega": (self.direto("linhas_de_entrega", self.proj, "exemplo", "melhoria/x", "develop", self.base, "codigo",
                                              self.revisado), True),
            "entrega --pedido": (self.cli("entrega", "--pedido", "exemplo", *branch, "--etapa", "codigo", "--so-leitura"), True),
            "parecer novo": (self.cli("parecer", "novo", "--tipo", "seguranca", "--pedido", "exemplo", *branch, "--parecer", "aprovado"), True),
            "criterios": (self.cli("criterios", "exemplo"), True),
            "proximo": (self.cli("proximo", "exemplo"), True),
            "brief (conferir)": (self.cli("brief", dev, "--pedido", "exemplo"), True),
            "brief mensagem":(self.cli("brief", "mensagem", "--arquivo", dev, "--pedido", "exemplo"), False),
            "brief mensagem --entrega": (self.cli("brief", "mensagem", "--entrega", "--arquivo", dev, "--pedido", "exemplo", "--worktree",
                                                  str(self.proj)), True),
            "brief gerar": (self.cli(*gerar, "--destino", "forge:node-backend", "--cobre", "E1.1", "--etapa", "codigo"), True),
            "brief gerar --retomada --gravar": (self.cli(*gerar, "--destino", "forge:tech-lead", "--cobre", "E1.2", "--etapa", "review",
                                                         "--retomada", "docs/retomada.md", "--gravar"), False),
            "historico_do_pedido": (self.direto("historico_do_pedido", self.proj, "exemplo"), True),
            "selo_do_brief": (self.direto("selo_do_brief", self.proj / dev), True),
            "brief_vencido": (self.direto("brief_vencido", self.proj, self.proj / dev, (self.proj / dev).read_bytes()), False),
            "brief selar": (self.cli("brief", "selar", "--arquivo", dev, "--pedido", "exemplo"), True),
            "arquivar_etapas_fechadas": (self.direto("arquivar_etapas_fechadas", self.proj, self.proj / "docs/pedidos/exemplo.md"), True),
        }

    def respostas(self):
        """A resposta de cada leitor, com docs/ devolvida depois de cada um (há leitor que grava)."""
        saida = {}
        for nome, (chamada, _) in self.leitores().items():
            shutil.copytree(self.proj / "docs", self.docs)
            saida[nome] = chamada()
            shutil.rmtree(self.proj / "docs")
            self.docs.rename(self.proj / "docs")
        return saida

    def test_cada_leitor_da_o_mesmo_antes_e_depois_e_diz_a_parte_trocada(self):
        antes = self.respostas()
        refs = {pedido: self.arquivar(pedido) for pedido in ("exemplo", "release-1.0.0")}
        depois = self.respostas()
        for pedido in refs:
            parte = self.proj / f"docs/pedidos/arquivo/{pedido}-historico-1.md"
            parte.write_bytes(parte.read_bytes() + b"\n")
        trocada = self.respostas()
        for pedido, ref in refs.items():
            arq = self.proj / f"docs/pedidos/{pedido}.md"
            arq.write_text(arq.read_text(encoding="utf-8").replace(ref + "\n", ""), encoding="utf-8")
        sem = self.respostas()
        for nome, (_, muda) in self.leitores().items():
            with self.subTest(leitor=nome):
                self.assertEqual(depois[nome], antes[nome])
                self.assertEqual(sem[nome] != antes[nome], muda, antes[nome])  # a resposta vem mesmo das provas
                self.assertNotIn("sha256 não confere", str(antes[nome]))
                self.assertIn("sha256 não confere", str(trocada[nome]))  # N3: nenhum cala o erro

    def test_parecer_novo_com_a_parte_trocada_recusa_sem_o_sha_de_reserva(self):  # N3
        self.arquivar()
        (self.proj / "docs/pedidos/arquivo/exemplo-historico-1.md").write_text("outra", encoding="utf-8")
        with mock.patch.object(fc, "RAIZES_DE_BRIEF", ()), contextlib.redirect_stderr(io.StringIO()):
            sha, motivo = fc.commit_do_parecer_novo(self.proj, "exemplo", "melhoria/x", "seguranca")
        self.assertIsNone(sha)
        self.assertIn("o sha256 não confere", motivo)

    def test_brief_gerar_com_a_parte_trocada_diz_o_motivo_e_o_pedido(self):  # N4: o strerror e o filename não saem None
        self.arquivar()
        (self.proj / "docs/pedidos/arquivo/exemplo-historico-1.md").write_text("outra", encoding="utf-8")
        rc, saida = self.rodar("brief", "gerar", "--pedido", "exemplo", "--destino", "forge:tech-lead", "--branch", "melhoria/x", "--cobre",
                               "E1.2", "--etapa", "review")
        self.assertEqual(rc, 2, saida)
        self.assertIn("brief gerar: não consegui ler", saida)
        self.assertIn("exemplo.md", saida)
        self.assertNotIn("None", saida)

    def test_copia_sem_o_leitor_das_partes_sai_com_2_e_uma_linha(self):  # E900.958: o `except` não carrega o módulo outra vez
        copia = self.tmp / "copia" / "bin"
        shutil.copytree(RAIZ / "bin", copia, ignore=shutil.ignore_patterns("forge_check_provas.py", "__pycache__"))
        for args in (("criterios", "exemplo"),
                     ("parecer", "novo", "--tipo", "seguranca", "--pedido", "exemplo", "--branch", "melhoria/x", "--parecer", "aprovado")):
            with self.subTest(args=args):
                r = subprocess.run([sys.executable, "-I", str(copia / "forge-check"), "--raiz", str(self.proj), *args], capture_output=True,
                                   text=True, env=self.env, timeout=60)
                self.assertEqual((r.returncode, r.stdout), (2, "forge-check: bin/forge_check_provas.py ausente ao lado do forge-check; nada feito\n"),
                                 r.stderr)


class ModoScript(unittest.TestCase):
    """O módulo rodado por `python3 -I`: o pedido inteiro em stdout, byte a byte, ou nada e o motivo em stderr."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="forge-provas-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.pedido = self.tmp / "exemplo.md"

    def rodar(self):
        r = subprocess.run([sys.executable, "-I", str(RAIZ / "bin" / "forge_check_provas.py"), str(self.pedido)], capture_output=True, timeout=60)
        return r.returncode, r.stdout, r.stderr.decode("utf-8")

    def test_sem_referencia_sai_byte_a_byte(self):
        bruto = "## Histórico\r\n- a\u2028b\n".encode() + b"\xff\xfe sem fim"
        self.pedido.write_bytes(bruto)
        self.assertEqual(self.rodar(), (0, bruto, ""))

    def test_com_a_parte_sai_o_pedido_inteiro(self):
        self.pedido.write_text(f"## Histórico\n- a\n{SELO}\n", encoding="utf-8")
        inteiro = self.pedido.read_bytes()
        parte, _ = arquivar(self.pedido, SELO)
        self.assertEqual(self.rodar(), (0, inteiro, ""))
        parte.unlink()
        rc, saida, erro = self.rodar()
        self.assertEqual((rc, saida), (1, b""))
        self.assertIn("pedido 'exemplo.md' ilegível: parte arquivada exemplo-historico-1.md: " + os.strerror(2), erro)

    def test_pedido_ausente_diz_o_motivo(self):
        self.assertEqual(self.rodar(), (1, b"", f"pedido 'exemplo.md' ilegível: {os.strerror(2)}\n"))


class ForaDoForgeCheck(unittest.TestCase):
    """`voltas`, `metricas` e o placar: a mesma resposta com as provas no pedido ou na parte; a parte faltando ou trocada é dita."""
    AVISO = "parte arquivada exemplo-historico-1.md: "

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="forge-provas-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.pedido = self.tmp / "docs" / "pedidos" / "exemplo.md"
        self.pedido.parent.mkdir(parents=True)
        (self.tmp / "docs" / "briefs").mkdir()
        brief = f"Pedido: exemplo\nVolta-de: docs/briefs/a.md sha256 {'0' * 64}\n\n## Entregar (volta 1)\n- (review abc1234 A1) x\n"
        (self.tmp / "docs" / "briefs" / "exemplo-dev-2.md").write_text(brief, encoding="utf-8")
        self.selo = f"- 2026-01-01 09:05: brief selado docs/briefs/exemplo-dev-2.md {hashlib.sha256(brief.encode()).hexdigest()}"
        self.pedido.write_text("# Pedido\n\n## Histórico\n- 2026-01-01 09:00: aberto (E1.1)\n" + "".join(f"{linha}\n" for linha in (
            self.selo, f"- 2026-01-01 09:20: entrega conferida {'b' * 40} (E1.1)", "- 2026-01-01 09:30: suposição revertida pelo dono",
            "- 2026-01-01 10:00: PARADA sessão 2026-01-01 09:40 até 2026-01-01 09:55")), encoding="utf-8")

    def voltas(self):
        env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "FORGE_"))}
        r = subprocess.run([sys.executable, "-I", str(RAIZ / "bin" / "forge-check"), "--raiz", str(self.tmp), "voltas", "--pedido", "exemplo"],
                           capture_output=True, text=True, env=env, timeout=120)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout, r.stderr

    def metricas(self):
        fuso = datetime.timezone.utc
        with mock.patch.dict(os.environ, {"FORGE_TRANSCRITOS": str(self.tmp / "nada")}):
            dados, avisos = carregar("forge_governanca_provas", "bin/forge_governanca.py").calcular(
                self.tmp, self.tmp, ["exemplo"], fuso=fuso, agora=datetime.datetime(2026, 1, 2, tzinfo=fuso))
        return json.dumps(dados, default=str, sort_keys=True), "\n".join(avisos)

    def placar(self):
        try:
            return repr(carregar("forge_placar_provas", "bin/forge-placar").historicos(self.tmp)), ""
        except SystemExit as erro:
            return "", str(erro)

    def conferir(self, leitor):
        """Antes, na parte, parte ausente, parte trocada e sem a referência; devolve as respostas da parte ausente e da trocada."""
        antes = leitor()
        parte, ref = arquivar(self.pedido, self.selo)
        self.assertEqual(leitor(), antes)
        dados, ruins = parte.read_bytes(), []
        parte.unlink()
        ruins.append(leitor())
        parte.write_bytes(dados.replace(b"09:20", b"09:21"))
        ruins.append(leitor())
        for (saida, erro), motivo in zip(ruins, (os.strerror(2), "o sha256 não confere")):
            self.assertNotEqual(saida, antes[0])
            self.assertIn(self.AVISO + motivo, erro)
        self.assertNotIn(self.AVISO, str(antes))
        self.pedido.write_text(self.pedido.read_text(encoding="utf-8").replace(ref + "\n", ""), encoding="utf-8")
        self.assertNotEqual(leitor()[0], antes[0])  # a resposta vem mesmo das provas
        return antes, ruins

    def test_voltas(self):
        antes, ruins = self.conferir(self.voltas)
        self.assertIn("voltas: exemplo historico: voltas=1 review=1", antes[0])
        self.assertIn("voltas: exemplo reversoes=1", antes[0])
        for saida, _ in ruins:  # N3: não medido, nunca zero nem "sem selo"
            self.assertIn("historico: voltas=nao-medido review=nao-medido", saida)
            self.assertIn("selos=nao-medido sem-prova=nao-medido", saida)
            self.assertIn("total: pedidos=0 voltas=nao-medido", saida)
            self.assertNotIn("reversoes", saida)

    def test_metricas(self):
        antes, ruins = self.conferir(self.metricas)
        self.assertIn("E1.1", antes[0])
        for saida, avisos in ruins:
            self.assertEqual((json.loads(saida)["itens"], json.loads(saida)["pedidos"]), ([], []))
            self.assertIn("pedido 'exemplo' ilegível: ", avisos)

    def test_placar(self):
        antes, ruins = self.conferir(self.placar)
        self.assertIn("PARADA sessão", antes[0])
        for saida, erro in ruins:
            self.assertEqual(saida, "")
            self.assertIn(f"forge-placar: não li {self.pedido}: ", erro)


class NoHook(encerra.Cenario):
    """O `encerrar_conferidos` do hook `agentes`: a conferida na parte encerra; a parte que não confere mantém o agente e vai ao erros.log."""

    def rodar(self, registros):
        hook = encerra.Falso(self.raiz, "s2")
        ativos, autores = encerra.agentes.encerrar_conferidos(hook, registros, [], 5.0)
        return ativos, autores, [str(erro) for erro in hook.erros]

    def test_conferida_na_parte_encerra_e_parte_invalida_mantem_o_agente(self):
        self.historico("- 2026-11-30 20:00: aberto", self.selo(), f"- 2026-11-30 21:00: entrega conferida {self.entrega}")
        antes = self.rodar([self.registro])
        self.assertEqual((antes[0], antes[1][0]["conferida"], antes[2]), ([], self.entrega, []))
        parte, _ = arquivar(self.raiz / "docs" / "pedidos" / "p1.md", self.selo())
        self.assertEqual(self.rodar([self.registro]), antes)
        dois = [self.registro, {**self.registro, "id": encerra.B}]
        parte.write_bytes(parte.read_bytes() + b"\n")
        ativos, autores, erros = self.rodar(dois)
        self.assertEqual((ativos, autores, len(erros)), (dois, [], 1))  # uma leitura e uma linha no erros.log, não uma por agente
        self.assertIn("parte arquivada p1-historico-1.md: o sha256 não confere", erros[0])
        parte.unlink()
        ativos, autores, erros = self.rodar(dois)
        self.assertEqual((ativos, autores, len(erros)), (dois, [], 1))
        self.assertIn("parte arquivada p1-historico-1.md: " + os.strerror(2), erros[0])


class NoFechamento(unittest.TestCase):
    """O `forge-fechar` busca o commit do parecer citado na parte e para, antes de abrir ou buscar, se ela não confere."""
    tearDown, git, fechar, chamadas = (fechar.FecharShaConferido.tearDown, fechar.FecharShaConferido.git, fechar.FecharShaConferido.fechar,
                                       fechar.FecharShaConferido.chamadas)

    def setUp(self):
        fechar.FecharShaConferido.setUp(self)
        outra = self.tmp / "outra"
        self.git("clone", "-q", str(self.remoto), str(outra), cwd=self.tmp)
        self.git("-C", str(outra), "commit", "-q", "--allow-empty", "-m", "docs(review): parecer")
        self.git("-C", str(outra), "push", "-q", "origin", "HEAD:refs/heads/parecer/a")
        self.sha = self.git("-C", str(outra), "rev-parse", "HEAD")
        self.pedido = self.tmp / ".forge-contrib" / "docs" / "pedidos" / "p1.md"
        self.pedido.parent.mkdir(parents=True)
        linha = f"- 2026-11-23 10:00: docs/reviews/x.md aprovado: parecer conferido {self.sha}\n"
        self.pedido.write_text(f"# Pedido p1\n\n## Histórico\n{linha}", encoding="utf-8")
        self.parte, _ = arquivar(self.pedido, "- 2026-11-23")

    def le(self):
        return subprocess.run(["git", "cat-file", "-e", f"{self.sha}^{{commit}}"], cwd=self.proj, env=sem_manutencao(self.env),
                              capture_output=True).returncode == 0

    def test_parecer_citado_na_parte_e_buscado(self):
        self.assertFalse(self.le())
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertTrue(self.le(), r.stderr)

    def test_parte_trocada_ou_ausente_para_sem_abrir_nem_buscar(self):
        self.parte.write_bytes(self.parte.read_bytes() + b"\n")
        for motivo in ("o sha256 não confere", os.strerror(2)):
            with self.subTest(motivo=motivo):
                r = self.fechar("p1", "--ref", "melhoria/x")
                self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
                self.assertIn(f"pedido 'p1.md' ilegível: parte arquivada p1-historico-1.md: {motivo}", r.stderr)
                self.assertIn("não li o pedido p1 com as provas arquivadas", r.stderr)
                self.assertEqual(self.chamadas(), [])
                self.assertFalse(self.le())
            self.parte.unlink(missing_ok=True)

    def test_leitor_diferente_da_develop_conferida_nao_roda(self):
        """Como todo auxiliar (FECHAR-RODA-A-COPIA-CONFERIDA): só roda o leitor igual ao da origin/develop."""
        del self.env["FORGE_FECHAR_COPIA_LIVRE"]
        com_o_leitor = mock.patch.object(auxiliares, "AUXILIARES", (*auxiliares.AUXILIARES, "bin/forge_check_provas.py"))
        with com_o_leitor:
            auxiliares.publicar_auxiliares(self, **{"bin/forge_check_provas.py": b"print()\n"})
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn(auxiliares.DIFERE, r.stderr)
        self.assertIn("não li o pedido p1 com as provas arquivadas", r.stderr)
        self.assertEqual(self.chamadas(), [])
        with com_o_leitor:
            auxiliares.publicar_auxiliares(self)
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertTrue(self.le(), r.stderr)  # o igual roda


def abrem_o_pedido_direto(rel, texto):
    """{`<arquivo>:<função>`} do Python e {`<arquivo>:<linha>`} do shell que citam a pasta dos pedidos e leem arquivo sem o leitor das partes."""
    if not (rel.endswith(".py") or re.match(r"#!.*python", texto)):
        linhas = [linha for linha in texto.replace("\\\n", " ").split("\n") if not linha.lstrip().startswith("#")]
        return {f"{rel}:{linha.strip()}" for linha in linhas if re.search(r"pedidos/\S*\$", linha) and "forge_check_provas" not in linha
                and re.search(r"\b(awk|sed|grep|cat|head|tail|python3|mapfile|read)\b|<\s*\"?\$", linha)}
    arvore, achados = ast.parse(texto), set()
    solto = ast.Module([n for n in arvore.body if not isinstance(n, (ast.FunctionDef, ast.ClassDef))], [])
    for no in [solto, *(n for n in ast.walk(arvore) if isinstance(n, ast.FunctionDef))]:
        doc = no.body[0].value if no.body and isinstance(no.body[0], ast.Expr) else None
        chamadas = {getattr(n.func, "attr", getattr(n.func, "id", "")) for n in ast.walk(no) if isinstance(n, ast.Call)}
        cita = "caminho_do_pedido" in chamadas and rel != "bin/forge-check"  # no forge-check, o teste seguinte é mais exato
        cita = cita or any(isinstance(n, ast.Constant) and n is not doc and re.search(r"(^|/)pedidos(/|$)", str(n.value)) for n in ast.walk(no))
        if cita and not chamadas & PELAS_PARTES and any(re.match(r"_?ler_|ler$|read_(text|bytes)$|(fd)?open$", c) for c in chamadas):
            achados.add(f"{rel}:{getattr(no, 'name', '<módulo>')}")
    return achados


class NenhumLeitorFicaParaTras(unittest.TestCase):
    def test_nenhum_leitor_novo_abre_o_pedido_direto(self):
        """Varre `bin/` e `hooks/`: quem abre o pedido sem o leitor das partes está em SEM_PROVA, e a lista não guarda nome que saiu."""
        arquivos = [a for pasta in ("bin", "hooks") for a in sorted((RAIZ / pasta).iterdir()) if a.is_file() and a.suffix != ".json"]
        self.assertGreater(len(arquivos), 60)
        achados = set().union(*(abrem_o_pedido_direto(str(a.relative_to(RAIZ)), a.read_text(encoding="utf-8")) for a in arquivos))
        self.assertEqual(achados, SEM_PROVA)

    def test_a_varredura_acusa_o_leitor_novo(self):
        python = 'def novo(raiz):\n    """Lê."""\n    return (raiz / "docs" / "pedidos" / "x.md").read_text()\n'
        for rel, texto, achado in (
                ("bin/n.py", python, {"bin/n.py:novo"}), ("bin/n", "#!/usr/bin/env python3\n" + python, {"bin/n:novo"}),
                ("bin/n.py", python.replace("(raiz /", "expandir(raiz /"), set()),
                ("hooks/n.py", "def novo(fc, r):\n    return open(fc.caminho_do_pedido(r, 'x'))\n", {"hooks/n.py:novo"}),
                ("hooks/n.py", "TEXTO = open('docs/pedidos/x.md')\n", {"hooks/n.py:<módulo>"}),
                ("bin/n", '#!/usr/bin/env bash\nawk 1 \\\n  "$d/docs/pedidos/$p.md"\n', {'bin/n:awk 1    "$d/docs/pedidos/$p.md"'}),
                ("bin/n", '#!/usr/bin/env bash\npython3 -I forge_check_provas.py "$d/docs/pedidos/$p.md"\n[ -f "docs/pedidos/$p.md" ]\n', set())):
            with self.subTest(texto=texto):
                self.assertEqual(abrem_o_pedido_direto(rel, texto), achado)

    def test_forge_check_nao_abre_o_pedido_direto(self):
        """No `bin/forge-check`, `caminho` e `caminho_pedido` de `caminho_do_pedido` só se leem pelo `ler_pedido_inteiro` ou pelo do selo."""
        arvore = ast.parse((RAIZ / "bin" / "forge-check").read_text(encoding="utf-8"))
        diretas, funcoes = [], 0
        for funcao in (n for n in ast.walk(arvore) if isinstance(n, ast.FunctionDef)):
            nomes = {alvo.id for n in ast.walk(funcao) if isinstance(n, ast.Assign) and isinstance(n.value, ast.Call)
                     and getattr(n.value.func, "id", None) == "caminho_do_pedido" for alvo in n.targets if isinstance(alvo, ast.Name)}
            funcoes += bool(nomes)
            diretas += [f"{funcao.name}:{n.lineno}" for n in ast.walk(funcao) if isinstance(n, ast.Call)
                        and isinstance(n.func, ast.Attribute) and n.func.attr in ("read_text", "read_bytes")
                        and (getattr(n.func.value, "id", None) in nomes
                             or getattr(getattr(n.func.value, "func", None), "id", None) == "caminho_do_pedido")]
        self.assertGreater(funcoes, 12)
        self.assertEqual(diretas, [])


if __name__ == "__main__":
    unittest.main()
