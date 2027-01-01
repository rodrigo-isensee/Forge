"""I-227 (v052 E900.1681): o `forge-check anotar` e o `entrega --pedido` de um pedido não são recusados pela linha protegida
de outro, o `docs/pedidos/pedido.md` que o hook usa como exemplo de destino. Todo o resto segue recusado: o próprio pedido de
exemplo (por link, caminho, maiúscula ou raiz trocada) e a linha em que o destino não está provado. O hook só lê os comandos;
o HOME, o projeto e os pedidos são descartáveis."""
import concurrent.futures
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(RAIZ / "hooks"), str(RAIZ / "tests")]
import conformidade  # noqa: E402
from ambiente_git import sem_manutencao  # noqa: E402

COBRE = ("hooks/conformidade.py", "hooks/conformidade.json")
HOOK = RAIZ / "hooks" / "conformidade.py"
SELO = "- 2026-11-09 10:00: brief selado docs/briefs/p-dev-1.md " + "a" * 64
LIVRE = "# Pedido\n\n## Histórico\n- 2026-10-30: aberto\n"
PROTEGIDO = LIVRE + SELO + "\n"
MOTIVO = "escrita pelo Bash em pedido.md"
NOTA = "--tipo historico --literal 'nota (do time); $5 & fim'"
ENTREGA = "--branch melhoria/x --etapa codigo"


