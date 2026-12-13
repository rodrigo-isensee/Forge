"""GERADOR-BRIEF-SOBRE-BRANCH (v049 E1.1292), testes antes do código dos S-1 e S-2 do desenho E1.1288, com as condições C1 a C3 do
parecer prévio E1.1289. O campo `Sobre: <branch do PR aberto>` do cabeçalho do brief empilha o item sobre um PR ainda não mesclado:

- S-1: o `Sobre:` é lido e validado na conferência e no `brief selar` (forma da branch, existir em `origin`, não estar já na base);
  só reprova, nada gera. C1: nas etapas de branch inteira (pr, merge-integracao, pedido-de-merge-ao-dono) brief com `Sobre:` reprova.
- S-2: o Base-sha calculado parte de `origin/<Sobre>` (merge-base com a branch, ou a ponta dela se a branch ainda não nasceu); o selo
  não troca em silêncio esse Base-sha pelo da develop (o defeito central).

Ambiente (C3): repositório git temporário com remoto local, sem rede, HOME temporário, `gh` falso no PATH e ambiente sem `GH_*`/`GITHUB_*`
(AR-4). Os testes vermelhos na develop e8136320 levam `@vermelho(motivo)` (= `unittest.expectedFailure` com o motivo registrado): quando o
tech-lead implementa S-1 e S-2 o teste passa, a suíte acusa "unexpected success" e o `@vermelho` sai no mesmo commit. Os de controle
(sem `@vermelho`) passam hoje e guardam o que não pode mudar: o brief sem `Sobre:` e o `Sobre:` válido aceito.

S-1 implementado (E1.1801): as 4 marcas do S-1 saíram e entraram os casos da C8 (lista positiva `ETAPAS_COM_SOBRE`,
uma ocorrência só, na linha da `Branch:`). Fora destes testes (S-3 a S-5): `gerar --sobre`, a linha da cópia com `--base`, a volta e o relaxamento do `entrega`."""
import os
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gh_falso import com_gh_falso  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
import test_estado_da_branch as estado  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
FORGE_CHECK = RAIZ.joinpath("bin", "forge-check")
ARQUIVO = "docs/briefs/exemplo-dev-exemplo-1.md"
LINHA_DA_ENTREGA = ("- PQ-1 (cmd, do autor): `forge-check entrega exemplo --branch melhoria/b --base develop --base-sha {sha} "
                    "--etapa codigo` · espera: rc=0 · escopo\n")
BRIEF = ("Agente destino: forge:dev-exemplo\nPedido: exemplo\nTipo: codigo\n"
         "Branch: melhoria/b   Base: develop{sobre}   Base-sha: {sha}\nEtapa: {etapa}   Cobre: E1.1\n\n"
         "## Objetivo\nRecurso.\n\n## Ler\n- o pedido.\n\n## Entregar\n- Recurso (E1).\n\n## Fora do escopo\n"
         '- "E1.2 (revisor-exemplo): merge na develop." · outra etapa\n\n## Decisões e restrições\n- DECISÃO DO DONO (2026-01-01): "A".\n\n'
         "## Pronto quando\n- PQ-1 (push): `git ls-remote origin refs/heads/melhoria/b` igual ao head local.\n" + LINHA_DA_ENTREGA.replace("PQ-1", "PQ-2") +
         "\n## Relatório\nAté 8 linhas.\n")


def vermelho(motivo):
    """Vermelho na develop e8136320 pelo `motivo`: `expectedFailure` que guarda o motivo no próprio teste."""
    def marca(teste):
        teste.motivo_do_vermelho = motivo
        return unittest.expectedFailure(teste)
    return marca


def ambiente_limpo():
    """Sem `GH_*`/`GITHUB_*` herdados do CI (AR-4) e com o `gh` falso (sem rede) na frente do PATH."""
    env = {k: v for k, v in os.environ.items() if not k.startswith(("GH_", "GITHUB_"))}
    return com_gh_falso(env)


