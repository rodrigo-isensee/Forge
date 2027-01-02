"""v052 E900.755 (BRIEF-GERAR-DEFEITOS, corte 1C): o brief só pede prova que quem o recebe consegue cumprir. No Forge, a prova da entrega
é a forma por pedido, só leitura, que lê o CI do PR, sem os logs do autor; fora dele, o brief diz como gravar cada log. O brief de parecer
prova o commit local, porque o revisor para nele, e a lista de checks fora traz os status de espera. Sem rede."""
import hashlib
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_pq_entrega_do_head as pq  # noqa: E402  (os módulos, não as classes: os testes deles não rodariam de novo aqui)
import test_pre_envio_brief as base  # noqa: E402
import test_selo_e_entrega as se  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
from test_forge import ambiente_limpo  # noqa: E402

COBRE = ("bin/forge-check",)
RAIZ = Path(__file__).resolve().parent.parent
fc = base.fc
COM_PR = base.LeOCiNoBrief.COM_PR
REVISOR = "forge:revisor-exemplo"
LOGS = ("--mutantes", "--pronto", "forge-mutantes-", "forge-pronto-")
ABRE, GRAVA = "git log -1 --format=head=%H > <log>", "(<comando>) >> <log> 2>&1 && echo rc=0 >> <log> || echo rc=1 >> <log>"
RECEITA = f"`{ABRE}` e, na chamada seguinte, `{GRAVA}`"


def linha_com(saida, trecho):
    achadas = [linha for linha in saida.splitlines() if trecho in linha]
    return achadas[0] if len(achadas) == 1 else f"{len(achadas)} linhas com {trecho!r}"


class ProvaDaEntrega(unittest.TestCase):
    setUp, gerar = base.Gerar.setUp, base.Gerar.gerar  # o mesmo pedido e o mesmo gh falso, sem herdar os testes do `Gerar`

    def test_no_forge_a_forma_por_pedido_sem_logs(self):
        for pr in (({}, None), COM_PR, (None, "sem gh")):
            with self.subTest(pr=pr):
                saida = self.gerar("codigo", "E1.1", pr=pr)
                self.assertIn("`forge-check entrega --pedido exemplo --branch melhoria/x --etapa codigo --so-leitura` · espera: rc=0", saida)
                self.assertEqual([log for log in LOGS if log in saida], [])
                self.assertEqual(saida.count(fc.PENDENTE_ATE_O_PR), 2 if pr[0] == {} else 0)

    def test_a_ferramenta_aceita_o_comando_do_brief(self):  # sem brief selado ela responde 1; opção recusada pelo argparse daria 2
        comando = re.search(r"`(forge-check entrega [^`]+)`", self.gerar("codigo", "E1.1")).group(1)
        r = subprocess.run([sys.executable, "-I", str(RAIZ / "bin" / "forge-check"), *shlex.split(comando)[1:], "--raiz", str(self.tmp)],
                           capture_output=True, text=True, env=ambiente_limpo(), cwd=self.tmp)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("nenhum brief selado e intacto do pedido", r.stdout)

    def test_pedido_fora_do_clone_leva_a_raiz(self):
        for forge, forma in ((True, "--pedido exemplo"), (False, "exemplo")):
            with self.subTest(forge=forge), mock.patch.object(fc, "pasta_fora_do_clone", return_value="/x/pedidos"):
                self.assertIn(f"`forge-check entrega {forma} --raiz-pedidos /x/pedidos --branch melhoria/x ", self.gerar("codigo", "E1.1", forge=forge))

    def test_fora_do_forge_diz_como_gravar_os_logs(self):
        saida = self.gerar("codigo", "E1.1", forge=False)
        self.assertEqual([log for log in LOGS if log not in saida], [])
        self.assertNotIn("--so-leitura", saida)
        self.assertIn(RECEITA, linha_com(saida, "- logs do PQ da entrega: "))

    def test_a_receita_e_a_das_stacks_e_a_ferramenta_aceita_o_log(self):
        for stack in ("python", "node-react"):
            self.assertIn(RECEITA, (RAIZ / "stacks" / stack / "pronto.md").read_text(encoding="utf-8"))
        self.assertIn(RECEITA, fc.COMO_GRAVAR_OS_LOGS)
        repo = Path(tempfile.mkdtemp(prefix="forge-receita-")).resolve()
        self.addCleanup(shutil.rmtree, repo, True)

        def git(*args):
            return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args], cwd=repo, check=True,
                                  capture_output=True, text=True, env=ambiente_limpo()).stdout.strip()
        git("init", "-q")
        git("commit", "-q", "--allow-empty", "-m", "c")
        for comando, aceito in (("echo Ran 3 tests", True), ("false", False), ("echo Ran 3 tests; false", False)):
            with self.subTest(comando=comando):
                for passo in (ABRE, GRAVA):
                    subprocess.run(["bash", "-c", passo.replace("<comando>", comando).replace("<log>", "p.log")], cwd=repo, env=ambiente_limpo())
                self.assertIs(fc.motivo_da_prova(repo / "p.log", git("rev-parse", "HEAD"), "pronto", {}) is None, aceito)


