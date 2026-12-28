"""FECHAR-DRYRUN-PEDIDO (v049 E1.4242): o `bin/forge-fechar --dry-run` de branch confere o pedido antes do passo 1, com a leitura do
`forge-check` da rodada real (`docs/pedidos/<pedido>.md` das raízes, inclusive a do `--raiz-pedidos`, ou o slug da branch com um pedido só
nos briefs). O nome da branch ou o pedido que não existe sai com 1, sem escrever nada, e a mensagem diz o próximo passo.

Reaproveita o ambiente de `test_fechar.Fechar` (repositório temporário, `gh` falso) com o `bin/forge-check` real, sem herdar os testes dele.
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar as base  # noqa: E402  (o módulo, não a classe: a classe seria coletada de novo aqui)

COBRE = ("bin/forge-fechar",)
RECUSA = "parou antes do passo 1 do --dry-run"
SEM_CRITERIO = "# pedido\n\n## Critério de pronto\n- tudo integrado\n\n## Histórico\n- 2026-12-28 08:00: aberto\n"


class FecharDryRunPedido(unittest.TestCase):
    tearDown, git, fechar = base.Fechar.tearDown, base.Fechar.git, base.Fechar.fechar
    chamadas, estado_do_repo = base.Fechar.chamadas, base.Fechar.estado_do_repo

    def setUp(self):
        base.Fechar.setUp(self)
        (self.tmp / "check").write_text(f'#!/usr/bin/env bash\necho "forge-check $*" >> "$REGISTRO"\n'
                                        f'exec "{sys.executable}" -I "{base.RAIZ / "bin" / "forge-check"}" "$@"\n', encoding="utf-8")
        self.contrib = self.tmp / ".forge-contrib"  # a pasta do usuário é o tmp: o pedido e o brief moram onde o Jarvis do Forge os guarda
        self.pedido(self.contrib, "real")

    def pedido(self, raiz, nome, texto=SEM_CRITERIO):
        (raiz / "docs" / "pedidos").mkdir(parents=True, exist_ok=True)
        (raiz / "docs" / "pedidos" / f"{nome}.md").write_text(texto, encoding="utf-8")

    def brief(self, pedido):
        (self.contrib / "docs" / "briefs").mkdir(parents=True, exist_ok=True)
        (self.contrib / "docs" / "briefs" / f"{pedido}-tech-lead-1.md").write_text(
            f"Pedido: {pedido}\nBranch: melhoria/x   Base: develop\n\n## Objetivo\nx\n", encoding="utf-8")

    def ensaio(self, pedido, *args):
        return self.fechar(pedido, "--ref", "melhoria/x", "--dry-run", *args)

    def assert_recusado(self, r):
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn(RECUSA, r.stderr)
        self.assertIn("rode de novo com o id do pedido", r.stderr)  # o próximo passo
        self.assertNotIn("[1]", r.stdout)
        self.assertFalse([c for c in self.chamadas() if not c.startswith(("forge-check criterios ", "forge-check parecer pedido "))])

    def assert_aceito(self, r):
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertNotIn(RECUSA, r.stderr)
        self.assertIn("[1]", r.stdout)
        self.assertIn("[7]", r.stdout)
        self.assertFalse([c for c in self.chamadas() if c.startswith(("forge-check pr ", "gh "))])

    def test_pedido_que_existe_e_aceito(self):
        self.assert_aceito(self.ensaio("real"))

    def test_pedido_com_criterio_ainda_sem_prova_e_aceito(self):  # o `criterios` sai com 1, e o pedido existe
        self.pedido(self.contrib, "real", SEM_CRITERIO.replace("- tudo", "- C-1: tudo"))
        self.assert_aceito(self.ensaio("real"))

    def test_nome_da_branch_no_lugar_do_pedido_e_recusado(self):
        self.brief("real")  # mesmo com o brief da branch: a rodada real não acha parecer com `pedido: melhoria/x`
        self.assert_recusado(self.ensaio("melhoria/x"))

    def test_pedido_que_nao_existe_e_recusado_e_nada_e_escrito(self):
        self.git("branch", "-D", "melhoria/x")  # sem a branch local, o ensaio a criaria: a recusa vem antes
        antes = (self.estado_do_repo(), self.git("status", "--porcelain"), sorted(self.contrib.rglob("*")))
        r = self.ensaio("reel")
        self.assertNotIn("criei a branch local", r.stdout)
        self.assertEqual((self.estado_do_repo(), self.git("status", "--porcelain"), sorted(self.contrib.rglob("*"))), antes)
        (self.tmp / "registro").write_text("\n".join(c for c in self.chamadas() if c.startswith("forge-check")))  # sem o `git branch -D` daqui
        self.assert_recusado(r)

    def test_a_rodada_real_tambem_para_com_os_mesmos_nomes(self):
        for nome in ("melhoria/x", "reel"):
            with self.subTest(nome=nome):
                r = self.fechar(nome, "--ref", "melhoria/x")
                self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
                self.assertIn("parou no passo 1", r.stderr)

    def test_caminho_do_arquivo_no_lugar_do_id_e_recusado(self):  # o forge-check acha o arquivo, mas nenhum parecer leva o caminho
        self.assert_recusado(self.ensaio("docs/pedidos/real.md"))

    def test_slug_da_branch_com_um_pedido_nos_briefs_e_aceito_como_no_passo_1(self):
        self.brief("real")
        self.assert_aceito(self.ensaio("x"))

    def test_slug_da_branch_sem_brief_ou_com_dois_pedidos_e_recusado(self):
        self.assert_recusado(self.ensaio("x"))
        self.brief("real")
        self.brief("outro")
        self.assert_recusado(self.ensaio("x"))

    def test_nome_errado_com_brief_da_branch_e_recusado(self):  # só o slug da própria branch passa pelos briefs
        self.brief("real")
        self.assert_recusado(self.ensaio("y"))

    def test_raiz_pedidos_vale_na_conferencia(self):
        outra = self.contrib / "outra pasta"
        self.pedido(outra, "de-fora")
        self.assert_recusado(self.ensaio("de-fora"))
        self.assert_aceito(self.ensaio("de-fora", "--raiz-pedidos", str(outra)))

    def test_raiz_pedidos_vale_para_o_slug_da_branch(self):
        outra, self.contrib = self.contrib / "outra", self.contrib / "outra"  # o brief só existe na pasta da opção
        self.pedido(outra, "de-fora")
        self.brief("de-fora")
        self.assert_recusado(self.ensaio("x"))
        self.assert_aceito(self.ensaio("x", "--raiz-pedidos", str(outra)))

    def test_raiz_pedidos_que_o_forge_check_recusa_para_com_o_motivo_dele(self):
        fora = self.tmp / "fora"
        self.pedido(fora, "real")
        r = self.ensaio("real", "--raiz-pedidos", str(fora))
        self.assert_recusado(r)
        self.assertIn("fora de ~/.forge-contrib", r.stderr)

    def test_forge_check_que_quebra_recusa(self):  # rc 1 sem a linha do pedido: o que não foi conferido não é aceito
        (self.tmp / "check").write_text("#!/usr/bin/env bash\necho quebrou\nexit 1\n", encoding="utf-8")
        r = self.ensaio("real")
        self.assert_recusado(r)
        self.assertIn("quebrou", r.stderr)

    def test_criterio_que_cita_a_frase_do_erro_nao_recusa_o_pedido(self):  # o texto do pedido não é a resposta do forge-check
        self.pedido(self.contrib, "real", SEM_CRITERIO.replace("- tudo", "- C-1: a mensagem (o arquivo do pedido não abre) aparece"))
        self.assert_aceito(self.ensaio("real"))

    def test_pasta_recusada_com_o_nome_da_resposta_nao_passa(self):  # o nome da pasta, citado na recusa, não é a resposta
        fora = self.tmp / "criterios: pedido real"
        self.pedido(fora, "real")
        r = self.ensaio("real", "--raiz-pedidos", str(fora))
        self.assert_recusado(r)
        self.assertIn("fora de ~/.forge-contrib", r.stderr)

    def test_resposta_so_vale_no_comeco_da_linha_e_com_o_codigo_dela(self):
        for texto, codigo in (("  print(criterios: pedido real)", 1), ("criterios: pedido real · 1 critérios", 3)):
            with self.subTest(texto=texto, codigo=codigo):
                (self.tmp / "check").write_text(f"#!/usr/bin/env bash\necho '{texto}'\nexit {codigo}\n", encoding="utf-8")
                self.assert_recusado(self.ensaio("real"))

    def test_limpar_no_ensaio_nao_confere_o_pedido(self):
        r = self.ensaio("reel", "--limpar")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(self.chamadas(), [])


if __name__ == "__main__":
    unittest.main()