class Empilhado(estado.Repo):
    """develop (`base`) <- melhoria/p (commit `cp`, enviada) <- melhoria/b (commit `cb`, enviada); `origin/develop` fica na `base`."""

    def setUp(self):
        super().setUp()
        self.base = estado.git("merge-base", "origin/develop", "melhoria/x", cwd=self.repo)
        self.ramo("melhoria/p", "develop", {"src/p.py": "p\n"}, "p")
        self.cp = estado.git("rev-parse", "HEAD", cwd=self.repo)
        self.ramo("melhoria/b", "melhoria/p", {"src/b.py": "b\n"}, "b")
        self.cb = estado.git("rev-parse", "HEAD", cwd=self.repo)
        estado.git("fetch", "-q", "origin", cwd=self.repo)

    def ramo(self, nome, de, arquivos, mensagem):
        estado.git("switch", "-q", "--no-track", "-c", nome, de, cwd=self.repo)
        if arquivos:
            self.commitar(self.repo, arquivos, mensagem)
        estado.git("push", "-q", "origin", nome, cwd=self.repo)

    def rodar(self, *args, env=None):
        return super().rodar(*args, env=env or ambiente_limpo())

    def gravar(self, sha, sobre="melhoria/p", etapa="codigo"):
        campo = f"   Sobre: {sobre}" if sobre else ""
        arq = self.repo / ARQUIVO
        arq.parent.mkdir(parents=True, exist_ok=True)
        arq.write_text(BRIEF.format(sobre=campo, sha=sha, etapa=etapa), encoding="utf-8")
        return arq

    def selar(self, *extra):
        rc, saida, erro = self.rodar("brief", "selar", *extra, "--pedido", "exemplo", "--arquivo", ARQUIVO)
        return rc, saida + erro

    def linhas_do_sobre(self, saida):
        return [linha for linha in saida.splitlines() if "Sobre" in linha]