class ProvaDaVolta(pq.eb.Repo):
    ANTERIOR, volta = pq.Volta.ANTERIOR, pq.Volta.volta  # só o arnês: os casos dele rodam no módulo de origem

    def test_no_forge_a_volta_nao_pede_logs(self):
        saida = self.volta("src/app.py", True)
        self.assertIn("- PQ-2 (cmd, do autor): `forge-check entrega --pedido exemplo --branch melhoria/x --etapa codigo --so-leitura`", saida)
        self.assertEqual([log for log in LOGS if log in saida], [])
        self.assertIn("- PQ-3 (cmd, do autor): `bin/forge-mutante --cobertura", saida)
        self.assertIn(AutorNaoEsperaOCi.RELATE, linha_com(saida, "forge-check entrega "))

    def test_fora_do_forge_a_volta_diz_como_gravar(self):
        saida = self.volta("src/app.py", False)
        self.assertIn("- grave a rodada de mutantes em ", saida)
        self.assertIn(RECEITA, linha_com(saida, "- logs do PQ da entrega: "))


class AutorNaoEsperaOCi(unittest.TestCase):
    """ESPERAR-ESTADO-ESPERA, corte 1 (v052 E900.1222): no Forge, o autor entrega com o CI em curso; a conferência da entrega e o
    merge seguem exigindo o CI verde, e os guias dizem quem acompanha os checks."""
    setUp, gerar = base.Gerar.setUp, base.Gerar.gerar
    RELATE = "não espere o CI: relate `pendente: CI em curso`, não `não cumprido`, e entregue"
    GUIAS = ("skills/briefs-e-conferencia/autor-ate-o-merge.md", "skills/esperar-estado/SKILL.md")

    def test_no_forge_as_duas_provas_que_leem_o_ci_aceitam_a_pendencia(self):
        for pr in (({}, None), COM_PR, (None, "sem gh")):
            with self.subTest(pr=pr):
                saida = self.gerar("codigo", "E1.1", pr=pr)
                for prova in ("forge-check entrega ", "`gh pr checks <n>`"):
                    linha = linha_com(saida, prova)
                    self.assertIn(self.RELATE, linha)
                    self.assertIn("a sessão principal acompanha, o vermelho volta a você", linha)
                    self.assertIn("conferência e merge exigem o CI verde", linha)
                self.assertEqual(saida.count("CI em curso"), 2)

    def test_fora_do_forge_e_no_parecer_nada_muda(self):
        self.assertNotIn("CI em curso", self.gerar("codigo", "E1.1", forge=False))
        for etapa in fc.ETAPAS_DE_PARECER:
            with self.subTest(etapa=etapa):
                self.assertNotIn("CI em curso", self.gerar(etapa, "E1.4", destino=REVISOR, pr=COM_PR))

    def test_ci_em_curso_reprova_na_entrega_e_no_merge(self):
        head = "a" * 40
        pr = {"number": 9, "headRefOid": head, "baseRefName": "develop", "title": "feat(x): y", "state": "OPEN", "isDraft": False}
        for bucket, barra in (("pending", True), ("pass", False)):
            checks = [{"name": par.split("/", 1)[1].replace(" (*)", " (x)"), "bucket": "pass", "workflow": "CI"} for par in fc.JOBS_DO_AGREGADOR]
            checks.append({"name": "bateria (python 3.14)", "bucket": bucket, "workflow": "CI"})
            with self.subTest(bucket=bucket), mock.patch.object(fc, "gh_json", lambda raiz, *a: (pr if a[1] == "view" else checks, "")), \
                    mock.patch.object(fc, "checks_exigidos", return_value=([], None)), mock.patch.object(fc, "sha_do_commit", return_value=head):
                self.assertEqual([reprova for _, reprova in fc.prova_do_ci(self.tmp, "melhoria/x", head)], [barra])
                self.assertEqual(len(fc.checks_do_head(self.tmp, head, "melhoria/x")), int(barra))

    def test_os_guias_dizem_quem_acompanha(self):
        for guia in self.GUIAS:
            with self.subTest(guia=guia):
                regra = linha_com((RAIZ / guia).read_text(encoding="utf-8"), "`pendente: CI em curso`")
                self.assertIn("No Forge, o autor não espera o CI", regra)
                self.assertRegex(regra, r"(?i)a sessão principal acompanha .*em até 15 min.* devolve o vermelho ao mesmo autor")
        guia, skill = ((RAIZ / g).read_text(encoding="utf-8") for g in self.GUIAS)
        self.assertIn("A conferência da entrega e o merge seguem exigindo o CI verde", linha_com(guia, "`pendente: CI em curso`"))
        self.assertIn("salvo a regra 7", linha_com(skill, "6. **CI longo"))
        self.assertIn("autor no Forge: regra 7", linha_com(skill, "| `fim=teto` |"))


