"""PUBLICADOS-GRAVAVEIS, conserto 3 (v052 E900.1063): o `forge-check parecer publicar` lê quem escreveu o parecer na pasta da máquina
(`hooks/_autoria.py`), gravada só pelo hook `conformidade`; a linha posta no `autoria.jsonl` da pasta de controle não vale para ele.

O hook roda de verdade num subprocesso e o `gh` é o falso de `test_forge_pareceres`; casa, pasta da máquina, sessão e clones são
temporários: o registro de quem roda a suíte não é lido nem gravado.

v052 E900.1694: o registro da máquina é gravado primeiro, a falha dele recusa, e nenhuma gravação que falha traz de volta o aprovado
anterior."""
import contextlib
import fcntl
import io
import os
import shutil
import signal
import sys
import threading
import types
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from apoio_carregar import carregar  # noqa: E402
from test_autoria_clone import OUTRO, REL, AutoriaDeClone  # noqa: E402
from test_forge_pareceres import PEDIDO, RAIZ, _autoria, parecer  # noqa: E402
from test_hooks import rodar  # noqa: E402
from trocar_texto import trocar  # noqa: E402

PORTOES = {"review": ("forge:tech-lead", "tech-lead"), "qa": ("forge:qa-engineer", "qa"),
           "revisao-devops": ("forge:devops-engineer", "devops"), "revisao-seguranca": ("forge:security-engineer", "seguranca")}
BUGS = "escopo: completo\nbugs_criticos: 0\nbugs_altos: 0\nbugs_medios: 0\nbugs_baixos: 0\ndata:"
SEM_REGISTRO = "autoria: sem registro de que o papel `tech-lead` gravou este texto"