class S1ConferenciaDoSobre(Empilhado):
    """S-1 (CA: o campo `Sobre:` com forma válida é aceito; com forma inválida, inexistente ou já na base reprova)."""

    def test_controle_sem_sobre_nao_cita_sobre(self):  # CT-1: o brief de hoje não muda de comportamento
        self.gravar(self.base, sobre=None)
        _, saida = self.selar()
        self.assertEqual(self.linhas_do_sobre(saida), [], saida)

    def test_controle_sobre_valido_e_aceito(self):  # CT-2: P aberta e fora da develop, Base-sha na branch: nenhuma reprova do campo
        self.gravar(self.cp)
        _, saida = self.selar()
        self.assertEqual(self.linhas_do_sobre(saida), [], saida)
        self.assertNotIn("base:", saida)

    def test_forma_invalida_reprova(self):  # CT-3: fronteira = lista positiva BRANCH_DO_ITEM (AR-3: não só lista negativa)
        for sobre in ("-x", "develop", "melhoria/b", "feature/p", "melhoria/p;touch-x", "melhoria/P"):
            with self.subTest(sobre=sobre):
                self.gravar(self.cp, sobre=sobre)
                rc, saida = self.selar()
                self.assertEqual(rc, 1, saida)
                self.assertTrue(self.linhas_do_sobre(saida), f"nenhuma reprova cita o Sobre {sobre!r}:\n{saida}")

    def test_sobre_inexistente_em_origin_reprova(self):  # CT-4: A1/A5, fronteira = a ref remota existir
        self.gravar(self.cp, sobre="melhoria/fantasma")
        _, saida = self.selar()
        self.assertTrue(self.linhas_do_sobre(saida), saida)

    def test_sobre_ja_na_develop_reprova(self):  # CT-5: A3 offline, fronteira = P na base
        self.ramo("melhoria/q", "develop", None, "")  # enviada na ponta da develop: ancestral de origin/develop
        estado.git("fetch", "-q", "origin", cwd=self.repo)
        self.gravar(self.base, sobre="melhoria/q")
        _, saida = self.selar()
        self.assertTrue(self.linhas_do_sobre(saida), saida)

    def test_c1_etapa_de_branch_inteira_com_sobre_reprova(self):  # CT-6: C1, fronteira = pr/merge-integracao/pedido-de-merge-ao-dono
        for etapa in ("pr", "merge-integracao", "pedido-de-merge-ao-dono"):
            with self.subTest(etapa=etapa):
                self.gravar(self.cp, etapa=etapa)
                _, saida = self.selar()
                self.assertTrue(self.linhas_do_sobre(saida), f"etapa {etapa}: nenhuma reprova cita o Sobre:\n{saida}")

    def test_controle_c1_etapa_de_branch_inteira_sem_sobre_nao_cita_sobre(self):  # CT-7: a reprova da C1 é do campo, não da etapa
        for etapa in ("pr", "merge-integracao", "pedido-de-merge-ao-dono"):
            with self.subTest(etapa=etapa):
                self.gravar(self.base, sobre=None, etapa=etapa)
                _, saida = self.selar()
                self.assertEqual(self.linhas_do_sobre(saida), [], saida)

    def test_forma_reprova_pelo_ramo_da_forma(self):  # C3: a forma reprova mesmo com a ref em origin (fora de BRANCH_DO_ITEM ou do check-ref-format)
        self.ramo("feature/p", "melhoria/p", None, "")
        estado.git("fetch", "-q", "origin", cwd=self.repo)
        for sobre in ("feature/p", "melhoria/a..b"):
            with self.subTest(sobre=sobre):
                self.gravar(self.cp, sobre=sobre)
                rc, saida = self.selar()
                self.assertEqual(rc, 1, saida)
                self.assertTrue([linha for linha in self.linhas_do_sobre(saida) if "fora da forma" in linha], saida)

    def test_c8_sobre_fora_da_etapa_codigo_reprova(self):  # C8 (A7): lista positiva ETAPAS_COM_SOBRE; um caso por ramo de etapa
        for etapa in ("review", "seguranca", "qa", "ato-github", "etapa-futura"):
            with self.subTest(etapa=etapa):
                self.gravar(self.cp, etapa=etapa)
                rc, saida = self.selar()
                self.assertEqual(rc, 1, saida)
                self.assertTrue([linha for linha in self.linhas_do_sobre(saida) if "etapa" in linha], f"etapa {etapa}:\n{saida}")

    def test_c8_duas_ocorrencias_reprovam(self):  # C8 (A8): uma ocorrência só, na linha da Branch:
        casos = {"duas na linha": "melhoria/p   Sobre: melhoria/p", "segunda linha": "melhoria/p\nSobre: melhoria/p"}
        for caso, sobre in casos.items():
            with self.subTest(caso=caso):
                self.gravar(self.cp, sobre=sobre)
                rc, saida = self.selar()
                self.assertEqual(rc, 1, saida)
                self.assertTrue([linha for linha in self.linhas_do_sobre(saida) if "mais de uma vez" in linha], saida)

    def test_c8_sobre_fora_da_linha_da_branch_reprova(self):  # C8 (A8): o campo só vale na linha da Branch:
        arq = self.gravar(self.cp, sobre=None)
        arq.write_text(arq.read_text(encoding="utf-8").replace("Pedido: exemplo\n", "Pedido: exemplo   Sobre: melhoria/p\n"), encoding="utf-8")
        rc, saida = self.selar()
        self.assertEqual(rc, 1, saida)
        self.assertTrue([linha for linha in self.linhas_do_sobre(saida) if "fora da linha da Branch" in linha], saida)

    def test_sobre_sem_origin_da_base_reprova(self):  # ramo `origin/<Base:>` ausente: sem como provar que P está fora da base
        arq = self.gravar(self.cp)
        arq.write_text(arq.read_text(encoding="utf-8").replace("Base: develop", "Base: homolog"), encoding="utf-8")
        _, saida = self.selar()
        self.assertTrue([linha for linha in self.linhas_do_sobre(saida) if "origin/<Base:>" in linha], saida)