class ChecksEParecer(unittest.TestCase):
    setUp, gerar = base.Gerar.setUp, base.Gerar.gerar

    def test_os_status_de_espera_sao_os_que_a_entrega_nao_conta(self):
        citados = re.findall(r"`([^`]+)`", fc.STATUS_DE_ESPERA)
        self.assertEqual(citados, [c for c in fc.FORA_DA_ENTREGA if c not in fc.CHECKS_FORA_DA_LINHA_DO_CI])
        workflow = (RAIZ / ".github" / "workflows" / "espera.yml").read_text(encoding="utf-8")
        for status in citados:
            self.assertIn(f'CONTEXTO="{status}"', workflow)

    def test_cada_lista_traz_os_status_e_o_commit(self):
        codigo = linha_com(self.gerar("codigo", "E1.1", pr=COM_PR), "`gh pr checks <n>`")
        self.assertIn("no head entregue", codigo)
        self.assertIn(fc.STATUS_DE_ESPERA, codigo)
        for etapa in fc.ETAPAS_DE_PARECER:
            with self.subTest(etapa=etapa):
                saida = self.gerar(etapa, "E1.4", destino=REVISOR, pr=COM_PR)
                self.assertIn(f"`gh pr checks 7` no `Revisar-sha` ({fc.STATUS_DE_ESPERA})", saida)
                if etapa in fc.PORTOES_QUE_LEEM_O_CI:
                    self.assertIn(fc.STATUS_DE_ESPERA, linha_com(saida, "- G3 (PARECER-LE-O-CI)"))

    def test_o_parecer_prova_o_commit_local_e_o_autor_o_envio(self):
        for etapa in fc.ETAPAS_DE_PARECER:
            with self.subTest(etapa=etapa):
                saida = self.gerar(etapa, "E1.4", destino=REVISOR)
                self.assertNotIn("(push)", saida)
                self.assertIn("- PQ-N (sha): `git log -1 --format=%H` na sua cópia, o commit só do parecer, sem push; só se o envio foi seu, "
                              "`git ls-remote origin refs/heads/melhoria/x` igual a ele", saida)
        self.assertIn("- PQ-N (push): `git ls-remote origin refs/heads/melhoria/x` igual ao head local", self.gerar("codigo", "E1.1"))


