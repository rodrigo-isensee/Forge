"""VEL-MERGE-AUTOMATICO (v049 E1.1888, P1 do desenho E1.1887): `forge-fechar --esperar-pareceres` espera os pareceres no passo 1 e
junta sozinho na develop quando os 3 estão completos no head conferido e o CI verde (resposta 1a do dono).

Um teste por ataque do desenho (seção 3): A1 o head só avança por commits de um pai que mudam só o parecer do pedido (i a vi); A2 o
parecer de outro commit segue ausente até o prazo; A3 o rótulo do dono não é esperado nem aplicado (código 6); A4 a base trocada no GitHub
durante a espera para; A5 o merge nunca leva --admin (o `gh` falso de `test_fechar` o recusa). Mais: violação que não é parecer ausente
para na hora, o passo 1 nunca passa o modo prévio do `pr` (PREVIO-vaza) e a opção não combina com --promover, --corte, --laco, --lote,
--limpar nem com base fora da origin/develop.

O `forge-check` falso acha o parecer como o real, pelo `pedido:` do frontmatter de um .md do topo da pasta fora README.md e _*, na árvore
do `--ref` (o nome real é o da branch sem o prefixo, `x.md`), com `branch:` igual à do `--ref` quando ele é uma branch daqui, lê
`parecer:` e `commit:` e imprime as violações com o texto do real: reprovado sai como `parecer: o último parecer não é aprovado`;
ausente (ou `commit:` diferente de $CODIGO) como `sem parecer para o pedido` ou, havendo só o de outra branch, `sem parecer da branch`.
A cada chamada k roda antes $ESTADO/acao_<k> (o autor que empurra na espera).
"""
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar as base  # noqa: E402  (o módulo, não a classe: a classe seria coletada de novo aqui)

CHECK_PARECERES = r'''#!/usr/bin/env bash
echo "forge-check $*" >> "$REGISTRO"
[ "$1" = pr ] || exit 0
ref=""
while [ $# -gt 0 ]; do case "$1" in --ref) ref="$2"; shift 2 ;; *) shift ;; esac; done
k=$(( $(cat "$ESTADO/completos" 2>/dev/null || echo 0) + 1 )); echo "$k" > "$ESTADO/completos"
[ ! -f "$ESTADO/acao_$k" ] || bash "$ESTADO/acao_$k" >> "$ESTADO/acoes.log" 2>&1
rc=0
# como o `branch_da_ref` real: a ref que é uma branch daqui dá o nome dela; um sha fica sem branch
b="${ref#refs/heads/}"; git rev-parse -q --verify "refs/heads/$b" >/dev/null || b=""
for par in reviews:review qa:qa security:revisao-seguranca; do
  pasta="${par%%:*}" tipo="${par#*:}" t="" do_pedido=""
  # como o real (`documentos`, o `pedido:` e o `branch:` do frontmatter): o parecer é o .md do topo da pasta, fora README.md e _*,
  # com `pedido: p1` e, com branch, `branch: <ela>`, seja qual for o nome
  for nome in $(git ls-tree --name-only "$ref:docs/$pasta" 2>/dev/null); do
    case "$nome" in README.md|_*) continue ;; esac
    texto="$(git cat-file -p "$ref:docs/$pasta/$nome" 2>/dev/null)" || continue
    case "$nome:$texto" in *.md:*$'\n'"pedido: p1"$'\n'*) do_pedido=1 ;; *) continue ;; esac
    case "$texto" in *$'\n'"branch: $b"$'\n'*) t="$texto" ;; *) [ -n "$b" ] || t="$texto" ;; esac
  done
  case "$t" in
    *"parecer: reprovado"*) echo "docs/$pasta/p1.md: parecer: o último parecer não é aprovado"; rc=1 ;;
    *"commit: $CODIGO"*) ;;
    *) if [ -n "$do_pedido" ] && [ -n "$b" ] && [ -z "$t" ]; then
         echo "docs/$pasta: $tipo: sem parecer da branch $b para o pedido \`p1\` (R-REVIEW)"
       else echo "docs/$pasta: $tipo: sem parecer para o pedido \`p1\` (R-REVIEW)"; fi
       rc=1 ;;
  esac
done
exit "$rc"
'''
ESPERA = ("--esperar-pareceres", "--espera", "20")


