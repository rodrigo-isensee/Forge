"""`forge-check sobreposicao` (TA-6) e `forge-check movimento` (PA-9), mais a fila de integração (PA-3) como texto;
`forge-check fila` (P9: o que pode começar agora, T1 a T8)."""
import datetime
import fcntl
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import remoto_sem_manutencao, sem_manutencao  # noqa: E402
from apoio_carregar import carregar  # noqa: E402
from apoio_jarvis import texto_do_jarvis  # noqa: E402
from trocar_texto import trocar  # noqa: E402

COBRE = ("bin/forge_check_quadro.py",)
RAIZ = Path(__file__).resolve().parent.parent
FERRAMENTA = RAIZ / "bin" / "forge-check"
AMBIENTE = sem_manutencao({**os.environ, "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
                           "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                           "GIT_COMMITTER_EMAIL": "t@t"})


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, env=AMBIENTE, capture_output=True, text=True, check=True).stdout


def checar(cwd, *args):
    r = subprocess.run([sys.executable, str(FERRAMENTA), "--raiz", str(cwd), *args], capture_output=True, text=True, env=AMBIENTE)
    return r.returncode, r.stdout


class Sobreposicao(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.repo = Path(self._tmp.name)
        git(self.repo, "init", "-q", "-b", "develop")
        self.escrever("base.txt", "base\n")
        git(self.repo, "add", ".")
        git(self.repo, "commit", "-q", "-m", "base")

    def escrever(self, nome, texto):
        (self.repo / nome).write_text(texto, encoding="utf-8")

    def ramo(self, nome, **arquivos):
        git(self.repo, "switch", "-q", "-c", nome, "develop")
        for arq, texto in arquivos.items():
            self.escrever(arq.replace("__", "."), texto)
        git(self.repo, "add", ".")
        git(self.repo, "commit", "-q", "-m", nome)
        git(self.repo, "switch", "-q", "develop")

    def test_lista_so_os_pares_com_arquivo_em_comum_e_o_resumo(self):
        self.ramo("melhoria/a", comum__txt="a\n", so_a__txt="a\n")
        self.ramo("melhoria/b", comum__txt="b\n")
        self.ramo("melhoria/c", so_c__txt="c\n")
        self.ramo("feature/fora", comum__txt="f\n")  # fora do padrão melhoria/*
        rc, saida = checar(self.repo, "sobreposicao", "--base", "develop")
        self.assertEqual(rc, 0)
        self.assertEqual(saida.splitlines(), [
            "melhoria/a <-> melhoria/b: comum.txt",
            "sobreposicao: 1 par(es) com arquivos em comum entre 3 branch(es) melhoria/* (base develop)"])

    def test_saida_deterministica(self):
        self.ramo("melhoria/a", x__txt="a\n", y__txt="a\n")
        self.ramo("melhoria/b", y__txt="b\n", x__txt="b\n")
        self.assertEqual({checar(self.repo, "sobreposicao", "--base", "develop")[1] for _ in range(3)},
                         {"melhoria/a <-> melhoria/b: x.txt, y.txt\n"
                          "sobreposicao: 1 par(es) com arquivos em comum entre 2 branch(es) melhoria/* (base develop)\n"})

    def test_sem_branches_so_o_resumo_e_rc_zero(self):
        rc, saida = checar(self.repo, "sobreposicao", "--base", "develop")
        self.assertEqual((rc, saida), (0, "sobreposicao: 0 par(es) com arquivos em comum entre 0 branch(es) melhoria/* (base develop)\n"))

    def test_branch_remota_e_local_iguais_contam_uma_vez(self):
        self.ramo("melhoria/a", comum__txt="a\n")
        self.ramo("melhoria/b", comum__txt="b\n")
        origem = tempfile.TemporaryDirectory()
        self.addCleanup(origem.cleanup)
        git(self.repo, "clone", "-q", "--bare", str(self.repo), origem.name)
        remoto_sem_manutencao(origem.name)
        git(self.repo, "remote", "add", "origin", origem.name)
        git(self.repo, "fetch", "-q", "origin")
        rc, saida = checar(self.repo, "sobreposicao", "--base", "develop")
        self.assertIn("entre 2 branch(es)", saida)
        self.assertEqual(saida.count("<->"), 1)

    def test_branch_so_no_remoto_continua_listada(self):
        self.ramo("melhoria/a", comum__txt="a\n")
        self.ramo("melhoria/b", comum__txt="b\n")
        origem = tempfile.TemporaryDirectory()
        self.addCleanup(origem.cleanup)
        git(self.repo, "clone", "-q", "--bare", str(self.repo), origem.name)
        remoto_sem_manutencao(origem.name)
        git(self.repo, "remote", "add", "origin", origem.name)
        git(self.repo, "fetch", "-q", "origin")
        git(self.repo, "branch", "-D", "melhoria/b")
        rc, saida = checar(self.repo, "sobreposicao", "--base", "develop")
        self.assertEqual(rc, 0)
        self.assertIn("melhoria/a <-> melhoria/b: comum.txt", saida)

    def test_base_dada_inexistente_falha_fechada(self):
        """BUG-B1: a `--base` dada que não existe reprova e diz qual é; antes ela caía em silêncio na develop (pares de outra base)."""
        for renomeia in (False, True):
            with self.subTest(sem_develop=renomeia):
                if renomeia:
                    git(self.repo, "branch", "-m", "develop", "outra")
                rc, saida = checar(self.repo, "sobreposicao", "--base", "nao-existe-xyz")
                self.assertEqual(rc, 1, saida)
                self.assertIn('sobreposicao: erro: a base "nao-existe-xyz" não existe', saida)
                self.assertNotIn("par(es)", saida)

    def test_sem_base_e_sem_nenhuma_das_bases_so_avisa(self):
        git(self.repo, "branch", "-m", "develop", "outra")
        rc, saida = checar(self.repo, "sobreposicao")
        self.assertEqual(rc, 0)
        self.assertIn("base não encontrada", saida)


class SemCongelamentoNaRelease(unittest.TestCase):
    """R-FLUXO (0.43.1): sem congelamento da develop; com release em curso, `sobreposicao --ref` só avisa (rc 0)."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.repo = Path(self._tmp.name)
        git(self.repo, "init", "-q", "-b", "develop")
        (self.repo / "base.txt").write_text("base\n", encoding="utf-8")
        git(self.repo, "add", ".")
        git(self.repo, "commit", "-q", "-m", "base")

    def versao(self, remoto, texto):
        """Grava plugin.json com `texto` num commit e aponta refs/remotes/origin/<remoto> para ele (sem rede)."""
        pasta = self.repo / ".claude-plugin"
        pasta.mkdir(exist_ok=True)
        (pasta / "plugin.json").write_text(texto, encoding="utf-8")
        git(self.repo, "add", ".")
        git(self.repo, "commit", "-q", "--allow-empty", "-m", f"v {remoto}")
        git(self.repo, "update-ref", f"refs/remotes/origin/{remoto}", "HEAD")

    def par(self, dev, hom):
        self.versao("homolog", '{"version": "%s"}' % hom)
        self.versao("develop", '{"version": "%s"}' % dev)

    def test_release_em_curso_so_avisa_e_nao_barra(self):
        self.par("0.24.0", "0.23.0")
        rc, saida = checar(self.repo, "sobreposicao", "--ref", "melhoria/outra")
        self.assertEqual(rc, 0)
        self.assertIn("release 0.24.0 em curso", saida)
        self.assertIn("melhoria/outra entra na develop assim mesmo: sem congelamento (R-FLUXO)", saida)
        self.assertNotIn("espere a promoção", saida)

    def test_branch_da_release_e_de_outra_versao_passam(self):
        self.par("0.24.0", "0.23.0")
        for ref in ("melhoria/release-0.24.0", "origin/melhoria/release-0.24.0", "melhoria/release-0.23.0"):
            self.assertEqual(checar(self.repo, "sobreposicao", "--ref", ref)[0], 0)

    def test_sem_release_em_curso_nada_muda(self):
        for dev, hom in (("0.23.0", "0.23.0"), ("0.22.0", "0.23.0")):
            self.par(dev, hom)
            rc, saida = checar(self.repo, "sobreposicao", "--ref", "melhoria/outra")
            self.assertEqual(rc, 0)
            self.assertNotIn("release", saida)

    def test_versao_numerica_compara_por_numero_nao_por_texto(self):
        self.par("0.9.0", "0.10.0")
        self.assertEqual(checar(self.repo, "sobreposicao", "--ref", "melhoria/outra")[0], 0)

    def test_sem_ref_nada_muda_mesmo_com_release_em_curso(self):
        self.par("0.24.0", "0.23.0")
        rc, saida = checar(self.repo, "sobreposicao")
        self.assertEqual(rc, 0)
        self.assertNotIn("release", saida)

    def test_versao_ilegivel_so_avisa(self):
        self.par("0.24.0", "0.23.0")
        self.versao("develop", "isto nao e json")
        rc, saida = checar(self.repo, "sobreposicao", "--ref", "melhoria/outra")
        self.assertEqual(rc, 0)
        self.assertIn("aviso: versão ilegível em origin/develop", saida)

    def test_versao_ausente_so_avisa(self):
        rc, saida = checar(self.repo, "sobreposicao", "--ref", "melhoria/outra")
        self.assertEqual(rc, 0)
        self.assertIn("aviso: não li", saida)


class Movimento(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.raiz = Path(self._tmp.name)
        (self.raiz / "KANBAN.md").write_text("# Quadro\n\n## Aguardando o dono\n\n## Em andamento (WIP 1 por agente)\n\n## Pronto\n\n## a\n\n## b\n\n## a/b\n\n## c d\n", encoding="utf-8")  # sem quadro o movimento recusa (FC-PEDIDO-FORA)
        self.arq = self.raiz / "docs" / "kanban" / "historico.md"

    def test_cria_o_arquivo_e_acrescenta_com_hora_iso_e_fuso(self):
        self.assertEqual(checar(self.raiz, "movimento", "K-1", "--de", "Aguardando o dono", "--para", "Sem credencial")[0], 0)
        self.assertEqual(checar(self.raiz, "movimento", "K-1", "--de", "Sem credencial", "--para", "Em andamento", "--motivo", "chegou")[0], 0)
        linhas = self.arq.read_text(encoding="utf-8").splitlines()
        self.assertEqual(linhas[:2], ["| Data/hora | Cartão | De | Para | Motivo |", "|---|---|---|---|---|"])
        iso = r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d[+-]\d\d:\d\d"
        self.assertRegex(linhas[2], rf"^\| {iso} \| K-1 \| Aguardando o dono \| Sem credencial \| custo do trecho: lacuna \|$")  # L16: parada sem transcrição
        self.assertRegex(linhas[3], rf"^\| {iso} \| K-1 \| Sem credencial \| Em andamento \| chegou \|$")
        self.assertEqual(len(linhas), 4)

    def transcricao(self, horas, uso=None):
        pasta = self.raiz / "home" / ".claude" / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(self.raiz.resolve()))
        pasta.mkdir(parents=True, exist_ok=True)
        (pasta / "s.jsonl").write_text("\n".join(json.dumps(
            {"type": "assistant", "sessionId": "s", "isSidechain": False, "timestamp": h,
             "message": {"id": f"m{i}", "model": "m", "usage": uso or {"input_tokens": 10, "output_tokens": 5}}}) for i, h in enumerate(horas)) + "\n", encoding="utf-8")

    def historico(self, *linhas):
        self.arq.parent.mkdir(parents=True, exist_ok=True)
        self.arq.write_text("| Data/hora | Cartão | De | Para | Motivo |\n|---|---|---|---|---|\n" + "".join(
            f"| {hora} | {cartao} | A | B | {motivo} |\n" for hora, cartao, motivo in linhas), encoding="utf-8")

    def movimento(self, *args):
        env = dict(os.environ, HOME=str(self.raiz / "home"))
        r = subprocess.run([sys.executable, str(FERRAMENTA), "--raiz", str(self.raiz), "movimento", *args], capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return self.arq.read_text(encoding="utf-8").splitlines()[-1]

    def test_parada_grava_o_custo_do_trecho_e_o_pronto_soma(self):  # L16 (EXT-3): o custo do trecho vai pelo `movimento`, só acrescentando
        agora = datetime.datetime.now(datetime.timezone.utc)
        inicio = (agora - datetime.timedelta(hours=2)).strftime("%Y-%m-%dT%H:%M:%S+00:00")
        dentro = [(agora - datetime.timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ"), (agora - datetime.timedelta(minutes=30)).strftime("%Y-%m-%dT%H:%M:%SZ")]
        fora = (agora - datetime.timedelta(hours=3)).strftime("%Y-%m-%dT%H:%M:%SZ")  # antes do último movimento: não entra
        self.transcricao([fora, *dentro])
        self.historico((inicio, "K-7", "—"))
        linha = self.movimento("K-7", "--de", "Em andamento", "--para", "Aguardando o dono", "--motivo", "validar")
        self.assertTrue(linha.endswith("| validar · custo do trecho: 30 tokens |"), linha)  # 2 mensagens de 15 tokens
        linha = self.movimento("K-7", "--de", "Aguardando o dono", "--para", "Pronto")
        self.assertRegex(linha, r"custo total: 30 tokens( \(1 trechos em lacuna\))? \|$")  # o trecho de agora não tem mensagem: lacuna dita, nunca 0
        self.assertIn("(1 trechos em lacuna)", linha)

    def test_custo_do_trecho_com_o_uso_no_formato_real_do_claude_code(self):  # L16, A1 do review: server_tool_use aninhado não derruba o movimento
        agora = datetime.datetime.now(datetime.timezone.utc)
        inicio = (agora - datetime.timedelta(hours=2)).strftime("%Y-%m-%dT%H:%M:%S+00:00")
        dentro = (agora - datetime.timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
        self.transcricao([dentro], uso={"input_tokens": 10, "output_tokens": 5, "cache_creation_input_tokens": 3, "cache_read_input_tokens": 2,
                                        "server_tool_use": {"web_search_requests": 1}, "service_tier": "standard"})
        self.historico((inicio, "K-10", "—"))
        linha = self.movimento("K-10", "--de", "Em andamento", "--para", "Aguardando o dono", "--motivo", "validar")
        self.assertTrue(linha.endswith("| validar · custo do trecho: 20 tokens |"), linha)

    def test_sem_transcricao_o_custo_e_lacuna_nunca_zero(self):
        self.historico(("2026-10-20T09:00:00+00:00", "K-8", "—"))
        linha = self.movimento("K-8", "--de", "Em andamento", "--para", "Sem credencial")
        self.assertTrue(linha.endswith("| custo do trecho: lacuna |"), linha)
        linha = self.movimento("K-8", "--de", "Sem credencial", "--para", "Pronto")
        self.assertTrue(linha.endswith("| custo total: lacuna |"), linha)
        self.assertNotIn("0 tokens", self.arq.read_text(encoding="utf-8"))

    def test_movimento_fora_de_parada_nao_grava_custo(self):
        linha = self.movimento("K-9", "--de", "Em andamento", "--para", "Aguardando o dono")
        self.assertIn("custo do trecho: lacuna", linha)
        self.assertNotIn("custo", self.movimento("K-9", "--de", "Aguardando o dono", "--para", "Em andamento"))

    def test_coluna_fora_do_quadro_recusa_sem_gravar(self):  # LOTE E2: o historico.md tinha "Discovery", "Fila" e "Feito" que o quadro não tem
        for args in (("--de", "Em andamento", "--para", "Discovery"), ("--de", "Fila", "--para", "Em andamento"), ("--de", "—", "--para", "—")):
            rc, saida = checar(self.raiz, "movimento", "K-6", *args)
            self.assertEqual(rc, 1, saida)
            self.assertIn("fora do KANBAN.md", saida)
        self.assertFalse(self.arq.exists())
        self.assertEqual(checar(self.raiz, "movimento", "K-6", "--de", "—", "--para", "aguardando O DONO")[0], 0)  # cartão novo; acento e caixa não contam
        self.assertEqual(checar(self.raiz, "movimento", "K-6", "--de", "Em andamento", "--para", "Conferência")[0], 0)  # estado fora do quadro

    def test_nao_reescreve_o_que_existe_e_protege_a_tabela(self):
        self.arq.parent.mkdir(parents=True)
        self.arq.write_text("| Data/hora | Cartão | De | Para | Motivo |\n|---|---|---|---|---|\n| antiga | K-0 | a | b | — |\n", encoding="utf-8")
        checar(self.raiz, "movimento", "K-2", "--de", "a|b", "--para", "c\nd", "--motivo", "x | y")
        linhas = self.arq.read_text(encoding="utf-8").splitlines()
        self.assertEqual(linhas[2], "| antiga | K-0 | a | b | — |")
        self.assertEqual(len(linhas), 4)
        self.assertTrue(linhas[3].endswith("| K-2 | a/b | c d | x / y |"), linhas[3])

    def test_arquivo_sem_quebra_final_nao_cola_a_linha_nova(self):
        self.arq.parent.mkdir(parents=True)
        self.arq.write_text("| Data/hora | Cartão | De | Para | Motivo |\n|---|---|---|---|---|\n| antiga | K-0 | a | b | — |", encoding="utf-8")
        self.assertEqual(checar(self.raiz, "movimento", "K-3", "--de", "a", "--para", "b")[0], 0)
        linhas = self.arq.read_text(encoding="utf-8").splitlines()
        self.assertEqual(linhas[2], "| antiga | K-0 | a | b | — |")
        self.assertEqual(len(linhas), 4)
        self.assertIn("| K-3 | a | b | — |", linhas[3])

    def test_remove_caracteres_de_controle(self):
        checar(self.raiz, "movimento", "K-4", "--de", "a\x1b", "--para", "b\x01\x7f", "--motivo", "e\x07f")
        linha = self.arq.read_text(encoding="utf-8").splitlines()[-1]
        self.assertTrue(linha.endswith("| K-4 | a | b | ef |"), linha)
        self.assertNotRegex(linha, r"[\x00-\x08\x0b-\x1f\x7f]")

    def test_link_simbolico_e_recusado_sem_escrever(self):
        self.arq.parent.mkdir(parents=True)
        alvo = self.raiz / "alvo.md"
        alvo.write_text("intacto\n", encoding="utf-8")
        self.arq.symlink_to(alvo)
        rc, saida = checar(self.raiz, "movimento", "K-5", "--de", "a", "--para", "b")
        self.assertEqual(rc, 1)
        self.assertIn("link simbólico", saida)
        self.assertEqual(alvo.read_text(encoding="utf-8"), "intacto\n")

    def test_campo_vazio_falha_e_nao_grava(self):
        rc, saida = checar(self.raiz, "movimento", " ", "--de", "a", "--para", "b")
        self.assertEqual(rc, 1)
        self.assertFalse(self.arq.exists())


class MovimentoDeBloqueado(unittest.TestCase):  # K170: --de Bloqueado sem a linha de entrada em Bloqueado recusa (rc 2, sem gravar)
    CABECALHO = "| Data/hora | Cartão | De | Para | Motivo |\n|---|---|---|---|---|\n"

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.raiz = Path(self._tmp.name)
        (self.raiz / "KANBAN.md").write_text("# Q\n\n## Em andamento (WIP 1 por agente)\n\n## Bloqueado\n\n## Pronto\n", encoding="utf-8")
        self.arq = self.raiz / "docs" / "kanban" / "historico.md"

    def mover(self, cartao, de, para):  # ambiente limpo e Python isolado (AR-4, AR-5)
        env = {"PATH": "/usr/bin:/bin", "HOME": str(self.raiz / "home"), "LANG": "C.UTF-8"}
        r = subprocess.run([sys.executable, "-I", str(FERRAMENTA), "--raiz", str(self.raiz), "movimento", cartao, "--de", de, "--para", para],
                           capture_output=True, text=True, env=env)
        return r.returncode, r.stdout + r.stderr

    def historico(self, *linhas):
        self.arq.parent.mkdir(parents=True, exist_ok=True)
        self.arq.write_text(self.CABECALHO + "".join(f"| 2026-10-20T09:0{i}:00+00:00 | {c} | {d} | {p} | — |\n"
                                                     for i, (c, d, p) in enumerate(linhas)), encoding="utf-8")

    def recusa(self, cartao="K-1", de="Bloqueado"):
        antes = self.arq.read_bytes() if self.arq.exists() else None
        rc, saida = self.mover(cartao, de, "Em andamento")
        self.assertEqual(rc, 2, saida)
        self.assertIn("sem a linha de entrada em Bloqueado", saida)
        self.assertIn(f'forge-check movimento "{cartao}" --de <coluna atual> --para Bloqueado', saida)  # diz como registrar
        self.assertEqual(self.arq.read_bytes() if self.arq.exists() else None, antes)  # nada gravado
        return saida

    def test_sem_historico_recusa_e_nao_cria_o_arquivo(self):
        self.assertIn("o cartão não tem movimento", self.recusa())
        self.assertFalse(self.arq.exists())

    def test_ultimo_movimento_fora_de_bloqueado_recusa(self):
        self.historico(("K-1", "—", "Em andamento"), ("K-2", "Em andamento", "Bloqueado"))  # outro cartão em Bloqueado não vale
        self.assertIn('o último é "—" -> "Em andamento"', self.recusa())
        self.historico(("K-1", "Em andamento", "Bloqueado"), ("k-1", "Bloqueado", "Em andamento"))  # já saiu: a entrada não está aberta
        self.recusa(de="bloqueado")

    def test_com_a_entrada_registrada_aceita(self):
        self.historico(("K-1", "—", "Em andamento"), ("k-1", "Em andamento", "bloqueado"))  # caixa e acento não contam
        rc, saida = self.mover("K-1", "Bloqueado", "Em andamento")
        self.assertEqual(rc, 0, saida)
        self.assertRegex(self.arq.read_text(encoding="utf-8").splitlines()[-1], r"\| K-1 \| Bloqueado \| Em andamento \|")

    def test_outra_origem_nao_confere_a_ultima_coluna(self):  # só Bloqueado: o desenho do movimento não tem a regra geral
        rc, saida = self.mover("K-3", "Em andamento", "Pronto")
        self.assertEqual(rc, 0, saida)


class MovimentoGeraQuadro(unittest.TestCase):  # EST-M12, E3-2a: o `movimento` grava a marca de atributos (C-7, C-8)
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.raiz = Path(self._tmp.name)
        (self.raiz / "KANBAN.md").write_text("# Q\n\n## Entrada\n\n## Em andamento (WIP 1 por agente)\n\n## Aguardando o dono\n\n## Pronto\n", encoding="utf-8")
        self.arq = self.raiz / "docs" / "kanban" / "historico.md"

    def mover(self, *args):
        rc, saida = checar(self.raiz, "movimento", "K-1", *args)
        return rc, saida, self.arq.read_text(encoding="utf-8").splitlines()[-1] if self.arq.exists() else ""

    def test_atributos_vao_na_marca_sempre_por_ultimo(self):  # legítimos 1 e 5; a marca depois do custo
        rc, _, linha = self.mover("--de", "—", "--para", "Entrada", "--titulo", "Fazer  X", "--pedido", "versao-043", "--responsavel", "forge:dev")
        self.assertEqual(rc, 0)
        self.assertTrue(linha.endswith("| — · atributos: titulo=Fazer X; pedido=versao-043; responsavel=forge:dev |"), linha)
        rc, _, linha = self.mover("--de", "Entrada", "--para", "Aguardando o dono", "--motivo", "ajustei o atributo do teste", "--responsavel", "usuário")
        self.assertEqual(rc, 0)
        self.assertTrue(linha.endswith("| ajustei o atributo do teste · custo do trecho: lacuna · atributos: responsavel=usuário |"), linha)

    def test_titulo_com_texto_de_custo_nao_fabrica_custo(self):
        self.assertEqual(self.mover("--de", "Entrada", "--para", "Aguardando o dono", "--titulo", "custo do trecho: 99 tokens")[0], 0)
        self.assertTrue(self.mover("--de", "Aguardando o dono", "--para", "Pronto")[2].endswith("| custo total: lacuna |"))

    def test_marca_no_motivo_recusa_em_qualquer_forma(self):  # caso de abuso 5
        for motivo in ("Atributos: responsavel=forge:x", "x atributos : y", "atributos\u200b: y", "atributos\uff1a y"):
            rc, saida, _ = self.mover("--de", "—", "--para", "Entrada", "--motivo", motivo)
            self.assertEqual((rc, "nada gravado" in saida), (1, True), motivo)
        self.assertFalse(self.arq.exists())

    def test_valor_fora_da_forma_ou_acima_do_teto_recusa(self):  # caso de abuso 7 e os tetos do C-8
        for args in (("--responsavel", "forge:x; pedido=y"), ("--responsavel", "fulano"), ("--pedido", "../../segredo"), ("--pedido", "p/../segredo"), ("--titulo", "a; b"), ("--titulo", "a=b"),
                     ("--titulo", "a\u200bb"), ("--titulo", "a\x07b"), ("--titulo", "a|b"), ("--titulo", " "), ("--titulo", "t" * 121), ("--motivo", "m" * 501)):
            rc, saida, _ = self.mover("--de", "—", "--para", "Entrada", *args)
            self.assertEqual((rc, "nada gravado" in saida), (1, True), args)
        self.assertFalse(self.arq.exists())
        self.assertEqual(self.mover("--de", "—", "--para", "Entrada", "--titulo", "t" * 120, "--motivo", "m" * 500)[0], 0)

    def test_voltas_e_esperas_iguais_com_e_sem_a_marca(self):  # legítimo 2
        movimentos = (("Entrada", "Em andamento"), ("Em andamento", "Aguardando o dono"), ("Aguardando o dono", "Em andamento"), ("Em andamento", "Pronto"))
        saidas = []
        for marca in ("", " · atributos: titulo=T; pedido=p-1; responsavel=forge:dev"):
            self.arq.parent.mkdir(parents=True, exist_ok=True)
            self.arq.write_text("| Data/hora | Cartão | De | Para | Motivo |\n|---|---|---|---|---|\n" + "".join(
                f"| 2026-11-0{i + 1}T10:00:00+00:00 | K-1 | {de} | {para} | m{marca} |\n" for i, (de, para) in enumerate(movimentos)), encoding="utf-8")
            saidas.append([checar(self.raiz, cmd) for cmd in ("voltas", "esperas")])
        self.assertIn("esperas: K-1 dono", saidas[0][1][1])
        self.assertEqual(saidas[0], saidas[1])


CAB = "| ID | Cartão | Pedido | Responsável | Entrou | Na coluna desde | Obs. |\n|---|---|---|---|---|---|---|\n"
ISO = r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d[+-]\d\d:\d\d"


class MovimentoMoveALinha(unittest.TestCase):  # AE2 (v0481 E10.1): gravado o histórico, a linha do cartão muda de seção no KANBAN.md
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.raiz = Path(self._tmp.name)
        self.quadro = self.raiz / "KANBAN.md"
        self.quadro.write_text("# Q\n\n## Em andamento (WIP 1 por agente)\n" + CAB + "| K-1 | um | p1 | forge:tech-lead | 2026-11-01 | 2026-11-01 | — |\n"
                               "| K-2 | dois | p1 | forge:qa | 2026-11-02 | 2026-11-02 | — |\n\n## Code review (WIP 2)\n" + CAB +
                               "| K-3 | três | p2 | forge:qa | 2026-11-03 | 2026-11-03 | — |\n\nnota da seção\n\n## Pronto\n", encoding="utf-8")
        self.arq = self.raiz / "docs" / "kanban" / "historico.md"

    def mover(self, cartao, *args):
        env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(self.raiz / "home"), "LANG": "C.UTF-8"}  # ambiente limpo
        r = subprocess.run([sys.executable, "-I", str(FERRAMENTA), "--raiz", str(self.raiz), "movimento", cartao, *args],
                           capture_output=True, text=True, env=env)
        return r.returncode, r.stdout + r.stderr

    def secoes(self):
        return {s.split("\n", 1)[0]: s for s in self.quadro.read_text(encoding="utf-8").split("\n## ")}

    def test_linha_sai_da_origem_e_entra_no_fim_da_tabela_do_destino(self):
        rc, saida = self.mover("K-1", "--de", "Em andamento", "--para", "Code review", "--motivo", "PR #9")
        self.assertEqual(rc, 0, saida)
        self.assertNotIn("aviso", saida)
        secoes = self.secoes()
        self.assertNotIn("| K-1 |", secoes["Em andamento (WIP 1 por agente)"])
        self.assertIn("| K-2 | dois |", secoes["Em andamento (WIP 1 por agente)"])  # o outro cartão fica
        revisao = secoes["Code review (WIP 2)"].split("\n")
        self.assertIn("| K-3 |", revisao[3])
        self.assertRegex(revisao[4], rf"^\| K-1 \| um \| p1 \| forge:tech-lead \| 2026-11-01 \| {ISO} \| PR #9 \|$")  # Entrou fica
        self.assertEqual(revisao[5:7], ["", "nota da seção"])
        self.assertRegex(self.arq.read_text(encoding="utf-8").splitlines()[-1], rf"^\| {ISO} \| K-1 \| Em andamento \| Code review \| PR #9 \|$")

    def test_cartao_novo_nasce_na_secao_sem_tabela_e_aceita_titulo_com_ponto(self):
        rc, saida = self.mover("K-9", "--de", "—", "--para", "Pronto", "--titulo", "AE2 · quadro", "--pedido", "v1", "--responsavel", "forge:dev")
        self.assertEqual(rc, 0, saida)
        pronto = self.secoes()["Pronto"].split("\n")
        self.assertEqual(pronto[1:3], CAB.rstrip("\n").split("\n"))
        self.assertRegex(pronto[3], rf"^\| K-9 \| AE2 - quadro \| v1 \| forge:dev \| \d{{4}}-\d\d-\d\d \| {ISO} \| custo total: lacuna \|$")
        self.assertIn("atributos: titulo=AE2 - quadro; pedido=v1; responsavel=forge:dev |", self.arq.read_text(encoding="utf-8"))

    def test_atributo_dado_troca_a_celula_e_o_resto_fica(self):
        rc, saida = self.mover("k-2", "--de", "Em andamento", "--para", "Em andamento", "--responsavel", "forge:dev")  # caixa não conta
        self.assertEqual(rc, 0, saida)
        self.assertRegex(self.secoes()["Em andamento (WIP 1 por agente)"], rf"\| K-2 \| dois \| p1 \| forge:dev \| 2026-11-02 \| {ISO} \| — \|")
        self.assertEqual(self.quadro.read_text(encoding="utf-8").count("| K-2 |"), 1)

    def test_estado_fora_do_quadro_vai_a_secao_do_estado(self):
        rc, saida = self.mover("K-1", "--de", "Em andamento", "--para", "Conferência")
        self.assertEqual(rc, 0, saida)
        self.assertIn("| K-1 | um |", self.secoes()["Code review (WIP 2)"])

    def test_sem_secao_nem_bloqueado_avisa_e_o_quadro_fica(self):
        antes = self.quadro.read_text(encoding="utf-8")
        rc, saida = self.mover("K-1", "--de", "Em andamento", "--para", "Sem credencial")
        self.assertEqual(rc, 0, saida)
        self.assertIn('movimento: aviso: "Sem credencial" sem seção no KANBAN.md e o quadro sem "Bloqueado"; a linha do cartão fica onde está', saida)
        self.assertEqual(self.quadro.read_text(encoding="utf-8"), antes)
        self.assertIn("| K-1 | Em andamento | Sem credencial |", self.arq.read_text(encoding="utf-8"))  # o histórico grava

    def test_quadro_por_link_nao_e_escrito(self):
        alvo = self.raiz / "alvo.md"
        alvo.write_text(self.quadro.read_text(encoding="utf-8"), encoding="utf-8")
        self.quadro.unlink()
        self.quadro.symlink_to(alvo)
        antes = alvo.read_text(encoding="utf-8")
        rc, saida = self.mover("K-1", "--de", "Em andamento", "--para", "Code review")
        self.assertEqual(rc, 0, saida)
        self.assertIn("movimento: aviso: KANBAN.md é link simbólico; quadro intacto", saida)
        self.assertEqual(alvo.read_text(encoding="utf-8"), antes)
        self.assertTrue(self.quadro.is_symlink())

    def test_trava_que_nao_abre_avisa_sem_derrubar(self):
        (self.raiz / ".forge").mkdir()
        (self.raiz / ".forge" / "run").write_text("não é pasta")
        antes = self.quadro.read_text(encoding="utf-8")
        rc, saida = self.mover("K-1", "--de", "Em andamento", "--para", "Code review")
        self.assertEqual(rc, 0, saida)
        self.assertIn("quadro intacto; o histórico foi gravado", saida)
        self.assertRegex(saida, r"aviso: \S*/\.forge/run: [^\[;]+; quadro intacto")  # o caminho e a causa, sem o [Errno n] (AE40, AE41)
        self.assertEqual(self.quadro.read_text(encoding="utf-8"), antes)

    def test_cartao_com_nome_de_cabecalho_ou_separador_nao_casa_a_moldura(self):  # A1 dos três pareceres do #875
        for cartao in ("ID", "id", "---"):
            with self.subTest(cartao=cartao):
                self.setUp()
                antes = self.quadro.read_text(encoding="utf-8")
                rc, saida = self.mover("--de", "—", "--para", "Code review", "--", cartao)  # `--`: o `---` chega ao subcomando
                self.assertEqual(rc, 0, saida)
                depois = self.quadro.read_text(encoding="utf-8")
                self.assertEqual(depois.count(CAB), antes.count(CAB))  # cabeçalho e separador de toda tabela intactos
                self.assertEqual(depois.replace(CAB, "").count("| K-"), 3)
                self.assertRegex(self.secoes()["Code review (WIP 2)"].split("\n")[4], rf"^\| {re.escape(cartao)} \| — \| — \| — \| ")

    def test_cartao_em_duas_secoes_recusa_sem_fundir(self):  # A2 do review; MOVIMENTO-ID-REPETIDO (v048): fundir perdia linhas
        self.quadro.write_text(trocar(self.quadro.read_text(encoding="utf-8"), "| K-3 | três |", "| K-1 | três |"), encoding="utf-8")
        antes = self.quadro.read_text(encoding="utf-8")
        rc, saida = self.mover("K-1", "--de", "Code review", "--para", "Pronto")
        self.assertEqual(rc, 1, saida)
        self.assertIn('cartão "K-1": ID em 2 linhas do KANBAN.md', saida)
        self.assertEqual(self.quadro.read_text(encoding="utf-8"), antes)  # as duas linhas ficam
        self.assertFalse(self.arq.exists())

    def test_linha_movida_tira_o_cartao_repetido_das_duas_secoes(self):  # A2 do review: defesa da função sem IO, que o
        # movimento só chama depois de recusar o ID repetido (a linha pode repetir entre a conferência e a escrita)
        texto = trocar(self.quadro.read_text(encoding="utf-8"), "| K-3 | três |", "| K-1 | três |")
        novo, aviso = fc.linha_movida(texto, "K-1", "Pronto", "2026-11-05T10:00:00+00:00", "—", {})
        self.assertIsNone(aviso)
        secoes = re.split(r"^## ", novo, flags=re.M)
        self.assertNotIn("| K-1 |", "".join(s for s in secoes if not s.startswith("Pronto")))
        self.assertEqual(novo.count("| K-1 | três |"), 1)  # a última linha achada é a que anda
        self.assertNotIn("| K-1 | um |", novo)

    def test_linha_movida_deixa_a_linha_que_vem_antes_da_primeira_secao(self):  # v052 E900.1860
        solta = "| K-1 | solta | p1 | forge:qa | 2026-11-01 | 2026-11-01 | — |\n"
        texto = trocar(self.quadro.read_text(encoding="utf-8"), "# Q\n", "# Q\n\n" + CAB + solta)
        novo, aviso = fc.linha_movida(texto, "K-1", "Pronto", "2026-11-05T10:00:00+00:00", "—", {})
        self.assertIsNone(aviso)
        self.assertIn(solta, novo)
        self.assertIn("| K-1 | um |", novo.split("\n## Pronto\n", 1)[1])

    def test_linha_movida_so_entra_depois_do_titulo_da_secao(self):  # v052 E900.1860: o nome da seção num item de lista não é a seção
        texto = trocar(self.quadro.read_text(encoding="utf-8"), "# Q\n", "# Q\n\n1. Pronto\n")
        novo, aviso = fc.linha_movida(texto, "K-1", "Pronto", "2026-11-05T10:00:00+00:00", "—", {})
        self.assertIsNone(aviso)
        self.assertTrue(novo.split("\n## Pronto\n", 1)[1].startswith(CAB + "| K-1 | um |"), novo)

    def test_quadro_com_utf8_invalido_nao_e_reescrito(self):  # A4 da segurança
        dados = trocar(self.quadro.read_bytes(), b"nota da se", b"nota \xff da se")
        self.quadro.write_bytes(dados)
        rc, saida = self.mover("K-1", "--de", "Em andamento", "--para", "Code review")
        self.assertEqual(rc, 0, saida)
        self.assertIn("movimento: aviso: KANBAN.md não é UTF-8 válido; quadro intacto", saida)
        self.assertEqual(self.quadro.read_bytes(), dados)

    def test_recusa_do_titulo_nao_lista_o_ponto_e_a_dos_outros_lista(self):  # A2 do QA: no --titulo o `·` vira `-`
        rc, saida = self.mover("K-1", "--de", "Em andamento", "--para", "Code review", "--titulo", "a;b")
        self.assertIn("movimento: --titulo vazio ou com `;`, `=`, `|`, controle", saida)
        rc, saida = self.mover("K-1", "--de", "Em andamento", "--para", "Code review", "--pedido", "a·b")
        self.assertIn("movimento: --pedido vazio ou com `;`, `=`, `·`, `|`, controle", saida)


class MovimentoVarios(unittest.TestCase):  # M2-MOVER-VARIOS e MOVIMENTO-ID-REPETIDO (v048 E14.1233): falha fechada, nada gravado
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.raiz = Path(self._tmp.name)
        self.quadro = self.raiz / "KANBAN.md"
        self.quadro.write_text("# Q\n\n## Em andamento\n" + CAB + "| K-1 | um | p1 | forge:qa | 2026-11-01 | 2026-11-01 | — |\n"
                               "| K-2 | dois | p1 | forge:qa | 2026-11-02 | 2026-11-02 | — |\n\n## Code review\n" + CAB +
                               "| K-3 | três | p2 | forge:qa | 2026-11-03 | 2026-11-03 | — |\n\n## Bloqueado\n\n## Pronto\n", encoding="utf-8")
        self.arq = self.raiz / "docs" / "kanban" / "historico.md"

    def mover(self, *args):  # ambiente limpo e Python isolado (AR-4, AR-5)
        env = {"PATH": "/usr/bin:/bin", "HOME": str(self.raiz / "home"), "LANG": "C.UTF-8"}
        r = subprocess.run([sys.executable, "-I", str(FERRAMENTA), "--raiz", str(self.raiz), "movimento", *args],
                           capture_output=True, text=True, env=env)
        return r.returncode, r.stdout + r.stderr

    def recusa(self, *args, trecho):
        antes = self.quadro.read_bytes()
        rc, saida = self.mover(*args)
        self.assertEqual(rc, 1, saida)
        self.assertIn(trecho, saida)
        self.assertIn("nada gravado", saida)
        self.assertEqual(self.quadro.read_bytes(), antes)  # nada movido
        self.assertFalse(self.arq.exists())  # nada gravado no histórico
        return saida

    def test_varios_cartoes_numa_chamada_movem_todos(self):
        rc, saida = self.mover("K-1", "K-2", "--de", "Em andamento", "--para", "Code review", "--motivo", "lote")
        self.assertEqual(rc, 0, saida)
        historico = self.arq.read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(historico), 4)
        self.assertRegex(historico[2], r"\| K-1 \| Em andamento \| Code review \| lote \|$")
        self.assertRegex(historico[3], r"\| K-2 \| Em andamento \| Code review \| lote \|$")
        em_andamento, revisao = self.quadro.read_text(encoding="utf-8").split("## Code review")
        self.assertNotIn("| K-", em_andamento)
        self.assertEqual([revisao.count(f"| {c} |") for c in ("K-1", "K-2", "K-3")], [1, 1, 1])

    def test_um_cartao_inexistente_entre_varios_falha_fechada(self):
        saida = self.recusa("K-1", "K-9", "--de", "Em andamento", "--para", "Pronto", trecho='cartão "K-9" fora do KANBAN.md')
        self.assertNotIn("K-1 |", saida)

    def test_varios_cartoes_novos_com_de_traco_nascem(self):  # `--de —` é o cartão novo: não precisa estar no quadro
        rc, saida = self.mover("N-1", "N-2", "--de", "—", "--para", "Pronto")
        self.assertEqual(rc, 0, saida)
        self.assertEqual(self.quadro.read_text(encoding="utf-8").split("## Pronto")[1].count("| N-"), 2)

    def test_um_cartao_inexistente_sozinho_segue_como_antes(self):  # o caminho de um cartão só não muda
        rc, saida = self.mover("K-9", "--de", "Em andamento", "--para", "Pronto")
        self.assertEqual(rc, 0, saida)

    def test_id_em_duas_secoes_recusa_sem_fundir(self):  # MOVIMENTO-ID-REPETIDO: o aviso vem antes, e nada se perde
        self.quadro.write_text(trocar(self.quadro.read_text(encoding="utf-8"), "| K-3 | três |", "| K-1 | três |"), encoding="utf-8")
        saida = self.recusa("K-1", "--de", "Code review", "--para", "Pronto", trecho='cartão "K-1": ID em 2 linhas do KANBAN.md')
        self.assertIn('"Em andamento", "Code review"', saida)

    def test_id_repetido_em_um_dos_varios_recusa_todos(self):
        self.quadro.write_text(trocar(self.quadro.read_text(encoding="utf-8"), "| K-3 | três |", "| k-2 | três |"), encoding="utf-8")
        self.recusa("K-1", "K-2", "--de", "Em andamento", "--para", "Pronto", trecho='cartão "K-2": ID em 2 linhas')

    def test_id_repetido_na_mesma_secao_nomeia_a_secao_uma_vez(self):  # A2 do review (c74e355): conta linhas, lista seções distintas
        self.quadro.write_text(trocar(self.quadro.read_text(encoding="utf-8"), "| K-2 | dois |", "| K-1 | dois |"), encoding="utf-8")
        self.recusa("K-1", "--de", "Em andamento", "--para", "Pronto", trecho='cartão "K-1": ID em 2 linhas do KANBAN.md ("Em andamento");')

    def test_linha_antes_da_primeira_secao_nao_conta_como_id_repetido(self):
        solta = "| K-1 | solta | p1 | forge:qa | 2026-11-01 | 2026-11-01 | — |\n"
        self.quadro.write_text(trocar(self.quadro.read_text(encoding="utf-8"), "# Q\n", "# Q\n\n" + CAB + solta), encoding="utf-8")
        rc, saida = self.mover("K-1", "--de", "Em andamento", "--para", "Code review")
        self.assertEqual(rc, 0, saida)

    def test_cartao_repetido_na_chamada_recusa(self):
        self.recusa("K-1", "k-1", "--de", "Em andamento", "--para", "Pronto", trecho="cartão repetido na chamada")

    def test_titulo_com_varios_cartoes_recusa(self):
        self.recusa("K-1", "K-2", "--de", "Em andamento", "--para", "Pronto", "--titulo", "t", trecho="--titulo vale para um cartão só")

    def test_bloqueado_sem_entrada_em_um_dos_varios_recusa_todos(self):  # K170 conferido para cada cartão antes de gravar
        self.arq.parent.mkdir(parents=True)
        cab = "| Data/hora | Cartão | De | Para | Motivo |\n|---|---|---|---|---|\n"
        self.arq.write_text(cab + "| 2026-10-20T09:00:00+00:00 | K-1 | Em andamento | Bloqueado | — |\n", encoding="utf-8")
        antes = self.arq.read_bytes()
        rc, saida = self.mover("K-1", "K-2", "--de", "Bloqueado", "--para", "Pronto")
        self.assertEqual(rc, 2, saida)
        self.assertIn('forge-check movimento "K-2"', saida)
        self.assertEqual(self.arq.read_bytes(), antes)

    def test_cartao_vazio_entre_varios_recusa(self):
        rc, saida = self.mover("K-1", " ", "--de", "Em andamento", "--para", "Pronto")
        self.assertEqual(rc, 1, saida)
        self.assertIn("não podem ser vazios", saida)
        self.assertFalse(self.arq.exists())

    def test_copia_sem_o_modulo_do_quadro_sai_com_2_e_nada_grava(self):  # v052 E900.1852: o comando mora em bin/forge_check_quadro.py
        copia, antes = self.raiz / "copia" / "bin", self.quadro.read_bytes()
        shutil.copytree(RAIZ / "bin", copia, ignore=shutil.ignore_patterns("forge_check_quadro.py", "__pycache__"))
        with mock.patch(f"{__name__}.FERRAMENTA", copia / "forge-check"):
            rc, saida = self.mover("K-1", "--de", "Em andamento", "--para", "Pronto")
        self.assertEqual((rc, saida), (2, "forge-check: bin/forge_check_quadro.py ausente ao lado do forge-check; nada feito\n"))
        self.assertEqual(self.quadro.read_bytes(), antes)
        self.assertFalse(self.arq.exists())


class MovimentoTopo(unittest.TestCase):  # MOVIMENTO-TOPO (v049 E1.960): `--topo` põe a linha no topo da tabela do destino
    mover = MovimentoVarios.mover  # ambiente limpo e Python isolado (AR-4, AR-5)

    def setUp(self):
        MovimentoVarios.setUp(self)
        self.quadro.write_text(trocar(
            self.quadro.read_text(encoding="utf-8"), "| K-3 | três | p2 | forge:qa | 2026-11-03 | 2026-11-03 | — |\n",
            "| K-3 | três | p2 | forge:qa | 2026-11-03 | 2026-11-03 | — |\n| K-4 | quatro | p2 | forge:qa | 2026-11-04 | 2026-11-04 | — |\n"),
            encoding="utf-8")

    def ids_em(self, secao):
        corpo = self.quadro.read_text(encoding="utf-8").split(f"## {secao}\n", 1)[1].split("\n## ", 1)[0]
        return [l.split("|")[1].strip() for l in corpo.split("\n") if l.startswith("| K-") or l.startswith("| N-")]

    def sem_hora(self, texto):
        return re.sub(ISO, "H", texto)

    def test_ataque1_topo_poe_o_cartao_antes_dos_dois_da_coluna(self):
        rc, saida = self.mover("K-1", "--de", "Em andamento", "--para", "Code review", "--topo")
        self.assertEqual(rc, 0, saida)
        self.assertEqual(self.ids_em("Code review"), ["K-1", "K-3", "K-4"])
        corpo = self.quadro.read_text(encoding="utf-8").split("## Code review\n", 1)[1].split("\n")
        self.assertEqual(corpo[:2], CAB.rstrip("\n").split("\n"))  # cabeçalho e separador antes da linha
        self.assertRegex(corpo[2], rf"^\| K-1 \| um \| p1 \| forge:qa \| 2026-11-01 \| {ISO} \| — \|$")

    def test_ataque2_sem_topo_a_linha_vai_ao_fim_byte_a_byte(self):
        antes = self.quadro.read_text(encoding="utf-8")
        rc, saida = self.mover("K-1", "--de", "Em andamento", "--para", "Code review")
        self.assertEqual(rc, 0, saida)
        linha = "| K-1 | um | p1 | forge:qa | 2026-11-01 | H | — |\n"
        esperado = trocar(
            trocar(antes, "| K-1 | um | p1 | forge:qa | 2026-11-01 | 2026-11-01 | — |\n", ""),
            "| K-4 | quatro | p2 | forge:qa | 2026-11-04 | 2026-11-04 | — |\n",
            "| K-4 | quatro | p2 | forge:qa | 2026-11-04 | 2026-11-04 | — |\n" + linha)
        self.assertEqual(self.sem_hora(self.quadro.read_text(encoding="utf-8")), esperado)

    def test_ataque3_destino_sem_tabela_ganha_a_tabela_com_topo(self):
        rc, saida = self.mover("K-1", "--de", "Em andamento", "--para", "Pronto", "--topo")
        self.assertEqual(rc, 0, saida)
        pronto = self.quadro.read_text(encoding="utf-8").split("## Pronto\n", 1)[1].split("\n")
        self.assertEqual(pronto[:2], CAB.rstrip("\n").split("\n"))
        self.assertRegex(pronto[2], r"^\| K-1 \| um \|")
        self.assertEqual(self.ids_em("Pronto"), ["K-1"])

    def test_ataque4_varios_com_topo_mantem_a_ordem_dada_antes_da_fila(self):
        rc, saida = self.mover("K-2", "K-1", "--de", "Em andamento", "--para", "Code review", "--topo")
        self.assertEqual(rc, 0, saida)
        self.assertEqual(self.ids_em("Code review"), ["K-2", "K-1", "K-3", "K-4"])

    def test_ataque5_historico_igual_com_e_sem_topo(self):
        linhas = []
        for extra in ((), ("--topo",)):
            self.setUp()
            rc, saida = self.mover("K-1", "--de", "Em andamento", "--para", "Code review", "--motivo", "m", *extra)
            self.assertEqual(rc, 0, saida)
            linhas.append(self.sem_hora(self.arq.read_text(encoding="utf-8")))
        self.assertEqual(linhas[0], linhas[1])
        self.assertIn("| H | K-1 | Em andamento | Code review | m |\n", linhas[1])

    def test_ataque6_cartao_em_duas_secoes_sai_de_todas_e_entra_no_topo_uma_vez(self):
        texto = trocar(self.quadro.read_text(encoding="utf-8"), "| K-2 | dois |", "| K-4 | dois |")
        novo, aviso = fc.linha_movida(texto, "K-4", "Code review", "2026-11-05T10:00:00+00:00", "—", {}, topo=0)
        self.assertIsNone(aviso)
        self.assertEqual(novo.count("| K-4 |"), 1)
        revisao = novo.split("## Code review\n", 1)[1].split("\n")
        self.assertRegex(revisao[2], r"^\| K-4 \| quatro \|")  # a última linha achada é a que anda
        self.assertRegex(revisao[3], r"^\| K-3 \|")

    def test_ataque7_topo_dentro_da_mesma_coluna_sobe_o_cartao(self):
        rc, saida = self.mover("K-4", "--de", "Code review", "--para", "Code review", "--topo")
        self.assertEqual(rc, 0, saida)
        self.assertEqual(self.ids_em("Code review"), ["K-4", "K-3"])

    def test_posicao_alem_das_linhas_para_no_fim_da_tabela(self):  # defesa da função sem IO: não invade a seção seguinte
        texto = self.quadro.read_text(encoding="utf-8")
        novo, _ = fc.linha_movida(texto, "K-1", "Code review", "2026-11-05T10:00:00+00:00", "—", {}, topo=9)
        revisao = novo.split("## Code review\n", 1)[1].split("\n")
        self.assertRegex(revisao[4], r"^\| K-1 \| um \|")
        self.assertEqual(revisao[5:7], ["", "## Bloqueado"])

class MovimentoNaMesmaColuna(unittest.TestCase):  # v052 E900.1963 (K24): a Obs. que havia não some quando o cartão não sai da coluna
    mover = MovimentoVarios.mover  # ambiente limpo e Python isolado (AR-4, AR-5)
    ids_em = MovimentoTopo.ids_em

    def setUp(self):
        MovimentoVarios.setUp(self)
        self.quadro.write_text(
            "# Q\n\n## Em andamento\n" + CAB + "| K-1 | um | p1 | forge:qa | 2026-11-01 | 2026-11-01 | depende do K-9 · PR #12 |\n"
            "| K-2 | dois | p1 | forge:qa | 2026-11-02 | 2026-11-02 | nota do dois |\n\n## Code review\n" + CAB +
            "| K-3 | três | p2 | forge:qa | 2026-11-03 | 2026-11-03 | — |\n\n## Bloqueado\n" + CAB +
            "| K-5 | cinco | p2 | forge:qa | 2026-11-05 | 2026-11-05 | espera o dono |\n\n## Pronto\n", encoding="utf-8")

    def obs(self, cartao):
        achadas = [l for l in self.quadro.read_text(encoding="utf-8").split("\n") if l.startswith(f"| {cartao} |")]
        self.assertEqual(len(achadas), 1, achadas)
        return achadas[0].strip("|").split("|")[6].strip()

    def na_mesma(self, *args, coluna="Em andamento"):
        rc, saida = self.mover(*args[:1], "--de", coluna, "--para", coluna, *args[1:])
        self.assertEqual(rc, 0, saida)
        self.assertNotIn("aviso", saida)
        return saida

    def test_motivo_novo_soma_a_obs_e_o_historico_grava_so_o_motivo(self):
        self.na_mesma("K-1", "--motivo", "reordenar")
        self.assertEqual(self.obs("K-1"), "reordenar · depende do K-9 · PR #12")
        self.assertRegex(self.arq.read_text(encoding="utf-8").splitlines()[-1], rf"^\| {ISO} \| K-1 \| Em andamento \| Em andamento \| reordenar \|$")

    def test_trecho_ja_escrito_nao_se_repete(self):
        self.na_mesma("K-1", "--motivo", "PR #12 · reordenar · reordenar")
        self.assertEqual(self.obs("K-1"), "PR #12 · reordenar · depende do K-9")
        self.na_mesma("K-1", "--motivo", "reordenar")
        self.assertEqual(self.obs("K-1"), "reordenar · PR #12 · depende do K-9")

    def test_trecho_so_parecido_com_o_escrito_entra(self):  # compara o trecho inteiro, não pedaço dele
        self.na_mesma("K-1", "--motivo", "PR #1")
        self.assertEqual(self.obs("K-1"), "PR #1 · depende do K-9 · PR #12")

    def test_sem_motivo_a_obs_nao_muda(self):
        self.na_mesma("K-1")
        self.assertEqual(self.obs("K-1"), "depende do K-9 · PR #12")

    def test_obs_vazia_recebe_so_o_motivo(self):
        for vazia in ("—", ""):
            with self.subTest(vazia=vazia):
                self.setUp()
                self.quadro.write_text(trocar(self.quadro.read_text(encoding="utf-8"), "2026-11-03 | — |", f"2026-11-03 | {vazia} |"), encoding="utf-8")
                self.na_mesma("K-3", coluna="Code review")
                self.assertEqual(self.obs("K-3"), vazia)
                self.na_mesma("K-3", "--motivo", "reordenar", coluna="Code review")
                self.assertEqual(self.obs("K-3"), "reordenar")

    def test_custo_fica_no_historico_e_nao_entra_na_obs(self):  # Bloqueado é parada: o histórico grava `custo do trecho`
        self.arq.parent.mkdir(parents=True)
        self.arq.write_text("| Data/hora | Cartão | De | Para | Motivo |\n|---|---|---|---|---|\n"
                            "| 2026-11-05T09:00:00+00:00 | K-5 | Em andamento | Bloqueado | — |\n", encoding="utf-8")
        self.na_mesma("K-5", coluna="Bloqueado")
        self.assertIn("| custo do trecho: lacuna |", self.arq.read_text(encoding="utf-8"))
        self.assertEqual(self.obs("K-5"), "espera o dono")
        self.na_mesma("K-5", "--motivo", "cobrado de novo", coluna="Bloqueado")
        self.assertEqual(self.obs("K-5"), "cobrado de novo · espera o dono")

    def test_formas_do_custo_fora_da_obs(self):
        for custo in ("custo do trecho: 10 tokens", "custo total: lacuna", "custo total: 10 tokens", "custo total: 10 tokens (2 trechos em lacuna)"):
            with self.subTest(custo=custo):
                novo, aviso = fc.linha_movida(self.quadro.read_text(encoding="utf-8"), "K-5", "Bloqueado", "2026-11-06T10:00:00+00:00", custo, {})
                self.assertIsNone(aviso)
                self.assertIn("| espera o dono |", novo)

    def test_topo_com_varios_cartoes_soma_a_obs_de_cada_um(self):
        rc, saida = self.mover("K-2", "K-1", "--de", "Em andamento", "--para", "Em andamento", "--motivo", "prioridade", "--topo")
        self.assertEqual(rc, 0, saida)
        self.assertEqual(self.ids_em("Em andamento"), ["K-2", "K-1"])
        self.assertEqual([self.obs("K-2"), self.obs("K-1")], ["prioridade · nota do dois", "prioridade · depende do K-9 · PR #12"])

    def test_vale_a_secao_da_linha_e_nao_o_de_escrito(self):
        rc, saida = self.mover("K-1", "--de", "Code review", "--para", "Em andamento", "--motivo", "volta")  # já estava lá
        self.assertEqual(rc, 0, saida)
        self.assertEqual(self.obs("K-1"), "volta · depende do K-9 · PR #12")
        rc, saida = self.mover("K-2", "--de", "Code review", "--para", "Code review", "--motivo", "entrou")  # estava em outra
        self.assertEqual(rc, 0, saida)
        self.assertEqual(self.ids_em("Code review"), ["K-3", "K-2"])
        self.assertEqual(self.obs("K-2"), "entrou")

    def test_entre_colunas_a_obs_segue_trocada_pelo_motivo(self):
        rc, saida = self.mover("K-1", "--de", "Em andamento", "--para", "Code review")
        self.assertEqual(rc, 0, saida)
        self.assertEqual(self.obs("K-1"), "—")

    def worktrees(self, *nomes):  # E900.1975: cartões do mesmo agente, WIP 1 por agente, cada um com o `worktree:` dado na Obs.
        (self.raiz / ".forge").mkdir()
        (self.raiz / ".forge" / "config.json").write_text('{"teto_agentes": 3}', encoding="utf-8")  # não depende da máquina
        self.quadro.write_text("# Q\n\n## Em andamento (WIP 1 por agente)\n" + CAB + "".join(
            f"| K-{n} | c | p1 | forge:qa | 2026-11-01 | 2026-11-01 | nota {n} · worktree: {nome} |\n" for n, nome in enumerate(nomes, 1)), encoding="utf-8")

    def kanban(self, rc_esperado):
        env = {"PATH": "/usr/bin:/bin", "HOME": str(self.raiz / "home"), "LANG": "C.UTF-8"}
        r = subprocess.run([sys.executable, "-I", str(FERRAMENTA), "--raiz", str(self.raiz), "kanban"], capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, rc_esperado, r.stdout + r.stderr)
        if rc_esperado:
            self.assertIn("`worktree: <nome>` distinto na Obs. de cada cartão (R-WIP)", r.stdout + r.stderr)

    def test_worktree_que_passa_a_repetir_e_recusado_pelo_kanban(self):  # S1 da segurança
        self.worktrees("a", "b")
        self.kanban(0)
        self.na_mesma("K-2", "--motivo", "worktree: a")
        self.kanban(1)
        self.assertEqual(self.obs("K-2"), "worktree: a · nota 2 · worktree: b")

    def test_worktree_corrigido_pelo_movimento_passa_no_kanban(self):  # S2 da segurança
        self.worktrees("a", "a")
        self.kanban(1)
        self.na_mesma("K-2", "--motivo", "worktree: b")
        self.kanban(0)

    def test_volta_ao_worktree_ja_escrito_vale_o_do_ultimo_motivo(self):  # só inverter a ordem não basta: o `a` já está na Obs.
        self.worktrees("a", "a")
        self.na_mesma("K-2", "--motivo", "worktree: b")
        self.kanban(0)
        self.na_mesma("K-2", "--motivo", "worktree: a")
        self.kanban(1)
        self.assertEqual(self.obs("K-2"), "worktree: a · worktree: b · nota 2")

    def test_dono_do_ultimo_motivo_e_o_do_painel(self):  # S3 do review
        self.quadro.write_text("# Q\n\n## Aguardando o dono\n" + CAB +
                               "| K-1 | um | p1 | forge:qa | 2026-11-01 | 2026-11-01 | dono: trava; origem: x |\n", encoding="utf-8")
        for motivo, classe in (("dono: main", "main"), ("dono: trava; origem: x", "trava")):  # o 2.º volta ao valor já escrito
            self.na_mesma("K-1", "--motivo", motivo, coluna="Aguardando o dono")
            self.assertEqual(fc.cartoes_do_painel(self.raiz, {"p1"}), [("Aguardando o dono", "K-1", classe)])


class MovimentoA03(unittest.TestCase):  # A03 (v052 E900.1969)
    mover = MovimentoVarios.mover  # ambiente limpo e Python isolado (AR-4, AR-5)

    def setUp(self):
        MovimentoVarios.setUp(self)
        self.base, self.raiz = self.raiz, self.raiz / "projeto"
        self.outra = self.base / "projeto-2"
        self.raiz.mkdir()
        self.outra.mkdir()
        self.quadro = self.quadro.rename(self.raiz / "KANBAN.md")
        self.pasta = self.raiz / "docs" / "kanban"

    def ligar(self, no, alvo):
        no.parent.mkdir(exist_ok=True)
        no.symlink_to(alvo)

    def confere_recusa(self, *args):
        antes = self.quadro.read_bytes()
        rc, saida = self.mover(*args)
        self.assertEqual(rc, 1, saida)
        self.assertIn("nada gravado: troque o link por uma pasta do projeto e repita", saida)
        self.assertNotIn("Traceback", saida)
        self.assertEqual(self.quadro.read_bytes(), antes)
        self.assertEqual(list(self.outra.iterdir()), [])
        self.assertFalse((self.raiz / ".forge").exists())

    def test_a03_recusa_sem_gravar(self):
        for no in (self.pasta.parent, self.pasta):
            for cartoes in (("K-1",), ("K-1", "K-2")):
                with self.subTest(no=no.name, cartoes=cartoes):
                    self.ligar(no, self.outra)
                    try:
                        self.confere_recusa(*cartoes, "--de", "Em andamento", "--para", "Code review")
                    finally:
                        no.unlink()

    def test_a03_recusa_sem_criar(self):
        self.ligar(self.pasta, self.base / "ausente")
        self.confere_recusa("K-1", "--de", "Em andamento", "--para", "Code review")
        self.assertFalse((self.base / "ausente").exists())

    def test_a03_segue_gravando(self):
        (self.raiz / "quadro").mkdir()
        self.ligar(self.pasta, self.raiz / "quadro")
        rc, saida = self.mover("K-1", "--de", "Em andamento", "--para", "Code review")
        self.assertEqual(rc, 0, saida)
        self.assertIn("| K-1 | Em andamento | Code review |", (self.raiz / "quadro" / "historico.md").read_text(encoding="utf-8"))

    def test_a03_segue_gravando_na_segunda_forma(self):
        real, self.raiz = self.raiz, self.base / "atalho"
        self.raiz.symlink_to(real)
        rc, saida = self.mover("K-1", "--de", "Em andamento", "--para", "Code review")
        self.assertEqual(rc, 0, saida)
        self.assertIn("| K-1 | Em andamento | Code review |", (self.pasta / "historico.md").read_text(encoding="utf-8"))
        self.assertNotIn("| K-1 |", self.quadro.read_text(encoding="utf-8").split("## Code review")[0])


class RegrasEmTexto(unittest.TestCase):
    def texto(self, rel):
        return (RAIZ / rel).read_text(encoding="utf-8")

    def test_fila_de_integracao_na_regra_e_no_tech_lead(self):
        for rel, trechos in (("docs/regras/R-FLUXO.md", ("os outros não esperam", "ordem de chegada", "forge-check sobreposicao")),
                             ("agents/tech-lead.md", ("Fila de integração", "ordem de chegada", "forge-check sobreposicao"))):
            for trecho in trechos:
                self.assertIn(trecho, self.texto(rel), rel)

    def test_jarvis_serializa_antes_de_disparar_e_registra_o_quadro(self):
        t = texto_do_jarvis(RAIZ)
        for trecho in ("bin/forge-check sobreposicao", "serializam", "forge-check movimento"):
            self.assertIn(trecho, t)

    def test_skill_do_quadro_manda_registrar_com_o_subcomando(self):
        t = self.texto("skills/kanban-scrum/SKILL.md")
        for trecho in ("forge-check movimento", "Aguardando o dono", "Sem credencial", "ISO 8601"):
            self.assertIn(trecho, t)

    def test_painel_do_dono_mantem_um_comando_um_efeito(self):
        """Sonda S1 do review (e59685d), refeita no CI: `python3 -m unittest tests.test_forge.RegrasInviolaveis.test_trechos_obrigatorios` no c43227bc
        caía porque a reescrita do painel trocou o invariante pela maiúscula; aqui, o trecho fica na linha do painel."""
        painel = self.texto("docs/regras/R-DECISAO.md").split('## Complemento: painel "Aguardando o dono"', 1)[1]
        self.assertIn("um comando, um efeito", painel.split("\n## ", 1)[0])



CABECALHO_FILA = "| ID | Cartão | Pedido | Responsável | Entrou | Na coluna desde | Obs. |\n|---|---|---|---|---|---|---|\n"
COLUNAS_FILA = ["Pronto para fazer (WIP 5)", "Em andamento (WIP 1 por agente)", "Pronto"]


class Fila(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="forge-fila-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.proc = self.tmp / "proc-falso"  # a carga da máquina real não pode mudar o resultado
        self.carga(0.1)

    def carga(self, load, nucleos=8, disponivel_kb=12582912):
        self.proc.mkdir(exist_ok=True)
        (self.proc / "loadavg").write_text(f"{load} 0.1 0.1 1/100 1\n", encoding="utf-8")
        (self.proc / "meminfo").write_text(f"MemTotal: 16777216 kB\nMemAvailable: {disponivel_kb} kB\n", encoding="utf-8")
        self.nucleos = nucleos

    def gravar(self, rel, texto):
        arq = self.tmp / rel
        arq.parent.mkdir(parents=True, exist_ok=True)
        arq.write_text(texto, encoding="utf-8")

    def quadro(self, **colunas):
        """colunas: pronto_para_fazer, em_andamento, pronto = lista de (cartão, pedido)."""
        texto = "# Quadro\n"
        for nome, chave in zip(COLUNAS_FILA, ("pronto_para_fazer", "em_andamento", "pronto")):
            texto += f"\n## {nome}\n{CABECALHO_FILA}"
            for cartao, pedido in colunas.get(chave, []):
                texto += f"| {cartao} | {cartao} | {pedido} | forge:tech-lead | 2026-10-21 | 2026-10-21 | |\n"
        self.gravar("KANBAN.md", texto)

    def pedido(self, id_, depende=None):
        linha = "" if depende is None else f"- **Depende de:** {depende}\n"
        self.gravar(f"docs/pedidos/{id_}.md", f"# Pedido {id_}\n\n- **Modo:** implementar\n{linha}\n## Escopo\n- E1. x\n")

    def teto(self, teto, agentes=0):
        self.gravar(".forge/config.json", json.dumps({"teto_agentes": teto}))
        self.gravar(".forge/run/agentes.json", json.dumps({"agentes": [
            {"id": f"a{i}", "tipo": "forge:dev", "descricao": "", "desde": time.time()} for i in range(agentes)]}))

    def rodar(self, *args, raiz=None):
        env = {**AMBIENTE, "FORGE_PROC": str(self.proc), "FORGE_NPROC": str(self.nucleos), "HOME": str(self.tmp / "home")}
        r = subprocess.run([sys.executable, str(FERRAMENTA), "--raiz", str(raiz or self.tmp), "fila", *args], capture_output=True, text=True, env=env)
        return r.returncode, r.stdout.splitlines()

    def test_t1_dependencia_fora_de_pronto_espera(self):
        self.quadro(pronto_para_fazer=[("C1", "p1")], em_andamento=[("C0", "p0")])
        self.pedido("p1", "p0")
        self.pedido("p0")
        rc, linhas = self.rodar()
        self.assertEqual(rc, 0)
        self.assertEqual(linhas[0], "espera: C1 (p1) | depende de p0 (coluna Em andamento)")
        self.assertTrue(linhas[-1].startswith("fila: 0 podem começar"), linhas)

    def test_t2_dependencia_em_pronto_pode_comecar(self):
        self.quadro(pronto_para_fazer=[("C1", "p1")], pronto=[("C0", "p0")])
        self.pedido("p1", "p0")
        self.pedido("p0")
        rc, linhas = self.rodar()
        self.assertEqual(rc, 0)
        self.assertEqual(linhas[0], "pode-comecar: C1 (p1)")
        self.assertTrue(linhas[-1].startswith("fila: 1 podem começar"), linhas)

    def test_t3_ciclo_espera(self):
        self.quadro(pronto_para_fazer=[("C1", "p1"), ("C2", "p2")])
        self.pedido("p1", "p2")
        self.pedido("p2", "p1")
        rc, linhas = self.rodar()
        self.assertEqual(rc, 0)
        self.assertEqual([l for l in linhas if l.startswith("espera:")],
                         ["espera: C1 (p1) | ciclo de dependências", "espera: C2 (p2) | ciclo de dependências"])
        self.assertTrue(linhas[-1].startswith("fila: 0 podem começar"), linhas)

    def test_t4_excedentes_do_teto_esperam(self):
        self.quadro(pronto_para_fazer=[("C1", "p1"), ("C2", "p2"), ("C3", "p3")])
        for p in ("p1", "p2", "p3"):
            self.pedido(p, "nenhum")
        self.teto(3, agentes=1)  # 2 vagas
        rc, linhas = self.rodar()
        self.assertEqual(rc, 0)
        self.assertEqual(linhas[:3], ["pode-comecar: C1 (p1)", "pode-comecar: C2 (p2)", "espera: C3 (p3) | teto"])
        self.assertEqual(linhas[-1], "fila: 2 podem começar, 2 vagas de 3 (1 ativos), 1 esperam")

    def test_t5_memoria_abaixo_do_piso_zera_as_vagas(self):
        """R-TETO-DISPONIBILIDADE: só a memória disponível (piso de 2 GB) zera as vagas; o load alto não."""
        self.quadro(pronto_para_fazer=[("C1", "p1")])
        self.pedido("p1", "nenhum")
        self.teto(3)
        self.carga(0.1, nucleos=4, disponivel_kb=1024 * 1024)
        rc, linhas = self.rodar()
        self.assertEqual(rc, 0)
        self.assertEqual(linhas[0], "espera: C1 (p1) | teto")
        self.assertEqual(linhas[-1], "fila: 0 podem começar, 0 vagas de 3 (0 ativos), 1 esperam")

    def test_t5b_load_alto_nao_zera_as_vagas(self):
        self.quadro(pronto_para_fazer=[("C1", "p1")])
        self.pedido("p1", "nenhum")
        self.teto(3)
        self.carga(50.0, nucleos=4)
        rc, linhas = self.rodar()
        self.assertEqual(rc, 0)
        self.assertEqual(linhas[0], "pode-comecar: C1 (p1)")

    def test_t6_sobreposicao_avisa_sem_bloquear(self):
        git(self.tmp, "init", "-q", "-b", "develop")
        self.gravar("base.txt", "base\n")
        git(self.tmp, "add", "base.txt")
        git(self.tmp, "commit", "-q", "-m", "base")
        for ramo in ("melhoria/p1", "melhoria/outra"):
            git(self.tmp, "switch", "-q", "-c", ramo, "develop")
            self.gravar("comum.txt", ramo)
            git(self.tmp, "add", "comum.txt")
            git(self.tmp, "commit", "-q", "-m", ramo)
        git(self.tmp, "switch", "-q", "develop")
        self.quadro(pronto_para_fazer=[("C1", "p1")])
        self.pedido("p1", "nenhum")
        rc, linhas = self.rodar()
        self.assertEqual(rc, 0)
        self.assertEqual(linhas[0], "pode-comecar: C1 (p1)")
        self.assertIn("aviso: C1 sobrepõe melhoria/outra: comum.txt", linhas)
        self.assertTrue(linhas[-1].startswith("fila: 1 podem começar"), linhas)

    def test_t7_pedido_sem_a_linha_avisa_e_trata_como_nenhum(self):
        self.quadro(pronto_para_fazer=[("C1", "p1")])
        self.pedido("p1")
        rc, linhas = self.rodar()
        self.assertEqual(rc, 0)
        self.assertIn("pode-comecar: C1 (p1)", linhas)
        self.assertIn("aviso: p1 sem Depende de", linhas)

    def test_agentes_ativos_vem_da_copia_principal_numa_worktree(self):
        principal, wt = self.tmp / "principal", self.tmp / "wt"
        principal.mkdir()
        git(principal, "init", "-q", "-b", "develop")
        (principal / "a.txt").write_text("a\n", encoding="utf-8")
        git(principal, "add", "a.txt")
        git(principal, "commit", "-q", "-m", "base")
        git(principal, "worktree", "add", "-q", "--no-track", "-b", "melhoria/x", str(wt))
        agentes = [{"id": f"a{i}", "tipo": "forge:dev", "descricao": "", "desde": time.time()} for i in range(2)]
        (principal / ".forge" / "run").mkdir(parents=True)
        (principal / ".forge" / "run" / "agentes.json").write_text(json.dumps({"agentes": agentes}), encoding="utf-8")
        (wt / ".forge").mkdir()
        (wt / ".forge" / "config.json").write_text(json.dumps({"teto_agentes": 3}), encoding="utf-8")
        self.tmp, original = wt, self.tmp
        try:
            self.quadro(pronto_para_fazer=[("C1", "p1")])
            self.pedido("p1", "nenhum")
            rc, linhas = self.rodar(raiz=wt)
        finally:
            self.tmp = original
        self.assertEqual(rc, 0)
        self.assertEqual(linhas[-1], "fila: 1 podem começar, 1 vagas de 3 (2 ativos), 0 esperam", linhas)

    def test_agentes_vigentes_contados_sem_config_na_raiz(self):
        principal, wt = self.tmp / "principal", self.tmp / "wt"
        principal.mkdir()
        git(principal, "init", "-q", "-b", "develop")
        (principal / "a.txt").write_text("a\n", encoding="utf-8")
        git(principal, "add", "a.txt")
        git(principal, "commit", "-q", "-m", "base")
        git(principal, "worktree", "add", "-q", "--no-track", "-b", "melhoria/x", str(wt))
        agentes = [{"id": f"a{i}", "tipo": "forge:dev", "descricao": "", "desde": time.time()} for i in range(2)]
        (principal / ".forge" / "run").mkdir(parents=True)
        (principal / ".forge" / "run" / "agentes.json").write_text(json.dumps({"agentes": agentes}), encoding="utf-8")
        self.tmp, original = wt, self.tmp
        try:
            self.quadro(pronto_para_fazer=[("C1", "p1")])
            self.pedido("p1", "nenhum")
            rc, linhas = self.rodar(raiz=wt)
        finally:
            self.tmp = original
        self.assertEqual(rc, 0)
        self.assertEqual(linhas[-1], "fila: 1 podem começar, 6 vagas de 8 (2 ativos), 0 esperam", linhas)

    def test_quadro_sem_as_colunas_avisa_qual_falta(self):
        self.gravar("KANBAN.md", f"# Quadro\n\n## Em andamento\n{CABECALHO_FILA}")
        rc, linhas = self.rodar()
        self.assertEqual(rc, 0)
        self.assertIn("aviso: o quadro não tem a coluna \"Pronto para fazer\"", linhas)
        self.assertIn("aviso: o quadro não tem a coluna \"Pronto\"", linhas)
        self.assertTrue(linhas[-1].startswith("fila: 0 podem começar"), linhas)

    def test_t8_sem_quadro(self):
        rc, linhas = self.rodar()
        self.assertEqual(rc, 0)
        self.assertEqual(len(linhas), 1)
        self.assertTrue(linhas[0].startswith("fila: ") and "não tem KANBAN.md" in linhas[0], linhas)
        self.assertFalse((self.tmp / "docs" / "kanban").exists())

    def test_saida_limitada_a_15_linhas_e_so_leitura(self):
        self.quadro(pronto_para_fazer=[(f"C{i}", f"p{i}") for i in range(30)])
        for i in range(30):
            self.pedido(f"p{i}", "nenhum")
        antes = sorted(p.relative_to(self.tmp).as_posix() for p in self.tmp.rglob("*") if p.is_file())
        rc, linhas = self.rodar()
        self.assertEqual(rc, 0)
        self.assertLessEqual(len(linhas), 15)
        self.assertTrue(linhas[-1].startswith("fila: "))
        self.assertEqual(antes, sorted(p.relative_to(self.tmp).as_posix() for p in self.tmp.rglob("*") if p.is_file()))

    def test_ajuda_sai_com_zero(self):
        r = subprocess.run([sys.executable, str(FERRAMENTA), "fila", "--help"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)


def secao(titulo, *cartoes):
    return f"## {titulo}\n| {' | '.join(fc.COLUNAS)} |\n|---|---|---|---|---|---|---|\n" + "".join(f"| {c} |\n" for c in cartoes)


fc = carregar("forge_check_do_quadro", FERRAMENTA)  # nome livre: forge_check_quadro é o do módulo de bin/ (v052 E900.1860)
NOTA = "# Quadro\n\n> nota do agile-coach: fica byte a byte\n\n"
QUADRO = NOTA + secao("Em andamento (WIP 1 por agente)", "K-1 | Da ponte | p-1 | forge:dev | 2026-09-01 | x | y",
                      "K-9 | Sem movimento | p-1 | forge:qa | 2026-09-01 | x | y", "K-3 | Ponte ruim | p-1 | forge:X Y | 2026-09-01 | x | y") + \
    "\ntexto entre tabelas | com barra\n\n" + secao("Code review (WIP 2)") + "\n" + secao("Pronto") + "\n" + secao("Bloqueado")
AGORA = datetime.datetime(2026, 11, 7, 12, 0, tzinfo=datetime.timezone.utc)


def mov(dias, cartao, para, motivo="—"):
    return [(AGORA - datetime.timedelta(days=dias)).isoformat(timespec="seconds"), cartao, "—", para, motivo]


class QuadroGerado(unittest.TestCase):
    """EST-M12, E3-1a: `montar_quadro` pura (C-3 a C-6; casos de abuso 6, 13 e 14; legítimo 7 do modelo de ameaças)."""
    def montar(self, *movimentos, quadro=QUADRO):
        texto, por_secao, avisos = fc.montar_quadro(quadro, [["Data/hora", "Cartão", "De", "Para", "Motivo"], ["---"] * 5, *movimentos], AGORA)
        return texto, {c[0]: (s, *c[1:]) for s, cs in por_secao.items() for c in cs}, avisos

    def test_coluna_e_a_do_ultimo_movimento_na_ordem_do_arquivo_nunca_por_hora(self):
        _, q, avisos = self.montar(mov(10, "k-1", "Code review"), mov(-400, "K-1", "Pronto"), mov(5, "K-1", "Em andamento", "voltou"),
                                   ["ontem", "K-1", "—", "Pronto", "x"], mov(31, "P-1", "Pronto"), mov(29, "P-2", "Pronto"))
        self.assertEqual(q.get("K-1"), ("Em andamento", "Da ponte", "p-1", "forge:dev", mov(10, "", "")[0][:10], mov(5, "", "")[0], "voltou"))
        self.assertEqual([q.get("P-1"), q.get("P-2", "")[0]], [None, "Pronto"])  # a janela do Pronto: 31 dias sai, 29 fica
        self.assertIn("linha do histórico fora da forma, ignorada: ontem", avisos)

    def test_marca_do_fim_vence_a_ponte_e_marca_fora_da_forma_e_ignorada_inteira(self):
        _, q, avisos = self.montar(mov(3, "K-1", "Em andamento", "a · atributos: titulo=Novo; pedido=p-2; responsavel=forge:qa"),
                                   mov(2, "K-1", "Em andamento", "b · atributos: responsavel=forge:X"),
                                   mov(1, "K-1", "Em andamento", "c · atributos: responsavel=forge:y · atributos: pedido=p-3"))
        self.assertEqual(q.get("K-1")[1:4] + q.get("K-1")[6:], ("Novo", "p-3", "forge:qa", "c · atributos: responsavel=forge:y"))
        self.assertIn("cartão K-1: marca de atributos fora da forma, ignorada", avisos)
        for ruim in ("responsavel=forge:a; responsavel=forge:b", "dono=forge:a", "pedido=../x", "responsavel=forge:X", "titulo=a\u200bb", "titulo=", "titulo=a=b"):
            self.assertEqual(fc.ler_marca("m · atributos: " + ruim), ("m", None, "marca de atributos fora da forma, ignorada"), ruim)

    def test_ponte_fora_de_id_resp_vira_travessao_e_cartao_sem_movimento_fica(self):
        _, q, avisos = self.montar(mov(1, "K-3", "Em andamento"))
        self.assertEqual([q.get("K-3", "")[3:4], q.get("K-9", "")[1:2], q.get("K-1", "")[3:4]], [("—",), ("Sem movimento",), ("forge:dev",)])
        self.assertEqual(avisos, ["cartão K-3: responsável da linha do quadro fora da forma; vira —", "cartão K-1 sem movimento no histórico; fica onde está",
                                  "cartão K-9 sem movimento no histórico; fica onde está", "cartão K-3 sem responsável válido"])

    def test_estado_sem_secao_aparece_com_estado_e_aviso(self):
        _, q, avisos = self.montar(mov(1, "R-1", "Review", "rv"), mov(1, "R-2", "Integração"), mov(90, "R-3", "Feito"), mov(1, "R-4", "Outro"))
        self.assertEqual({i: (q[i][0], q[i][6]) for i in q if i.startswith("R-")}, {"R-1": ("Code review", "estado: Review · rv"),
                         "R-2": ("Code review", "estado: Integração · —"), "R-3": ("Pronto", "estado: Feito · —"), "R-4": ("Bloqueado", "estado: Outro · —")})
        self.assertIn('cartão R-1: estado "Review" sem seção no quadro; posto em Code review', avisos)
        self.assertIsNone(self.montar(mov(1, "R-4", "Outro"), quadro=NOTA + secao("Pronto"))[0])

    def test_texto_fora_das_tabelas_igual_quadro_passa_no_kanban_e_regerar_da_o_mesmo(self):
        historico = [mov(2, "K-1", "Code review"), mov(1, "N-1", "Pronto", "ok · atributos: titulo=T; pedido=p; responsavel=forge:dev")]
        legitimo = trocar(QUADRO, "| K-3 | Ponte ruim | p-1 | forge:X Y | 2026-09-01 | x | y |\n", "")
        texto, _, _ = self.montar(*historico, quadro=legitimo)
        fora = lambda t: [l for l in t.split("\n") if not l.startswith("|")]  # noqa: E731
        self.assertEqual(fora(texto), fora(QUADRO))
        self.assertEqual(self.montar(*historico, quadro=texto)[0], texto)
        self.assertIn("| N-1 | T | p | forge:dev |", texto)
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "KANBAN.md").write_text(texto, encoding="utf-8")
            self.assertEqual(fc.cmd_kanban(Path(tmp)), [])

    def test_motivo_em_duas_celulas_nao_duplica_o_cartao_ao_regerar(self):  # A1 do review g2: as células a mais se juntam com /
        historico = [[*mov(1, "A-1", "Code review", "a"), "b · atributos: titulo=T; pedido=p; responsavel=forge:dev"]]
        texto = self.montar(*historico, quadro=trocar(QUADRO, "| K-3 | Ponte ruim | p-1 | forge:X Y | 2026-09-01 | x | y |\n", ""))[0]
        self.assertEqual([l.count("|") for l in texto.split("\n") if l.startswith("| A-1 | T | p | forge:dev |")], [8])  # uma vez, 7 colunas
        self.assertEqual(self.montar(*historico, quadro=texto)[0], texto)
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "KANBAN.md").write_text(texto, encoding="utf-8")
            self.assertEqual(fc.cmd_kanban(Path(tmp)), [])

    def test_quadro_por_coluna_corta_a_secao_como_colunas_do_quadro(self):  # C-6: a mesma função para os dois
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "KANBAN.md").write_text(secao("Pronto (develop)") + secao("Em andamento (WIP 3)"), encoding="utf-8")
            self.assertEqual([*fc.quadro_por_coluna(Path(tmp))], fc.colunas_do_quadro(Path(tmp))[:2])

    def test_proximo_ve_o_pedido_parado_em_secao_com_nota(self):  # C-6 no leitor: sem o corte, a coluna não casa ESPERAS_DO_PROXIMO
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "KANBAN.md").write_text(secao("Aguardando o dono (PA-6: resposta)", "K-1 | C | p-1 | forge:dev | 2026-09-01 | x | y"), encoding="utf-8")
            self.assertTrue(fc.pedido_em_coluna(Path(tmp), "p-1", fc.ESPERAS_DO_PROXIMO))

    def test_estados_antigos_vao_a_coluna_que_o_quadro_ja_lhes_da(self):  # adendo dos estados antigos; o resto segue em "Bloqueado"
        quadro = QUADRO + "\n" + secao("Entrada") + "\n" + secao("Pronto para fazer (WIP 5)")
        _, q, avisos = self.montar(mov(1, "E-1", "a fazer"), mov(1, "E-2", "Backlog"), mov(31, "E-3", "Pronto (develop)"), mov(1, "E-4", "Outro"), quadro=quadro)
        self.assertEqual({i: q[i][0] for i in q if i[0] == "E"}, {"E-1": "Pronto para fazer", "E-2": "Entrada", "E-3": "Pronto", "E-4": "Bloqueado"})
        self.assertIn('cartão E-3: estado "Pronto (develop)" sem seção no quadro; posto em Pronto', avisos)

    def test_quadro_gerado_dos_tres_estados_antigos_passa_no_kanban(self):  # C-6: o `--gerar` e o portão leem o mesmo quadro; Pronto para fazer dentro do limite
        with tempfile.TemporaryDirectory() as tmp:
            ATR = "x · atributos: titulo=T; pedido=p; responsavel=forge:dev"
            (Path(tmp) / "docs" / "kanban").mkdir(parents=True)
            Path(tmp, "KANBAN.md").write_text(NOTA + secao("Entrada") + secao("Pronto para fazer (WIP 5)") + secao("Pronto") + secao("Bloqueado"), encoding="utf-8")
            Path(tmp, "docs", "kanban", "historico.md").write_text("| Data/hora | Cartão | De | Para | Motivo |\n|---|---|---|---|---|\n" + "".join(
                f"| {' | '.join(m)} |\n" for m in (mov(1, "E-1", "a fazer", ATR), mov(1, "E-2", "Backlog", ATR), mov(1, "E-3", "Pronto (develop)", ATR))), encoding="utf-8")
            self.assertEqual(fc.cmd_kanban_gerar(Path(tmp))[1], 0)
            self.assertEqual(fc.cmd_kanban(Path(tmp)), [])
            self.assertIn("| E-1 |", Path(tmp, "KANBAN.md").read_text(encoding="utf-8").split("## Pronto para fazer")[1].split("## ")[0])


SEGREDO = "TOKEN=x\n" + QUADRO


class KanbanGerar(unittest.TestCase):
    """EST-M12, E3-1b: `kanban --gerar` (C-1, C-2, C-10, C-15; casos de abuso 1 a 4 e duas gerações iguais do modelo de ameaças)."""
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.raiz, self.fora = Path(self._tmp.name, "p"), Path(self._tmp.name, "segredo.md")
        self.kanban, self.hist = self.raiz / "KANBAN.md", self.raiz / "docs" / "kanban" / "historico.md"
        self.hist.parent.mkdir(parents=True)
        self.fora.write_text(SEGREDO, encoding="utf-8")
        self.kanban.write_text(trocar(QUADRO, "| K-3 | Ponte ruim | p-1 | forge:X Y | 2026-09-01 | x | y |\n", ""), encoding="utf-8")
        self.hist.write_text("| Data/hora | Cartão | De | Para | Motivo |\n|---|---|---|---|---|\n" + "".join(f"| {' | '.join(m)} |\n" for m in (
            mov(2, "K-1", "Code review"), mov(1, "N-1", "Em andamento", "ok · atributos: titulo=T; pedido=p; responsavel=forge:qa"))), encoding="utf-8")

    def recusa(self, causa):
        antes = self.kanban.read_bytes()
        linhas, rc = fc.cmd_kanban_gerar(self.raiz)
        self.assertEqual((rc, self.kanban.read_bytes(), self.fora.read_text(encoding="utf-8")), (1, antes, SEGREDO), causa)
        self.assertIn(causa, linhas[-1])

    def test_gera_do_historico_duas_vezes_igual_e_avisa_a_edicao_a_mao(self):  # C-15 e C-6 como aviso; legítimo 6
        rc, saida = checar(self.raiz, "kanban", "--gerar")  # o `kanban` sobre o quadro novo avisa K-9 e N-1 do mesmo agente sem worktree
        self.assertEqual((rc, "aviso: quadro editado fora do movimento: K-1, N-1" in saida, "forge:qa com 2 cartões" in saida), (0, True, True), saida)
        gerado = self.kanban.read_bytes()
        self.assertIn(b"| K-1 | Da ponte | p-1 | forge:dev |", gerado.split(b"## Code review")[1])
        linhas, rc = fc.cmd_kanban_gerar(self.raiz)
        self.assertEqual((rc, self.kanban.read_bytes(), "editado" in "\n".join(linhas)), (0, gerado, False))
        self.kanban.write_bytes(trocar(gerado, b"forge:dev | " + mov(2, "", "")[0][:10].encode(), b"forge:dev | 2000-01-01"))  # o título é da ponte
        self.assertIn("kanban --gerar: aviso: quadro editado fora do movimento: K-1", fc.cmd_kanban_gerar(self.raiz)[0])

    def test_link_grande_fifo_ou_ausente_recusa_com_o_quadro_e_o_alvo_intactos(self):  # C-1, C-5 sem "Bloqueado" e a trava sem seguir link; casos 1, 2 e 3
        for arq, causa, preparar in ((self.kanban, "sem a seção \"Bloqueado\"", lambda k: k.write_text(NOTA + secao("Pronto"), encoding="utf-8")),
                                     (self.hist, "é link simbólico", lambda h: h.symlink_to(self.fora)), (self.hist, "não existe", lambda h: None),
                                     (self.hist, "passa de", lambda h: h.write_bytes(b"|" * (fc.TETO_DA_TABELA + 1))),
                                     (self.hist, "não é arquivo regular", os.mkfifo), (self.kanban, "KANBAN.md: é link simbólico", lambda k: k.symlink_to(self.fora)),
                                     (self.raiz / ".forge" / "run" / "quadro.trava", "quadro.trava", lambda t: t.symlink_to(self.fora))):  # a pasta e a trava já existem
            arq.unlink(missing_ok=True)
            preparar(arq)
            self.recusa(causa)

    def test_temporario_exclusivo_e_apagado_em_erro(self):  # C-2; caso 4
        (self.raiz / ".KANBAN.tmp").symlink_to(self.fora)
        self.assertEqual(fc.cmd_kanban_gerar(self.raiz)[1], 0)
        with mock.patch.object(fc.os, "replace", side_effect=OSError(5, "falhou")):
            self.recusa("falhou")
        self.assertEqual([p.name for p in self.raiz.glob(".KANBAN.*")], [".KANBAN.tmp"])

    def test_trava_ocupada_recusa(self):  # C-10 no `--gerar`
        trava = self.raiz / ".forge" / "run" / "quadro.trava"
        trava.parent.mkdir(parents=True)
        with open(trava, "w") as f, mock.patch.object(fc, "ESPERA_DA_TRAVA_S", 0.3):
            fcntl.flock(f, fcntl.LOCK_EX)
            self.recusa("trava do quadro ocupada")

    def test_separador_alinhado_nao_conta_como_cartao_editado(self):  # AE2 (v0481 E10.5): o aviso usa o predicado único de cartão
        self.kanban.write_text(trocar(self.kanban.read_text(encoding="utf-8"), "|---|---|---|---|---|---|---|", "|:--|:--|:--|:--|:--|:--|:--|"),
                               encoding="utf-8")
        linhas, rc = fc.cmd_kanban_gerar(self.raiz)
        self.assertEqual(rc, 0, linhas)
        self.assertIn("kanban --gerar: aviso: quadro editado fora do movimento: K-1, N-1", linhas)  # só os cartões, sem `---` nem `ID`

if __name__ == "__main__":
    unittest.main()