# D3 (v052 E900.2036): (espera, a forma que o selo ensina, ou None se ele a aceita). O oráculo é o `ler_espera` da reexecução.
ESPERAS_DO_SELO = (
    ("rc=0", None), ("rc=0 e contém 'ok'", None), ("rc=0 e igual ''", None), ("rc=0 e linhas=0", None), ("rc=0 e linhas>=2", None),
    ("contém 'ok' e rc=0", None), ("rc=0 e contém 'ok' e linhas=1", None),
    ("contém 'ok'", "rc=0 e contém 'ok'"), ("igual 'ok'", "rc=0 e igual 'ok'"), ("linhas=1", "rc=0 e linhas=1"), ("linhas>=1", "rc=0 e linhas>=1"),
    ("contém 'ok' e linhas=1", "rc=0 e contém 'ok' e linhas=1"),
    ("contém ''", "rc=0"), ("rc=0 e contém ''", "rc=0"), ("rc=0 e linhas>=0", "rc=0"), ("rc=0 e contém 'ok' e linhas>=0", "rc=0"))


class EsperaDoSelo(se.Repositorio):
    """D3 (v052 E900.2036): o selo só aceita a espera que a reexecução das provas aceita, e ensina a forma certa."""
    PROVA = "- PQ-4 (cmd): `git rev-parse HEAD` · espera: {}\n"

    def reprovas(self, resto):
        return [texto for texto, reprova in fc.conferir_pq([f"- PQ-4 (cmd): `git rev-parse HEAD` · {resto}"])[0] if reprova]

    def test_o_selo_e_a_reexecucao_aceitam_as_mesmas_formas(self):
        script = fc.carregar_reexecutar_provas()
        for espera, certa in ESPERAS_DO_SELO:
            with self.subTest(espera):
                if certa is None:
                    script.ler_espera(espera)
                    self.assertEqual(self.reprovas(f"espera: {espera}"), [])
                    continue
                with self.assertRaises(script.Falha):
                    script.ler_espera(espera)
                script.ler_espera(certa)
                self.assertEqual(self.reprovas(f"espera: {espera}"),
                                 [f"forma: PQ-4 espera que a reexecução das provas recusa ({espera}); escreva `espera: {certa}` (R-PROVA)"])

    def test_a_nota_depois_da_espera_segue_aceita(self):  # o `brief gerar` a escreve
        for nota in (" · na sua cópia", ", rodado depois do commit", " (se couber)"):
            with self.subTest(nota):
                self.assertEqual(self.reprovas(f"espera: rc=0{nota}"), [])

    def test_sem_espera_nao_vale_a_saida_de(self):
        self.assertEqual(self.reprovas("a saída de git"), ["forma: PQ-4 sem espera"])

    def test_sem_o_script_o_selo_recusa(self):
        with mock.patch.object(fc, "carregar_reexecutar_provas", return_value=None):
            self.assertEqual(len(self.reprovas("espera: rc=0")), 1)

    def test_o_gerador_so_ensina_forma_aceita(self):
        rc, saida = self.rodar("brief", "gerar", "--pedido", "exemplo", "--destino", "forge:node-backend", "--branch", "melhoria/x",
                               "--etapa", "codigo")
        self.assertEqual(rc, 0, saida)
        formas = linha_com(saida, "- PQ-N (cmd): `<comando>` · espera: ").split("espera: ", 1)[1].split(" · ")[0].replace("=N", "=1").split(" | ")
        self.assertEqual(len(formas), 5)
        for forma in formas:
            with self.subTest(forma):
                self.assertEqual(self.reprovas(f"espera: {forma}"), [])

    def test_o_brief_novo_nao_sela_e_diz_a_forma_certa(self):
        self.brief(pq_extra=self.PROVA.format("contém 'abc'"))
        rc, saida = self.selar()
        self.assertEqual(rc, 1, saida)
        self.assertIn("escreva `espera: rc=0 e contém 'abc'` (R-PROVA)", saida)
        self.assertEqual(self.pedido(), se.PEDIDO)

    def conferir_ja_selado(self, espera):
        arq = self.brief(pq_extra=self.PROVA.format(espera))
        selo = f"- 2026-01-01 10:00: brief selado docs/briefs/{arq.name} {hashlib.sha256(arq.read_bytes()).hexdigest()}\n"
        self.gravar("docs/pedidos/exemplo.md", se.PEDIDO + selo)
        self.entregar()
        self.enviar()
        return self.rodar("entrega", "--pedido", "exemplo", "--branch", "melhoria/x", "--etapa", "codigo")

    def test_o_brief_ja_selado_com_a_forma_antiga_segue_cumprindo(self):
        rc, saida = self.conferir_ja_selado("linhas=1")
        self.assertEqual(rc, 0, saida)
        self.assertIn("prova: PQ-4 (cmd): ok", saida)

    def test_o_brief_ja_selado_que_diverge_segue_reprovando(self):
        rc, saida = self.conferir_ja_selado("igual 'nada'")
        self.assertEqual(rc, 1, saida)
        self.assertIn("prova: PQ-4 (cmd): diverge de 'igual 'nada''", saida)