class S2BaseShaDoSobre(Empilhado):
    """S-2 (CA: o selo não troca em silêncio o Base-sha ancestral de `origin/<Sobre>` pelo da develop; `brief selar --sem-selar`)."""

    def base_sha_depois_do_selo(self, arq):
        self.assertEqual(self.selar("--sem-selar")[0], 0)
        return arq.read_text(encoding="utf-8")

    def test_controle_sem_sobre_o_selo_recalcula_o_base_sha_da_develop(self):  # CT-8: o comportamento de hoje fica
        arq = self.gravar(self.cp, sobre=None)
        texto = self.base_sha_depois_do_selo(arq)
        self.assertIn(f"Base: develop   Base-sha: {self.base}", texto)
        self.assertNotIn(self.cp, texto.split("## Objetivo")[0])

    @vermelho("S-2 não existe: `corrigir_derivados` recalcula pelo `origin/develop` e desfaz o Base-sha empilhado (o defeito central)")
    def test_selo_mantem_o_base_sha_ancestral_do_sobre(self):  # CT-9: Base-sha = cp (ponta de P, merge-base com B), nunca o da develop
        arq = self.gravar(self.cp)
        texto = self.base_sha_depois_do_selo(arq)
        self.assertIn(f"Sobre: melhoria/p   Base-sha: {self.cp}", texto)
        self.assertNotIn(self.base, texto)
        _, saida = self.selar("--sem-selar")
        self.assertNotIn("corrigido: Base-sha", saida)

    @vermelho("S-2 não existe: o Base-sha da develop digitado fica, sem ser recalculado a partir de `origin/<Sobre>`")
    def test_selo_calcula_o_base_sha_do_sobre_e_o_do_pq(self):  # CT-10: o digitado da develop vira o merge-base de P com B, e o --base-sha do PQ junto
        arq = self.gravar(self.base)
        texto = self.base_sha_depois_do_selo(arq)
        self.assertIn(f"Sobre: melhoria/p   Base-sha: {self.cp}", texto)
        self.assertIn(f"--base-sha {self.cp} ", texto)
        self.assertNotIn(self.base, texto)

    @vermelho("S-2 não existe: o merge-base de `origin/<Sobre>` com a branch não é calculado (P andou depois de B nascer)")
    def test_base_sha_e_o_merge_base_nao_a_ponta_atual_do_sobre(self):  # CT-11: fronteira = P andou; a trava `ordem merge-base/tip`
        estado.git("switch", "-q", "melhoria/p", cwd=self.repo)
        self.commitar(self.repo, {"src/p2.py": "p2\n"}, "p andou")
        estado.git("push", "-q", "origin", "melhoria/p", cwd=self.repo)
        estado.git("fetch", "-q", "origin", cwd=self.repo)
        arq = self.gravar(self.base)
        texto = self.base_sha_depois_do_selo(arq)
        self.assertIn(f"Sobre: melhoria/p   Base-sha: {self.cp}", texto)

    @vermelho("S-2 não existe: com a branch ainda por nascer o Base-sha é o `origin/develop`, não a ponta de `origin/<Sobre>`")
    def test_branch_por_nascer_parte_da_ponta_do_sobre(self):  # CT-12: fronteira = a branch ainda não existe (origin/<Sobre> de agora)
        arq = self.repo / ARQUIVO
        arq.parent.mkdir(parents=True, exist_ok=True)
        arq.write_text(BRIEF.format(sobre="   Sobre: melhoria/p", sha=self.base, etapa="codigo").replace("melhoria/b", "melhoria/nova"),
                       encoding="utf-8")
        texto = self.base_sha_depois_do_selo(arq)
        self.assertIn(f"Sobre: melhoria/p   Base-sha: {self.cp}", texto)


if __name__ == "__main__":
    unittest.main()