class AutoriaNaMaquina(AutoriaDeClone):
    def projeto(self):
        """A sessão de projeto (`.forge/versao`) no commit do PR, com o `origin` dela."""
        proj = self.tmp / "proj"
        self.git(self.tmp, "clone", "-q", str(self.repo), str(proj))
        self.git(proj, "remote", "set-url", "origin", OUTRO)
        (proj / ".forge" / "run").mkdir(parents=True)
        (proj / ".forge" / "versao").write_text("0.5.0\n", encoding="utf-8")
        return proj

    def lugares(self):
        """(nome, cópia de onde se publica, base do registro, `raiz` do registro, sessão): o clone da área e a cópia principal."""
        proj = self.projeto()
        return (("clone da área", self.repo, self.controle.parent.parent, str(self.repo.resolve()), self.sessao),
                ("cópia principal do projeto", proj, proj, None, proj))

    def a_mao(self, base, texto, raiz):
        """A linha certa para o texto, posta por fora do hook no `autoria.jsonl` da pasta de controle."""
        with open(base / ".forge" / "run" / "autoria.jsonl", "a", encoding="utf-8") as f:
            f.write(self.linha(texto, raiz))

    def recusa(self, copia, arq):
        antes = self.postou()
        rc, saida = self.publicar(copia, arq)
        self.assertEqual(rc, 1, saida)
        self.assertIn(SEM_REGISTRO, saida)
        self.assertEqual(self.postou(), antes, "nada publicado")
        return saida

    def test_linha_a_mao_no_arquivo_antigo_nao_publica(self):
        texto = parecer(self.sha)
        for nome, copia, base, raiz, _ in self.lugares():
            with self.subTest(nome):
                self.a_mao(base, texto, raiz)
                self.recusa(copia, self.gravar(copia, texto))

    def test_o_hook_grava_nos_dois_registros_a_mesma_linha(self):
        for nome, copia, base, raiz, sessao in self.lugares():
            with self.subTest(nome):
                self.hook(self.gravar(copia), cwd=copia, sessao=sessao)
                antigo, = self.registros(base / ".forge" / "run")
                self.assertEqual((antigo["caminho"], antigo["papel"], antigo.get("raiz")), (REL, "tech-lead", raiz))
                self.assertEqual(_autoria.ler(base), [antigo | {"base": os.path.realpath(base)}])

    def test_cada_papel_publica_o_parecer_que_gravou(self):
        for tipo, (agente, papel) in PORTOES.items():
            with self.subTest(tipo):
                texto = parecer(self.sha, tipo=tipo)
                arq = self.repo / ".forge" / "pareceres" / PEDIDO / f"{tipo}.md"
                arq.parent.mkdir(parents=True, exist_ok=True)
                arq.write_text(trocar(texto, "data:", BUGS) if tipo == "qa" else texto, encoding="utf-8")
                self.hook(arq, cwd=self.repo, papel=agente)
                self.assertEqual(_autoria.ler(self.controle.parent.parent)[-1]["papel"], papel)
                rc, saida = self.publicar(self.repo, arq)
                self.assertEqual(rc, 0, saida)

    def test_a_linha_a_mao_depois_do_hook_nao_troca_o_autor(self):
        """O reprovado do papel é o último registro; a linha do aprovado antigo, posta à mão depois, não o traz de volta."""
        texto = parecer(self.sha)
        self.hook(self.gravar(self.repo, texto), cwd=self.repo)
        self.hook(self.gravar(self.repo, parecer(self.sha, "reprovado")), cwd=self.repo)
        self.a_mao(self.controle.parent.parent, texto, self.repo.resolve())
        self.recusa(self.repo, self.gravar(self.repo, texto))

    def test_parecer_em_curso_na_troca_diz_a_correcao_e_publica_regravado(self):
        """O registro feito antes da troca só está no arquivo antigo: recusa com a correção, e ela basta."""
        texto = parecer(self.sha)
        for nome, copia, base, raiz, sessao in self.lugares():
            with self.subTest(nome):
                self.a_mao(base, texto, raiz)
                arq = self.gravar(copia, texto)
                self.assertIn("Corrigir: o papel regrava o parecer com a ferramenta Write", self.recusa(copia, arq))
                self.hook(arq, cwd=copia, sessao=sessao)
                self.assertNotIn("autoria:", self.publicar(copia, arq)[1])

    def test_sem_a_pasta_da_maquina_recusa(self):
        arq = self.gravar(self.repo)
        self.hook(arq, cwd=self.repo)
        shutil.rmtree(self.maquina)
        self.assertEqual(len(self.registros()), 1, "o arquivo antigo segue lá")
        self.assertIsNone(_autoria.ler(self.controle.parent.parent))
        self.recusa(self.repo, arq)

    def hook_recusa(self, arq, cwd, sessao=None):
        """O hook sai com 2 e diz a causa e a correção inteiras, sem o corte da mensagem."""
        r = self.chamar("Write", {"file_path": str(arq)}, cwd, sessao=sessao)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn(f"R-REVIEW: {PEDIDO}/review.md: a autoria não foi gravada em ~/.forge/maquina", r.stderr)
        self.assertIn("regrave pelo Write", r.stderr)

    def volta_do_aprovado(self, copia, texto):
        """O texto aprovado de volta ao disco, sem o hook: não publica."""
        return self.recusa(copia, self.gravar(copia, texto))

    def test_a_pasta_da_maquina_recusada_recusa_com_a_causa(self):
        """A pasta aberta ao grupo não recebe registro: o hook recusa, o arquivo antigo é gravado e o publicar recusa."""
        self.maquina.mkdir(parents=True)
        self.maquina.chmod(0o750)
        arq = self.gravar(self.repo)
        self.hook_recusa(arq, self.repo)
        self.assertEqual((len(self.registros()), sorted(self.maquina.iterdir())), (1, []))
        self.assertIn("~/.forge/maquina tem de ser só do usuário (0700)", self.recusa(self.repo, arq))

    def test_falha_na_maquina_nao_traz_de_volta_o_aprovado(self):
        """O reprovado que a máquina não recebeu segue no arquivo antigo: o aprovado de antes não publica, e regravado, sim."""
        aprovado, reprovado = parecer(self.sha), parecer(self.sha, "reprovado")
        for nome, copia, _, _, sessao in self.lugares():
            with self.subTest(nome):
                self.hook(self.gravar(copia, aprovado), cwd=copia, sessao=sessao)
                (self.maquina / "autoria").chmod(0o750)
                self.hook_recusa(self.gravar(copia, reprovado), copia, sessao)
                (self.maquina / "autoria").chmod(0o700)
                self.volta_do_aprovado(copia, aprovado)
                arq = self.gravar(copia, aprovado)
                self.hook(arq, cwd=copia, sessao=sessao)
                self.assertNotIn("autoria:", self.publicar(copia, arq)[1])

    def test_trava_da_maquina_presa_recusa_no_prazo(self):
        """A espera da trava da máquina vence o prazo do hook: recusa, e o reprovado fica no arquivo antigo."""
        aprovado, proj = parecer(self.sha), self.projeto()
        autoria = self.em_processo(proj)
        autoria(self.gravar(proj, aprovado))
        arq, erros = self.gravar(proj, parecer(self.sha, "reprovado")), io.StringIO()
        with open(self.maquina / "autoria" / ".trava", encoding="utf-8") as trava:
            fcntl.flock(trava, fcntl.LOCK_EX)
            with self.assertRaises(SystemExit) as saida, contextlib.redirect_stderr(erros), self.vigia():
                autoria(arq)
        self.assertEqual(saida.exception.code, 2)
        self.assertIn("a autoria não foi gravada em ~/.forge/maquina", erros.getvalue())
        self.assertEqual((len(_autoria.ler(proj)), len(self.registros(proj / ".forge" / "run"))), (1, 2))
        self.volta_do_aprovado(proj, aprovado)

    def test_trava_da_maquina_presa_nao_impede_o_registro(self):
        """Com a trava da máquina presa, o hook grava os dois registros e sai com 0; o da máquina basta para o último parecer valer."""
        aprovado = parecer(self.sha)
        for nome, copia, base, _, sessao in self.lugares():
            with self.subTest(nome):
                self.hook(self.gravar(copia, aprovado), cwd=copia, sessao=sessao)
                antigo = base / ".forge" / "run" / "autoria.jsonl"
                so_o_aprovado = antigo.read_bytes()
                with open(self.maquina / "autoria" / ".trava", "rb") as trava:
                    fcntl.flock(trava, fcntl.LOCK_EX)
                    self.hook(self.gravar(copia, parecer(self.sha, "reprovado")), cwd=copia, sessao=sessao)
                self.assertEqual((len(_autoria.ler(base)), len(self.registros(antigo.parent))), (2, 2))
                antigo.write_bytes(so_o_aprovado)
                self.volta_do_aprovado(copia, aprovado)

    def test_prazo_vencido_antes_de_gravar_recusa_com_a_causa(self):
        """O hook num processo, com o prazo de produção e um `git` que passa dele ao achar a cópia principal: sai com 2 e diz a causa."""
        proj, lento = self.projeto(), self.tmp / "git-lento"
        lento.mkdir()
        (lento / "git").write_text("#!/bin/sh\nexec sleep 20\n", encoding="utf-8")
        (lento / "git").chmod(0o755)
        corpo = {"tool_name": "Write", "tool_input": {"file_path": str(self.gravar(proj))}, "agent_type": PORTOES["review"][0],
                 "hook_event_name": "PostToolUse", "tool_use_id": "toolu_1", "agent_id": "a1", "cwd": str(proj)}
        ambiente = {"HOME": str(self.tmp), "CLAUDE_PROJECT_DIR": str(proj), "FORGE_MAQUINA": str(self.maquina),
                    "PATH": f"{lento}{os.pathsep}{os.environ['PATH']}"}
        r = rodar("conformidade", corpo, proj, extra=ambiente, producao=True)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn(f"R-REVIEW: {PEDIDO}/review.md: a autoria não foi gravada em ~/.forge/maquina; o prazo do hook venceu", r.stderr)
        self.assertIn("regrave pelo Write", r.stderr)
        self.assertFalse(_autoria.ler(proj))

    def test_prazo_vencido_em_cada_passo_antes_de_gravar(self):
        """Ao achar a cópia principal, o arquivo antigo ainda recebe o reprovado, e o aprovado de antes não volta; nos passos de
        antes, só a recusa. O caminho que não é de parecer segue com o `executar`."""
        aprovado, proj, run = parecer(self.sha), self.projeto(), self.tmp / "proj" / ".forge" / "run"
        nota = proj / "nota.md"
        nota.write_text("x", encoding="utf-8")
        for passo, no_antigo in (("resolver", 1), ("raiz_do_parecer", 1), ("copia_principal", 2)):
            with self.subTest(passo):
                shutil.rmtree(run, ignore_errors=True)
                self.em_processo(proj)(self.gravar(proj, aprovado))
                erros, autoria = io.StringIO(), self.em_processo(proj, vence=passo)
                arq, atalho = self.gravar(proj, parecer(self.sha, "reprovado")), proj / f"{passo}.md"
                atalho.symlink_to(arq)  # só o caminho resolvido diz que é parecer
                with self.assertRaises(SystemExit) as saida, contextlib.redirect_stderr(erros):
                    autoria(arq if passo == "resolver" else atalho)
                self.assertEqual(saida.exception.code, 2)
                self.assertIn(f"{PEDIDO}/review.md: a autoria não foi gravada em ~/.forge/maquina; o prazo do hook", erros.getvalue())
                self.assertEqual(len(self.registros(run)), no_antigo)
        self.volta_do_aprovado(proj, aprovado)
        for fora in (nota, proj / "docs" / "reviews" / "nota.txt"):
            with self.subTest(fora.name), self.assertRaises(sys.modules["_comum"].PrazoVencido):
                self.em_processo(proj, vence="resolver")(fora)

    def test_so_o_parecer_que_existe_entra_no_registro(self):
        """O arquivo que não é `.md` na pasta de parecer e o parecer que não está no disco não geram registro."""
        proj = self.projeto()
        texto, sumido = proj / "docs" / "reviews" / "nota.txt", self.gravar(proj)
        sumido.unlink()
        texto.parent.mkdir(parents=True, exist_ok=True)
        texto.write_text("x", encoding="utf-8")
        self.em_processo(proj)(texto, sumido)
        self.assertFalse(_autoria.ler(proj))
        self.assertEqual(self.registros(proj / ".forge" / "run"), [])

    def test_falha_no_arquivo_antigo_nao_perde_o_reprovado(self):
        """O arquivo antigo, a trava ou a pasta dele trocados enquanto o papel reprova, e desfeitos depois: a máquina tem o reprovado."""
        aprovado, reprovado = parecer(self.sha), parecer(self.sha, "reprovado")
        trocas = {"link": lambda p: p.symlink_to(self.tmp / "nada"), "FIFO": os.mkfifo, "pasta": Path.mkdir}
        casos = [(n, alvo, t) for n, t in trocas.items() for alvo in ("run/autoria.jsonl", "run/.trava")]
        casos.append(("arquivo", "run", Path.touch))
        for nome, copia, base, _, sessao in self.lugares():
            for troca, alvo, trocar_por in casos:
                with self.subTest(nome, troca=troca, alvo=alvo):
                    self.hook(self.gravar(copia, aprovado), cwd=copia, sessao=sessao)
                    trocado, guardado = base / ".forge" / alvo, self.tmp / "guardado"
                    trocado.rename(guardado)
                    trocar_por(trocado)
                    self.hook(self.gravar(copia, reprovado), cwd=copia, sessao=sessao)
                    trocado.rmdir() if troca == "pasta" else trocado.unlink()
                    guardado.rename(trocado)
                    self.assertNotEqual(*[r["sha256"] for r in _autoria.ler(base)[-2:]])
                    self.volta_do_aprovado(copia, aprovado)

    def test_fifo_com_leitor_nao_recebe_o_registro(self):
        """Com leitor, o FIFO abre sem esperar: a linha não vai para ele."""
        for nome, copia, base, _, sessao in self.lugares():
            with self.subTest(nome):
                fifo = base / ".forge" / "run" / "autoria.jsonl"
                os.mkfifo(fifo)
                leitor = os.open(fifo, os.O_RDONLY | os.O_NONBLOCK)
                try:
                    self.hook(self.gravar(copia), cwd=copia, sessao=sessao)
                    self.assertEqual(os.read(leitor, 4096), b"")
                finally:
                    os.close(leitor)
                self.assertEqual(len(_autoria.ler(base)), 1)

    def test_falha_do_antigo_na_copia_principal_fica_no_erros_log(self):
        proj = self.projeto()
        (proj / ".forge" / "run" / "autoria.jsonl").mkdir()
        self.hook(self.gravar(proj), cwd=proj, sessao=proj)
        self.assertIn("IsADirectoryError", (proj / ".forge" / "run" / "erros.log").read_text(encoding="utf-8"))
        (self.maquina / "autoria").chmod(0o750)
        self.hook_recusa(self.gravar(proj), proj, proj)  # com as duas falhas, a recusa da máquina é a que sai

    def test_arquivo_antigo_que_nao_se_le_recusa(self):
        """Sem ler o arquivo antigo, não se sabe se há reprovado mais novo; sem ele, o da máquina basta."""
        arq, antigo = self.gravar(self.repo), self.controle / "autoria.jsonl"
        trocas = {"FIFO": os.mkfifo, "pasta": Path.mkdir, "bytes que não são UTF-8": lambda p: p.write_bytes(b"\xff\n")}
        for nome, trocar_por in trocas.items():
            with self.subTest(nome):
                self.hook(arq, cwd=self.repo)
                antigo.unlink()
                trocar_por(antigo)
                self.recusa(self.repo, arq)
                antigo.rmdir() if nome == "pasta" else antigo.unlink()
        rc, saida = self.publicar(self.repo, arq)
        self.assertEqual(rc, 0, saida)

    def test_reprovado_com_byte_invalido_supera_o_aprovado(self):
        aprovado = parecer(self.sha)
        self.hook(self.gravar(self.repo, aprovado), cwd=self.repo)
        arq = self.gravar(self.repo, parecer(self.sha, "reprovado"))
        arq.write_bytes(arq.read_bytes() + b"\xff\n")
        self.hook(arq, cwd=self.repo)
        self.assertEqual(len(_autoria.ler(self.controle.parent.parent)), 2)
        self.volta_do_aprovado(self.repo, aprovado)

    def test_aprovado_com_byte_invalido_nao_publica(self):
        """O texto que não é UTF-8 não casa com registro nenhum: não publica, como antes da v052 E900.1694."""
        arq = self.gravar(self.repo)
        arq.write_bytes(arq.read_bytes() + b"\xff\n")
        self.hook(arq, cwd=self.repo)
        self.recusa(self.repo, arq)

    @contextlib.contextmanager
    def presas(self, *travas):
        """As travas presas por outro; soltas em 8 s, para a espera sem prazo reprovar o teste em vez de o prender."""
        with contextlib.ExitStack() as abertas:
            arquivos = [abertas.enter_context(open(t, "a", encoding="utf-8")) for t in travas]
            for f in arquivos:
                fcntl.flock(f, fcntl.LOCK_EX)
            solta = threading.Timer(8, lambda: [fcntl.flock(f, fcntl.LOCK_UN) for f in arquivos])
            solta.start()
            try:
                yield
            finally:
                solta.cancel()
                solta.join()

    def test_trava_antiga_presa_nao_perde_o_registro_da_maquina(self):
        """O prazo do hook vence na trava do arquivo antigo: o registro da máquina já foi gravado."""
        proj = self.projeto()
        autoria, arq = self.em_processo(proj), self.gravar(proj)
        with self.presas(proj / ".forge" / "run" / ".trava"):
            with self.assertRaises(sys.modules["_comum"].PrazoVencido), self.vigia():
                autoria(arq)
        self.assertEqual(len(_autoria.ler(proj) or []), 1)

    def test_as_duas_travas_presas_recusam_sem_esperar(self):
        """O prazo do hook já venceu na trava da máquina: a do arquivo antigo, também presa, não cala a recusa."""
        proj, erros = self.projeto(), io.StringIO()
        autoria, run = self.em_processo(proj), proj / ".forge" / "run"
        autoria(self.gravar(proj))
        with self.presas(self.maquina / "autoria" / ".trava", run / ".trava"):
            with self.assertRaises(SystemExit) as saida, contextlib.redirect_stderr(erros), self.vigia():
                autoria(self.gravar(proj, parecer(self.sha, "reprovado")))
        self.assertEqual(saida.exception.code, 2)
        self.assertIn("a autoria não foi gravada em ~/.forge/maquina", erros.getvalue())
        self.assertEqual((len(_autoria.ler(proj)), len(self.registros(run))), (1, 1), "nenhuma das duas esperou a trava soltar")

    def test_dois_pareceres_com_a_trava_presa_nao_esperam_de_novo(self):
        """Depois da 1ª falha, o 2º parecer não espera a máquina, e os dois ficam no arquivo antigo."""
        proj, erros = self.projeto(), io.StringIO()
        autoria, arq = self.em_processo(proj), self.gravar(proj)
        autoria(arq)
        outro = arq.with_name("qa.md")
        outro.write_text(parecer(self.sha, tipo="qa"), encoding="utf-8")
        with self.presas(self.maquina / "autoria" / ".trava"):
            with self.assertRaises(SystemExit), contextlib.redirect_stderr(erros), self.vigia():
                autoria(arq, outro)
        self.assertIn("2 parecer(es) sem valor", erros.getvalue())
        self.assertEqual((len(_autoria.ler(proj)), len(self.registros(proj / ".forge" / "run"))), (1, 3))

    def conformidade(self):
        """O módulo do hook no processo do teste, para as falhas que o sistema de arquivos não dá a quem roda como root."""
        sys.path.insert(0, str(RAIZ / "hooks"))
        self.addCleanup(sys.path.remove, str(RAIZ / "hooks"))
        return carregar("conformidade_autoria_na_maquina", RAIZ / "hooks" / "conformidade.py")

    @contextlib.contextmanager
    def vigia(self):
        """O vigia de prazo do hook, com 3 s, menor que a espera da trava da máquina: a espera vira `PrazoVencido`."""
        with mock.patch.object(_autoria, "ESPERA_DA_TRAVA_S", 30), sys.modules["_comum"].vigia_de_prazo(3, signal.setitimer):
            yield

    def test_fifo_sem_leitor_nao_espera(self):
        """O FIFO no lugar do arquivo antigo ou da trava dele falha na hora, com o registro da máquina já gravado."""
        proj = self.projeto()
        autoria, arq = self.em_processo(proj), self.gravar(proj)
        for n, nome in enumerate(("autoria.jsonl", ".trava"), 1):
            with self.subTest(nome):
                fifo = proj / ".forge" / "run" / nome
                fifo.unlink(missing_ok=True)
                os.mkfifo(fifo)
                with self.assertRaises(OSError), self.vigia():
                    autoria(arq)
                fifo.unlink()
                self.assertEqual(len(_autoria.ler(proj)), n)

    def em_processo(self, proj, vence=None):
        """A `autoria` do hook na sessão do projeto `proj`, no processo do teste: recebe os pareceres gravados. `vence`: o passo em que
        o prazo do hook vence, uma vez só."""
        conf = self.conformidade()
        hook = sys.modules["_comum"].Hook("conformidade")
        hook.raiz, hook.entrada = proj, {"cwd": str(proj), "agent_type": "forge:tech-lead"}
        guarda = types.SimpleNamespace(resolver=lambda alvo, _: Path(os.path.realpath(alvo)), so_clone=False, papel="tech-lead")
        if vence:
            dono = {"resolver": guarda, "raiz_do_parecer": conf, "copia_principal": hook}[vence]
            efeito = mock.Mock(side_effect=sys.modules["_comum"].PrazoVencido)
            original = getattr(dono, vence)
            setattr(dono, vence, lambda *args: original(*args) if efeito.called else efeito())
        return lambda *arqs: conf.autoria(hook, guarda, [str(arq) for arq in arqs])

    def test_parecer_que_nao_se_le_supera_o_anterior(self):
        """O parecer existe e a leitura falha: o registro vai sem texto, e o aprovado de antes deixa de ser o último."""
        proj = self.projeto()
        autoria, arq = self.em_processo(proj), self.gravar(proj)
        autoria(arq)
        with mock.patch.object(Path, "read_text", side_effect=PermissionError):
            autoria(arq)
        self.assertEqual([bool(r["sha256"]) for r in _autoria.ler(proj)], [True, False])
        self.recusa(proj, arq)

    def test_sem_fcntl_nao_e_falha(self):
        """No Windows nativo não há registro da máquina nem publicar: o hook não recusa o parecer."""
        conf = self.conformidade()
        with mock.patch.dict(sys.modules, {"fcntl": None}):
            self.assertTrue(conf.gravar_na_maquina(self.tmp, {}))
        self.assertFalse(self.maquina.exists())


if __name__ == "__main__":
    unittest.main()