class OutroPedido(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(os.path.realpath(tempfile.mkdtemp(prefix="forge-i227-")))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.casa, self.proj = self.tmp / "casa", self.tmp / "proj"
        self.controle = self.casa / ".forge-contrib"
        for raiz in (self.proj, self.controle):
            (raiz / "docs" / "pedidos").mkdir(parents=True)
        (self.proj / ".forge").mkdir()
        (self.proj / ".forge" / "versao").write_text("0.0.0\n", encoding="utf-8")
        self.git("init", "-q", "-b", "feature/x")
        self.pedido("pedido", PROTEGIDO)
        self.pedido("v1", LIVRE)

    def ambiente(self):
        return {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(self.casa), "LANG": "C.UTF-8",
                "TMPDIR": str(self.tmp), "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull}

    def git(self, *args):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args], cwd=self.proj, check=True,
                       env=sem_manutencao(self.ambiente()), capture_output=True, timeout=30)

    def pedido(self, nome, texto, raiz=None):
        arquivo = (raiz or self.proj) / "docs" / "pedidos" / f"{nome}.md"
        arquivo.write_text(texto, encoding="utf-8")
        return arquivo

    def rodar(self, comando, pasta=None, papel=None):
        evento = {"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": comando},
                  "tool_use_id": "toolu_1", "cwd": str(pasta or self.proj)}
        return subprocess.run([sys.executable, "-s", "-E", str(HOOK)], capture_output=True, text=True, timeout=60,
                              input=json.dumps({**evento, "agent_type": papel} if papel else evento), cwd=pasta or self.proj,
                              env={**self.ambiente(), "CLAUDE_PROJECT_DIR": str(self.proj)})

    def conferir(self, comandos, codigo, pasta=None, papel=None, motivo=MOTIVO):
        with concurrent.futures.ThreadPoolExecutor(max_workers=min(4, os.cpu_count() or 1)) as pool:
            saidas = list(pool.map(lambda comando: self.rodar(comando, pasta, papel), comandos))
        self.assertTrue(saidas)
        for comando, r in zip(comandos, saidas):
            with self.subTest(comando=comando):
                self.assertEqual(r.returncode, codigo, r.stderr)
                if codigo:
                    self.assertIn(motivo, r.stderr)

    def recusam(self, *comandos, **extra):
        self.conferir(comandos, 2, **extra)

    def liberam(self, *comandos, **extra):
        self.conferir(comandos, 0, **extra)

    def test_anotar_e_entrega_de_outro_pedido_seguem_livres(self):
        self.liberam(f"forge-check anotar --pedido v1 {NOTA}", f"forge-check anotar {NOTA} --pedido=v1",
                     f"forge-check entrega --pedido v1 {ENTREGA}", f"bin/forge-check anotar --pedido 'v1' {NOTA}",
                     "forge-check anotar --pedido v1 --tipo decisao --confere seguro --literal \"sim, pode\" --propagar",
                     f"forge-check anotar --ped v1 {NOTA}")

    def test_outro_pedido_com_linha_protegida_segue_livre_como_sem_o_exemplo(self):
        self.pedido("v1", PROTEGIDO)
        comandos = f"forge-check anotar --pedido v1 {NOTA}", f"forge-check entrega --pedido v1 {ENTREGA}"
        self.liberam(*comandos)
        (self.proj / "docs/pedidos/pedido.md").unlink()
        self.liberam(*comandos)

    def test_exemplo_protegido_na_pasta_de_controle_nao_barra_o_pedido_de_la(self):
        (self.proj / "docs/pedidos/pedido.md").unlink()
        self.pedido("pedido", PROTEGIDO, self.controle)
        self.pedido("v2", LIVRE, self.controle)
        self.liberam(f"forge-check anotar --pedido v2 {NOTA}", f"forge-check anotar --pedido v1 {NOTA}")
        self.recusam(f"forge-check anotar --pedido pedido {NOTA}")
        self.liberam(f"forge-check anotar --pedido v2 {NOTA}", pasta=self.controle)  # a pasta sem git

    def test_o_proprio_pedido_recusa_em_cada_forma(self):
        self.pedido("PEDIDO", LIVRE)  # onde maiúscula e minúscula são o mesmo arquivo, este é o protegido
        self.pedido("pedido", PROTEGIDO)
        inteiro = self.proj / "docs" / "pedidos" / "pedido.md"
        ids = ("pedido", "'pedido'", "PEDIDO", "docs/pedidos/pedido.md", "./docs/pedidos/../pedidos/pedido.md", str(inteiro),
               "../pedidos/pedido", "./v1", "docs/pedidos/v1.md", "''")
        self.recusam(*(f"forge-check anotar --pedido {i} {NOTA}" for i in ids), f"forge-check anotar --pedido=pedido {NOTA}",
                     *(f"forge-check entrega --pedido {i} {ENTREGA}" for i in ids))

    def test_raiz_trocada_recusa(self):
        self.recusam(f"forge-check --raiz . anotar --pedido pedido {NOTA}", f"forge-check --raiz . anotar --pedido v1 {NOTA}",
                     f"forge-check anotar --raiz {self.tmp} --pedido v1 {NOTA}", f"forge-check anotar --pedido v1 {NOTA} --raiz=x",
                     f"forge-check entrega --pedido v1 {ENTREGA} --raiz-pedidos {self.tmp}",
                     f"forge-check entrega --pedido v1 {ENTREGA} --raiz-p={self.tmp}")

    def test_pedido_repetido_recusa(self):
        self.recusam(f"forge-check anotar --pedido v1 --pedido pedido {NOTA}", f"forge-check anotar --pedido=v1 --ped=pedido {NOTA}",
                     f"forge-check entrega --pedido v1 {ENTREGA} --pedi pedido")

    def test_link_para_o_proprio_pedido_recusa(self):
        pasta = self.proj / "docs" / "pedidos"
        (pasta / "elo.md").symlink_to("pedido.md")
        os.link(pasta / "pedido.md", pasta / "duro.md")
        (pasta / "solto.md").symlink_to("v1.md")
        (pasta / "quebrado.md").symlink_to("nenhum.md")
        self.recusam(*(f"forge-check {sub} --pedido {nome} {resto}" for nome in ("elo", "duro", "solto", "quebrado")
                       for sub, resto in (("anotar", NOTA), ("entrega", ENTREGA))))

    def test_exemplo_que_e_link_para_o_outro_pedido_recusa(self):
        self.pedido("v1", PROTEGIDO)
        (self.proj / "docs/pedidos/pedido.md").unlink()
        (self.proj / "docs/pedidos/pedido.md").symlink_to("v1.md")
        self.recusam(f"forge-check anotar --pedido v1 {NOTA}", motivo="escrita pelo Bash em v1.md")

    def test_link_em_qualquer_das_raizes_recusa(self):
        (self.controle / "docs/pedidos/v1.md").symlink_to(self.proj / "docs/pedidos/pedido.md")
        self.recusam(f"forge-check anotar --pedido v1 {NOTA}")

    def test_link_na_copia_principal_recusa_a_partir_da_worktree(self):
        self.git("add", "docs", ".forge/versao")
        self.git("commit", "-q", "-m", "base")
        self.git("worktree", "add", "-q", "-b", "feature/y", str(self.tmp / "wt"))
        comando = f"forge-check anotar --pedido v1 {NOTA}"
        self.liberam(comando, pasta=self.tmp / "wt")
        (self.proj / "docs/pedidos/v1.md").unlink()
        (self.proj / "docs/pedidos/v1.md").symlink_to("pedido.md")
        self.recusam(comando, pasta=self.tmp / "wt")

    def test_copia_principal_desconhecida_recusa(self):
        (self.proj / ".git" / "commondir").write_text("../fora\n", encoding="utf-8")  # desvia a busca: o hook não a segue
        self.recusam(f"forge-check anotar --pedido v1 {NOTA}")

    def test_pedido_que_nao_existe_recusa(self):
        self.recusam(f"forge-check anotar --pedido nenhum {NOTA}", f"forge-check entrega --pedido nenhum {ENTREGA}")

    def test_linha_que_nao_e_um_comando_sozinho_recusa(self):
        certo = f"forge-check anotar --pedido v1 {NOTA}"
        self.recusam(f"ls; {certo}", f"cp a.md docs/pedidos/v1.md && {certo}",
                     f"ls\n{certo}", f"{certo} $X", f'{certo} "$X"', f"{certo} {{--pedido,pedido}}", f"{certo} --pedid*",
                     f"{certo} > nota.txt", f"{certo} | cat", f"env {certo}", f"HOME=/x {certo}", f'bash -c "{certo}"',
                     f"echo pedido | xargs {certo} --pedido")

    def test_so_o_forge_check_prova_o_destino(self):
        """A mesma linha, só com o programa trocado: o destino fica provado no `forge-check` e em nenhum outro."""
        restos = (f"anotar --pedido v1 {NOTA}", f"entrega --pedido v1 {ENTREGA}",
                  "anotar --pedido v1 --literal 'texto interno --raiz x --pedido pedido'")
        casos = [(programa, resto, "v1") for resto in restos
                 for programa in ("forge-check", "bin/forge-check", "'forge-check'", '"/opt/forge/bin/forge-check"')]
        casos += [(programa, resto, None) for resto in restos
                  for programa in ("outro", "'outro'", '"outro"', "/usr/bin/outro", "'./bin/outro'", "forge-check-2", "forge",
                                   "forge-check/outro", "X=1 forge-check", "env forge-check", "python3 bin/forge-check", "''")]
        for programa, resto, esperado in casos:
            with self.subTest(programa=programa, resto=resto):
                self.assertEqual(conformidade.outro_pedido_citado(f"{programa} {resto}"), esperado)

    def test_os_outros_subcomandos_que_gravam_no_pedido_recusam(self):
        self.recusam("forge-check brief selar docs/briefs/v1-dev-1.md", "forge-check brief selar x.md --pedido v1",
                     "forge-check arquivar-historico v1 --ate '2026-12-01 10:00'", "forge-check pedido fala v1 --gravar",
                     "forge-check pedido fala --pedido v1 --gravar")

    def test_escrita_sem_a_ferramenta_no_pedido_protegido_recusa(self):
        self.recusam("echo x >> docs/pedidos/pedido.md", "sed -i 1d docs/pedidos/pedido.md",
                     "forge-check transcricao anonimizar a.md docs/pedidos/pedido.md")

    def test_papel_sem_dono_do_pedido_segue_recusado(self):
        for papel in ("forge:dev", "forge:tech-lead"):
            self.recusam(f"forge-check anotar --pedido v1 {NOTA}", f"forge-check entrega --pedido v1 {ENTREGA}", papel=papel,
                         motivo="docs/pedidos")


if __name__ == "__main__":
    unittest.main()