class ProvaSoDeCd(se.Repositorio):
    """BRIEF-CONFERENCIA-ARTEFATOS-DO-GERADOR, ponto 3d (v052 E900.1901): a prova `cmd` que só troca de pasta passa sempre; o selo a recusa."""
    ENSINO = "é só `cd`: passa sempre e não prova nada; junte o `cd` e o comando na mesma prova, `cd <pasta> && <comando>` (R-PROVA)"
    SO_CD = ("`cd /tmp/exemplo`", "`cd`", "` cd  bin `", "`cd bin && cd ..`", "`cd bin; cd ..;`", "`cd bin &&`", "cd /tmp/exemplo",
             "`cd bin` e `git status`")
    COM_COMANDO = ("`cd bin && git status`", "`cd bin; git status`", "`cd bin || git status`", "`git status && cd bin`", "`git -C bin status`",
                   "`cd-exemplo bin`", "`cdrecord bin`", "na pasta `bin`, cd antes")

    def reprovas(self, linha):
        return [texto for texto, reprova in fc.conferir_pq([linha])[0] if reprova]

    def test_a_prova_que_so_troca_de_pasta_reprova_e_ensina(self):
        for prova in self.SO_CD:
            with self.subTest(prova):
                self.assertEqual(self.reprovas(f"- PQ-9 (cmd): {prova} · espera: rc=0"), [f"forma: PQ-9 {self.ENSINO}"])

    def test_cd_com_comando_e_prova_de_outro_tipo_passam(self):
        for prova in self.COM_COMANDO:
            with self.subTest(prova):
                self.assertEqual(self.reprovas(f"- PQ-9 (cmd): {prova} · espera: rc=0"), [])
        for tipo in sorted(set(fc.TIPOS_PROVA) - {"cmd", "arquivo"}):
            with self.subTest(tipo):
                self.assertEqual(self.reprovas(f"- PQ-9 ({tipo}): `cd bin`"), [])

    def test_o_selo_recusa_e_nao_grava(self):
        self.brief(pq_extra="- PQ-9 (cmd): `cd bin` · espera: rc=0\n")
        rc, saida = self.selar()
        self.assertEqual(rc, 1, saida)
        self.assertIn(f"forma: PQ-9 {self.ENSINO}", saida)
        self.assertEqual(self.pedido(), se.PEDIDO)

    def test_o_selo_aceita_cd_com_comando_e_texto_fora_do_pronto_quando(self):
        arq = self.brief(pq_extra="- PQ-9 (cmd): `cd bin && git status` · espera: rc=0\n")
        arq.write_text(se.trocar(arq.read_text(encoding="utf-8"), "Fazer X (E1).", "Fazer X (E1). Use `cd bin` numa chamada."), encoding="utf-8")
        rc, saida = self.selar()
        self.assertEqual(rc, 0, saida)
        self.assertNotEqual(self.pedido(), se.PEDIDO)


if __name__ == "__main__":
    unittest.main()