class EsperarPareceres(unittest.TestCase):
    setUp_base, tearDown, git, fechar = base.Fechar.setUp, base.Fechar.tearDown, base.Fechar.git, base.Fechar.fechar
    chamadas, merges = base.Fechar.chamadas, base.Fechar.merges

    def setUp(self):
        self.setUp_base()
        (self.tmp / "check").write_text(CHECK_PARECERES, encoding="utf-8")
        self.codigo = self.git("rev-parse", "melhoria/x")
        self.autor = self.tmp / "autor"
        self.git("clone", "-q", "-b", "melhoria/x", str(self.remoto), str(self.autor), cwd=self.tmp)

    def parecer(self, pasta, veredito="aprovado", pedido="p1", commit=None, nome="x", branch="melhoria/x"):
        """O parecer como o real: docs/<pasta>/<branch sem o prefixo>.md (`nome`), com o pedido e a branch no frontmatter."""
        return (f"mkdir -p docs/{pasta} && printf -- '---\\npedido: {pedido}\\nbranch: {branch}\\nparecer: {veredito}\\n"
                f"commit: {commit or self.codigo}\\n---\\n' > docs/{pasta}/{nome}.md\n")

    def acao(self, k, *passos, enviar="git push -q origin HEAD:melhoria/x"):
        """Na k-ésima chamada completa do forge-check, o autor faz os passos na cópia dele, commita e envia."""
        (self.estado / f"acao_{k}").write_text(f"set -e\ncd '{self.autor}'\n{''.join(passos)}git add -A\n"
                                               f"git commit -qm passo-{k}\n{enviar}\n", encoding="utf-8")

    def rodar(self, *extra):
        return self.fechar("p1", "--ref", "melhoria/x", *ESPERA, *extra, CODIGO=self.codigo)

    def assert_parou_sem_merge(self, r, frase):
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn(frase, r.stderr)
        self.assertEqual(self.merges(), [])
        self.assertFalse([c for c in self.chamadas() if c.startswith(("gh pr create", "gh pr ready"))])

    def head_do_autor(self):
        return self.git("rev-parse", "HEAD", cwd=self.autor)

    # A1 (i) e A5: cada parecer chega num commit só dele; o conferido avança e o merge sai preso ao head final, sem --admin nem --auto
    # (o nome real é o da branch sem o prefixo, x.md, com o pedido no frontmatter; o <pedido>.md segue aceito)
    def test_a1_i_pareceres_em_commits_avancam_e_juntam_no_head_novo(self):
        for nome in ("x", "p1"):
            with self.subTest(nome=nome):
                self.setUp()
                self.acao(1, self.parecer("reviews", nome=nome))
                self.acao(2, self.parecer("qa", nome=nome))
                self.acao(3, self.parecer("security", nome=nome))
                r = self.rodar()
                self.assertEqual(r.returncode, 0, r.stderr + r.stdout + (self.estado / "acoes.log").read_text())
                final = self.head_do_autor()
                self.assertNotEqual(final, self.codigo)
                self.assertEqual(self.merges(), [f"gh pr merge melhoria/x --merge --match-head-commit {final}"])
                self.assertEqual(r.stdout.count("avançou só com parecer do pedido"), 3, r.stdout)
                self.assertFalse([c for c in self.chamadas() if "--admin" in c or "--auto" in c or "recusado" in c])

    def test_a1_ii_commit_de_codigo_na_espera_para(self):
        casos = {"sozinho": "mkdir -p bin && echo x > bin/x\n",
                 "junto do parecer": "mkdir -p bin && echo x > bin/x\n" + self.parecer("qa"),
                 # S2 da segurança: o diff líquido é só parecer, mas o 1.º commit traz código; a regra é por commit
                 "desfeito depois": "mkdir -p bin && echo x > bin/x\ngit add -A\ngit commit -qm codigo\ngit rm -q bin/x\n"
                                    + self.parecer("qa")}
        for nome, passos in casos.items():
            with self.subTest(nome):
                self.setUp()
                self.acao(1, passos)
                r = self.rodar()
                self.assert_parou_sem_merge(r, "fora de parecer do pedido")
                self.assertIn("bin/x", r.stderr)

    def test_a1_iii_merge_da_develop_na_espera_para(self):
        (self.estado / "acao_1").write_text(
            f"set -e\ncd '{self.proj}'\ngit switch -q develop\necho 9 > c\ngit add c\ngit commit -qm dev\ngit push -q origin develop\n"
            f"cd '{self.autor}'\ngit fetch -q origin develop\ngit merge -q --no-edit FETCH_HEAD\ngit push -q origin HEAD:melhoria/x\n",
            encoding="utf-8")
        r = self.rodar()
        self.assert_parou_sem_merge(r, "com o commit de merge")

    def test_a1_iv_head_nao_descendente_para(self):
        self.acao(1, "git reset -q --hard HEAD~1\n" + self.parecer("reviews"), enviar="git push -q --force origin HEAD:melhoria/x")
        r = self.rodar()
        self.assert_parou_sem_merge(r, "não descende do conferido")

    def test_a1_v_parecer_fora_do_pedido_ou_em_subpasta_para(self):
        casos = {"outro pedido": self.parecer("reviews", pedido="p2", nome="p2"),
                 "outro nome": self.parecer("reviews", nome="y"),
                 "aceites": "mkdir -p docs/security/aceites && echo a > docs/security/aceites/p1.md\n",
                 "executável do pedido": self.parecer("reviews", nome="p1") + "chmod +x docs/reviews/p1.md\n",
                 "executável da branch": self.parecer("reviews") + "chmod +x docs/reviews/x.md\n",
                 "modo 120000": "mkdir -p docs/reviews && ln -s ../../b docs/reviews/x.md\n",  # S3 da segurança
                 # S4 da segurança: o renome entre pastas é D + A com o --no-renames; o D para
                 "renome": self.parecer("qa") + "git add -A\ngit commit -qm qa\nmkdir -p docs/reviews\ngit mv docs/qa/x.md docs/reviews/x.md\n"}
        for nome, passos in casos.items():
            with self.subTest(nome):
                self.setUp()
                self.acao(1, passos)
                r = self.rodar()
                self.assert_parou_sem_merge(r, "fora de parecer do pedido")

    def test_a1_v_parecer_apagado_para(self):
        for nome in ("x", "p1"):
            with self.subTest(nome=nome):
                self.setUp()
                self.acao(1, self.parecer("reviews", nome=nome))
                self.acao(2, f"git rm -q docs/reviews/{nome}.md\n")
                r = self.rodar()
                self.assert_parou_sem_merge(r, f"fora de parecer do pedido (D 000000 docs/reviews/{nome}.md)")

    def test_a1_v_branch_com_barra_no_nome_nao_abre_subpasta(self):
        # melhoria/aceites/p1 daria docs/security/aceites/p1.md (os riscos aceitos): com barra, vale só o <pedido>.md
        self.git("push", "-q", "origin", "melhoria/x:melhoria/aceites/p1")
        self.acao(1, "mkdir -p docs/security/aceites && printf -- '---\\npedido: p1\\n---\\n' > docs/security/aceites/p1.md\n",
                  enviar="git push -q origin HEAD:melhoria/aceites/p1")
        r = self.fechar("p1", "--ref", "melhoria/aceites/p1", "--esperar-pareceres", "--espera", "4", CODIGO=self.codigo,
                        FORGE_FECHAR_INTERVALO="1")
        self.assert_parou_sem_merge(r, "fora de parecer do pedido (A 100644 docs/security/aceites/p1.md)")

    def test_a1_v_branch_com_nome_que_o_forge_check_pula_nao_abre_o_modelo(self):
        # A3 da segurança (S7 e S8): melhoria/_modelo e melhoria/README dariam docs/<pasta>/_modelo.md e README.md, que não são parecer
        casos = (("_modelo", "security"), ("_modelo", "devops"), ("README", "reviews"), ("README", "qa"))
        for nome, pasta in casos:
            with self.subTest(nome=nome, pasta=pasta):
                self.setUp()
                branch = f"melhoria/{nome}"
                self.git("push", "-q", "origin", f"melhoria/x:{branch}")
                enviar = f"git push -q origin HEAD:{branch}"
                self.acao(1, f"mkdir -p docs/{pasta} && echo lixo > docs/{pasta}/{nome}.md\n", enviar=enviar)
                for k, p in enumerate(("reviews", "qa", "security"), start=2):
                    self.acao(k, self.parecer(p, nome="p1", branch=branch), enviar=enviar)
                r = self.fechar("p1", "--ref", branch, *ESPERA, CODIGO=self.codigo)
                self.assert_parou_sem_merge(r, f"fora de parecer do pedido (A 100644 docs/{pasta}/{nome}.md)")

    def test_a1_vi_head_do_pr_trocado_depois_da_espera_para(self):
        self.acao(1, self.parecer("reviews"), self.parecer("qa"), self.parecer("security"))
        (self.estado / "acao_2").write_text(f"git -C '{self.autor}' rev-parse HEAD > '{self.estado}/aberto_head'\n"
                                            f"echo {self.codigo} > '{self.estado}/head'\n", encoding="utf-8")
        r = self.rodar()
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("parou no passo 6", r.stderr)
        self.assertEqual(self.merges(), [])

    def test_a1_branch_local_com_worktree_avanca_por_ff(self):
        wt = self.tmp / "wt-x"
        self.git("worktree", "add", "-q", str(wt), "melhoria/x")
        self.acao(1, self.parecer("reviews"), self.parecer("qa"), self.parecer("security"))
        r = self.rodar("--sem-limpar")
        self.assertEqual(r.returncode, 3, r.stderr + r.stdout)
        self.assertEqual(self.git("rev-parse", "HEAD", cwd=wt), self.head_do_autor())
        self.assertEqual(self.git("status", "--porcelain", cwd=wt), "", "a worktree avança com a árvore, não só a ref")
        self.assertEqual(len(self.merges()), 1)

    def test_branch_apagada_no_origin_na_espera_para(self):
        (self.estado / "acao_1").write_text(f"git -C '{self.autor}' push -q origin --delete melhoria/x\n", encoding="utf-8")
        r = self.rodar()
        self.assert_parou_sem_merge(r, "não li a branch melhoria/x no origin")

    def test_a1_worktree_suja_para(self):
        wt = self.tmp / "wt-x"
        self.git("worktree", "add", "-q", str(wt), "melhoria/x")
        (wt / "sujo").write_text("x\n")
        self.acao(1, self.parecer("reviews"))
        r = self.rodar()
        self.assert_parou_sem_merge(r, "tem mudança não commitada")

    def test_a1_branch_so_no_origin_avanca(self):
        self.git("branch", "-D", "melhoria/x")
        self.acao(1, self.parecer("reviews"), self.parecer("qa"), self.parecer("security"))
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(self.merges(), [f"gh pr merge melhoria/x --merge --match-head-commit {self.head_do_autor()}"])

    # A2: o parecer aprovado de outro commit (o pai do código) segue ausente: espera até o prazo e para, sem merge
    def test_a2_parecer_de_outro_commit_espera_ate_o_prazo_e_para(self):
        pai = self.git("rev-parse", "melhoria/x~1")
        self.acao(1, *(self.parecer(p, commit=pai) for p in ("reviews", "qa", "security")))
        r = self.fechar("p1", "--ref", "melhoria/x", "--esperar-pareceres", "--espera", "4", CODIGO=self.codigo,
                        FORGE_FECHAR_INTERVALO="1")
        self.assert_parou_sem_merge(r, "não ficaram completos em 4s")
        self.assertIn("avançou só com parecer do pedido", r.stdout)  # os commits do parecer entraram; o commit: deles é que não vale
        self.assertIn("incompletos; espero 1s.", r.stdout)

    def test_reprovado_para_na_hora_sem_esperar(self):
        self.acao(1, self.parecer("reviews", veredito="reprovado"))
        r = self.rodar()
        self.assert_parou_sem_merge(r, "forge-check pr acusou violação")
        self.assertEqual(len([c for c in self.chamadas() if c.startswith("forge-check pr")]), 2)  # o 1.º só viu ausente; o 2.º, o reprovado
        self.assertNotIn("incompletos; espero", r.stdout.split("avançou só com parecer do pedido")[-1])

    def check_que_imprime(self, *linhas):
        """O `forge-check` falso que sai com 1 e imprime só estas linhas, sem ler parecer."""
        corpo = "".join(f"echo '{linha}'\n" for linha in linhas)
        (self.tmp / "check").write_text('#!/usr/bin/env bash\necho "forge-check $*" >> "$REGISTRO"\n[ "$1" = pr ] || exit 0\n'
                                        f"{corpo}exit 1\n", encoding="utf-8")

    def test_violacao_que_nao_e_so_ausente_do_pedido_para_na_hora(self):
        ausente = "docs/reviews: review: sem parecer para o pedido `p1` (R-REVIEW)"
        casos = {"ausente de outro pedido": ("docs/reviews: review: sem parecer para o pedido `p2` (R-REVIEW)",),
                 "ausente com desatualizado": (ausente, "docs/qa/p1.md: commit: desatualizado"),
                 "ausente com reprovado do pedido": (ausente, "docs/qa: qa: parecer reprovado para o pedido `p1` (R-QA)"),
                 "rc 1 sem linha": ()}
        for nome, linhas in casos.items():
            with self.subTest(nome):
                self.setUp()
                self.check_que_imprime(*linhas)
                r = self.rodar()
                self.assert_parou_sem_merge(r, "forge-check pr acusou violação")
                self.assertNotIn("incompletos; espero", r.stdout)
                for linha in linhas:
                    self.assertIn(linha, r.stdout)  # a saída do forge-check segue impressa

    def test_sem_a_opcao_ausente_para_na_hora(self):  # o fechamento de sempre não espera
        self.check_que_imprime("docs/reviews: review: sem parecer para o pedido `p1` (R-REVIEW)")
        r = self.fechar("p1", "--ref", "melhoria/x", "--espera", "20", CODIGO=self.codigo, FORGE_FECHAR_INTERVALO="1")
        self.assert_parou_sem_merge(r, "forge-check pr acusou violação")
        self.assertNotIn("incompletos; espero", r.stdout)
        self.assertEqual(len([c for c in self.chamadas() if c.startswith("forge-check pr")]), 1)

    def test_passo_1_nunca_passa_o_modo_previo(self):  # PREVIO-vaza (PP-5/C-1): o merge confere o pr inteiro
        self.acao(2, *(self.parecer(p) for p in ("reviews", "qa", "security")))
        r = self.fechar("p1", "--ref", "melhoria/x", "--esperar-pareceres", "--espera", "20", CODIGO=self.codigo, FORGE_FECHAR_INTERVALO="1")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        pr = [c for c in self.chamadas() if c.startswith("forge-check pr")]
        self.assertGreaterEqual(len(pr), 3, pr)
        self.assertFalse([c for c in pr if "previo" in c], pr)

    # A3: o rótulo do dono não é esperado pela espera dos pareceres nem aplicado; a catraca parada nele sai com 6, sem merge
    def test_a3_rotulo_ausente_sai_6_sem_merge(self):
        self.acao(1, *(self.parecer(p) for p in ("reviews", "qa", "security")))
        (self.estado / "checks").write_text("bateria\tpass\t1m\turl\nbateria (python 3.14)\tpass\t1m\turl\n"
                                            "catraca (conferência verde, falta rótulo)\tpass\t5s\turl\n")
        r = self.rodar("--esperar-rotulo")
        self.assertEqual(r.returncode, 6, r.stderr + r.stdout)
        self.assertEqual(self.merges(), [])
        self.assertFalse([c for c in self.chamadas() if "add-label" in c or "--label" in c])

    # A4: a base do PR trocada no GitHub durante a espera (homolog ou main) para no passo 3, sem merge
    def test_a4_base_trocada_na_espera_para(self):
        for nova in ("homolog", "main"):
            with self.subTest(nova):
                self.setUp()
                (self.estado / "aberto").write_text("7 develop\n")
                self.acao(1, *(self.parecer(p) for p in ("reviews", "qa", "security")))
                with open(self.estado / "acao_1", "a", encoding="utf-8") as f:
                    f.write(f"echo '7 {nova}' > '{self.estado}/aberto'\n")
                r = self.rodar()
                self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
                self.assertIn(f"tem base {nova}", r.stderr)
                self.assertEqual(self.merges(), [])

    def test_nao_combina_com_promover_corte_laco_lote_limpar_nem_outra_base(self):
        sha = "0" * 40
        casos = ((("release-0.9.0", "--promover", sha), "não combina com --promover"),
                 (("--corte",), "não combina"), (("--laco",), "não combina"),
                 (("--lote", "p1:melhoria/x", "p2:melhoria/y"), "não combina"),
                 (("p1", "--ref", "melhoria/x", "--limpar"), "não combina"),
                 (("p1", "--ref", "melhoria/x", "--base", "origin/homolog"), "base fora do fluxo"),
                 (("p1", "--ref", "melhoria/x", "--base", "origin/main"), "base main recusada"))
        for args, frase in casos:
            with self.subTest(args=args):
                self.registro.write_text("")
                r = self.fechar(*args, "--esperar-pareceres")
                self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
                self.assertIn(frase, r.stderr)
                self.assertEqual(self.chamadas(), [])


if __name__ == "__main__":
    unittest.main()
