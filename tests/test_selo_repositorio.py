"""v049 E1.2479 (issue 1524, REPO-CODIGO-SEGUNDO-REPO-FERRAMENTAS): o `brief gerar --codigo-em` grava `Repositório: <caminho>` no
cabeçalho do brief e o `brief selar` calcula Base-sha e Revisar-sha nele, validado por `repositorio_do_codigo`. Antes, o selo usava a
raiz (o repositório de controle) e o brief de review de uma branch só do repositório do código reprovava `base: não calculei o sha a
revisar`. Sem a linha, nada muda; caminho que não é topo git, ou é o próprio controle, reprova; tag homônima não sombreia a branch.
Sem rede: `selar --sem-selar` só recalcula os campos derivados."""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from importlib.machinery import SourceFileLoader
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import sem_manutencao  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
FORGE_CHECK = RAIZ / "bin" / "forge-check"
fc = SourceFileLoader("forge_check_selo_repositorio", str(FORGE_CHECK)).load_module()
PEDIDO = """---
id: exemplo
---
# Pedido EXEMPLO

## Escopo
- E1. Fazer o recurso X · `confirmado`

## Etapas
- E1.1 (dev-exemplo): implementação do recurso X.
- E1.2 (revisor-exemplo): review do recurso X.

## Decisões do usuário (registro literal)
DECISÃO DO DONO (2026-01-01): "A".
"""
AMBIENTE = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "FORGE_"))}
ZEROS = "0" * 40


def git(pasta, *args):
    r = subprocess.run(["git", "-C", str(pasta), *args], check=True, capture_output=True, text=True, env=sem_manutencao(AMBIENTE), timeout=60)
    return r.stdout.strip()


def commit(pasta, nome):
    (pasta / nome).write_text(nome + "\n", encoding="utf-8")
    git(pasta, "add", nome)
    git(pasta, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", nome)
    return git(pasta, "rev-parse", "HEAD")


def repositorio(pasta, arquivos):
    pasta.mkdir(parents=True)
    git(pasta, "init", "-q", "-b", "develop")
    for rel, texto in arquivos.items():
        (pasta / rel).parent.mkdir(parents=True, exist_ok=True)
        (pasta / rel).write_text(texto, encoding="utf-8")
    git(pasta, "add", "-A")
    git(pasta, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "inicio")
    return pasta


class Base(unittest.TestCase):
    """`controle` guarda pedido e briefs; `codigo` tem a develop e a `melhoria/x` (só nele), sem remoto."""

    def setUp(self):
        self.tmp = Path(os.path.realpath(tempfile.mkdtemp(prefix="forge-selo-repo-")))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        (self.tmp / "home").mkdir()
        self.controle = repositorio(self.tmp / "controle", {"docs/pedidos/exemplo.md": PEDIDO, "KANBAN.md": "# Quadro\n"})
        (self.controle / "docs/briefs").mkdir()
        self.codigo = repositorio(self.tmp / "codigo", {"leia.txt": "código\n"})
        self.base = git(self.codigo, "rev-parse", "develop")
        git(self.codigo, "switch", "-q", "--no-track", "-c", "melhoria/x")
        self.head = commit(self.codigo, "recurso.txt")
        git(self.codigo, "switch", "-q", "develop")
        self.brief = self.controle / "docs/briefs/exemplo-revisor.md"

    def forge_check(self, *args):
        r = subprocess.run([sys.executable, "-I", str(FORGE_CHECK), "--raiz", str(self.controle), *map(str, args)], capture_output=True,
                           text=True, env=dict(AMBIENTE, HOME=str(self.tmp / "home")), cwd=self.tmp, timeout=120)
        return r.returncode, r.stdout + r.stderr

    def gerar(self, *extra, destino="revisor-exemplo", etapa="review", cobre="E1.2"):
        rc, saida = self.forge_check("brief", "gerar", "--pedido", "exemplo", "--destino", f"forge:{destino}", "--branch", "melhoria/x",
                                     "--etapa", etapa, "--cobre", cobre, *extra)
        self.assertEqual(rc, 0, saida)
        texto = saida[saida.index("<!--"):]
        self.brief.write_text(texto, encoding="utf-8")
        return texto

    def selar(self):
        return self.forge_check("brief", "selar", "--sem-selar", "--pedido", "exemplo", "--arquivo", f"docs/briefs/{self.brief.name}")

    def trocar(self, de, para):
        texto = self.brief.read_text(encoding="utf-8")
        self.assertIn(de, texto)
        self.brief.write_text(texto.replace(de, para, 1), encoding="utf-8")

    def cabecalho(self, campo):
        m = re.search(rf"\b{campo}: (\S+)", self.brief.read_text(encoding="utf-8"))
        return m and m.group(1)


class ShasNoRepositorioDoCodigo(Base):
    def test_gerar_grava_a_linha_e_o_selo_fica_em_dia(self):  # o caso da issue 1524: antes, `não calculei o sha a revisar`
        self.gerar("--codigo-em", self.codigo)
        self.assertEqual(self.cabecalho("Repositório"), str(self.codigo))
        rc, saida = self.selar()
        self.assertEqual(rc, 0, saida)
        self.assertNotIn("não calculei", saida)
        self.assertIn("em dia", saida)

    def test_o_selo_recalcula_os_dois_shas_no_codigo(self):
        self.gerar("--codigo-em", self.codigo)
        self.trocar(f"Base-sha: {self.base}", f"Base-sha: {ZEROS}")
        git(self.codigo, "switch", "-q", "melhoria/x")
        novo = commit(self.codigo, "mais.txt")
        rc, saida = self.selar()
        self.assertEqual(rc, 0, saida)
        self.assertEqual(self.cabecalho("Base-sha"), self.base)
        self.assertEqual(self.cabecalho("Revisar-sha"), novo)

    def test_tag_homonima_nao_sombreia_a_branch_nem_a_base(self):  # E1.2342: `refs/heads/`, nunca a ref solta
        self.gerar("--codigo-em", self.codigo)
        git(self.codigo, "tag", "melhoria/x", self.base)
        git(self.codigo, "switch", "-q", "--no-track", "-c", "solta")
        git(self.codigo, "tag", "develop", commit(self.codigo, "fora.txt"))
        rc, saida = self.selar()
        self.assertEqual(rc, 0, saida)
        self.assertEqual(self.cabecalho("Revisar-sha"), self.head)
        self.assertEqual(self.cabecalho("Base-sha"), self.base)

    def test_a_linha_fora_do_cabecalho_nao_vale(self):
        self.gerar("--codigo-em", self.codigo)
        self.trocar(f"Repositório: {self.codigo}\n", "")
        self.trocar("## Entregar\n", f"## Entregar\nRepositório: {self.codigo}\n")
        rc, saida = self.selar()
        self.assertEqual(rc, 1, saida)
        self.assertIn("o cabeçalho não tem a linha `Repositório:`", saida)  # E1.2503 (A3): a cópia do corpo sem a linha reprova


class SemALinha(Base):
    def test_sem_a_linha_o_selo_segue_na_raiz(self):  # origin/<base> do controle, nunca a develop local dele
        remota = git(self.controle, "rev-parse", "develop")
        git(self.controle, "update-ref", "refs/remotes/origin/develop", remota)
        commit(self.controle, "servidor.txt")
        texto = self.gerar(destino="dev-exemplo", etapa="codigo", cobre="E1.1")
        self.assertNotIn("Repositório:", texto)
        rc, saida = self.selar()
        self.assertEqual(rc, 0, saida)
        self.assertNotIn("corrigido: Base-sha", saida)
        self.assertEqual(self.cabecalho("Base-sha"), remota)

    def test_review_sem_a_linha_reprova_como_antes(self):
        self.gerar("--codigo-em", self.codigo)
        self.trocar(f"Repositório: {self.codigo}\n", "")
        rc, saida = self.selar()
        self.assertEqual(rc, 1, saida)
        self.assertIn("o cabeçalho não tem a linha `Repositório:`", saida)  # E1.2503 (A3): a cópia do corpo sem a linha reprova


class Recusa(Base):
    def reprova(self, valor):
        self.gerar("--codigo-em", self.codigo)
        self.trocar(f"Repositório: {self.codigo}", f"Repositório: {valor}")
        antes = self.brief.read_text(encoding="utf-8")
        rc, saida = self.selar()
        self.assertEqual(rc, 1, saida)
        self.assertRegex(saida, r"(?m)^base: .*`Repositório:`")
        self.assertEqual(self.brief.read_text(encoding="utf-8"), antes)  # nada se corrige com o repositório inválido

    def test_o_proprio_controle_reprova(self):
        self.reprova(self.controle)

    def test_worktree_do_controle_reprova(self):
        outra = self.tmp / "wt-controle"
        git(self.controle, "worktree", "add", "-q", "--detach", str(outra))
        self.reprova(outra)

    def test_pasta_sem_git_reprova(self):
        (self.tmp / "solta").mkdir()
        self.reprova(self.tmp / "solta")

    def test_subpasta_reprova(self):
        (self.codigo / "sub").mkdir()
        self.reprova(self.codigo / "sub")

    def test_caminho_relativo_reprova(self):
        self.reprova("codigo")

    def test_linhas_divergentes_reprovam(self):
        outro = repositorio(self.tmp / "outro", {"leia.txt": "x\n"})
        self.reprova(f"{self.codigo}\nRepositório: {outro}")


class SeloCompleto(Base):
    """Sem `--sem-selar`: as checagens do `forge-check brief` (o `aviso_de_base_sha`) leem o mesmo repositório. O brief gerado ainda
    tem PREENCHER e reprova por isso; aqui só contam as linhas `base:`."""

    def selar_completo(self):
        return self.forge_check("brief", "selar", "--pedido", "exemplo", "--arquivo", f"docs/briefs/{self.brief.name}")

    def test_base_sha_do_codigo_nao_reprova_na_checagem(self):
        git(self.controle, "update-ref", "refs/remotes/origin/develop", commit(self.controle, "servidor.txt"))
        self.gerar("--codigo-em", self.codigo)
        _, saida = self.selar_completo()
        self.assertIn("PREENCHER", saida)  # a checagem rodou
        self.assertNotRegex(saida, r"(?m)^base: ")

    def test_caminho_invalido_reprova_uma_vez(self):
        self.gerar("--codigo-em", self.codigo)
        self.trocar(f"Repositório: {self.codigo}", f"Repositório: {self.controle}")
        rc, saida = self.selar_completo()
        self.assertEqual(rc, 1, saida)
        self.assertEqual(saida.count("a linha `Repositório:` não vale"), 1, saida)


class DaFuncao(Base):
    """`aviso_de_base_sha` (a checagem do `forge-check brief`) e a volta do `base_sha_esperado`, chamadas direto."""

    def cabeca(self, branch, sha, repo):
        return f"Pedido: exemplo\nBranch: {branch}   Base: develop   Base-sha: {sha}\nRepositório: {repo}\n\n## Entregar\n"

    def test_aviso_le_a_base_no_codigo(self):  # a branch ainda não existe: a base do código, nunca a origin/develop do controle
        git(self.controle, "update-ref", "refs/remotes/origin/develop", commit(self.controle, "servidor.txt"))
        self.assertEqual(fc.aviso_de_base_sha(str(self.controle), self.cabeca("melhoria/y", self.base, self.codigo)), [])
        reprova = fc.aviso_de_base_sha(str(self.controle), self.cabeca("melhoria/y", self.head, self.codigo))
        self.assertEqual(len(reprova), 1, reprova)
        self.assertIn("não está em refs/heads/develop", reprova[0][0])

    def test_linhas_divergentes_sem_copia_no_corpo_reprovam(self):  # E1.2503: sem a cópia, só a guarda das linhas as recusa
        outro = repositorio(self.tmp / "outro", {"leia.txt": "x\n"})
        texto = self.cabeca("melhoria/x", self.base, self.codigo).replace("\n\n", f"\nRepositório: {outro}\n\n", 1)
        self.assertIn("linhas `Repositório:` divergentes", fc.repositorio_do_brief(str(self.controle), texto)[2] or "")

    def test_aviso_reprova_o_repositorio_invalido(self):
        reprova = fc.aviso_de_base_sha(str(self.controle), self.cabeca("melhoria/x", self.base, self.controle))
        self.assertEqual(len(reprova), 1, reprova)
        self.assertIn("a linha `Repositório:` não vale", reprova[0][0])

    def test_a_volta_mantem_o_base_sha_anterior_do_codigo(self):  # P5: o anterior, ancestral do head no código, vence
        anterior = self.controle / "docs/briefs/anterior.md"
        anterior.write_text(self.cabeca("melhoria/x", self.head, self.codigo), encoding="utf-8")
        digest = fc.hashlib.sha256(anterior.read_bytes()).hexdigest()
        texto = f"Volta-de: docs/briefs/anterior.md sha256 {digest}\n" + self.cabeca("melhoria/x", ZEROS, self.codigo)
        self.assertEqual(fc.base_sha_esperado(str(self.controle), texto, "develop", "melhoria/x", str(self.codigo), "refs/heads/"),
                         self.head)


class CabecalhoECorpo(Base):
    """E1.2503 (sondas S1 a S3 do parecer de segurança de 1d254b5): a linha `Repositório:` e a cópia do corpo (`git -C <repo> worktree
    add ... <Revisar-sha>`) nunca divergem depois do selo; a branch que anda entre o gerar e o selar leva o corpo junto."""

    def test_s1_outro_repositorio_no_cabecalho_reprova(self):
        self.gerar("--codigo-em", self.codigo, etapa="seguranca")
        outro = repositorio(self.tmp / "outro", {"leia.txt": "x\n"})
        git(outro, "switch", "-q", "--no-track", "-c", "melhoria/x")
        commit(outro, "b.txt")
        self.trocar(f"Repositório: {self.codigo}", f"Repositório: {outro}")
        antes = self.brief.read_text(encoding="utf-8")
        rc, saida = self.selar()
        self.assertEqual(rc, 1, saida)
        self.assertIn("diverge do `git -C` da cópia no corpo", saida)
        self.assertEqual(self.brief.read_text(encoding="utf-8"), antes)

    def test_s2_a_branch_que_anda_leva_o_corpo_junto(self):
        self.gerar("--codigo-em", self.codigo)
        self.assertIn(f"-parecer-revisor-exemplo-{self.head[:12]}", self.brief.read_text(encoding="utf-8"))
        git(self.codigo, "switch", "-q", "melhoria/x")
        novo = commit(self.codigo, "volta.txt")
        rc, saida = self.selar()
        self.assertEqual(rc, 0, saida)
        texto = self.brief.read_text(encoding="utf-8")
        self.assertEqual(self.cabecalho("Revisar-sha"), novo)
        self.assertRegex(texto, rf"worktree add --no-track -b melhoria/x-parecer-revisor-exemplo-{novo[:12]} \S+ {novo}`")
        self.assertEqual(texto.count(f"-parecer-revisor-exemplo-{novo[:12]}"), 2, texto)  # a cópia e o envio
        self.assertNotIn(self.head[:12], texto)

    def test_s3_grafia_variante_com_branch_homonima_no_controle_reprova(self):
        self.gerar("--codigo-em", self.codigo)
        git(self.controle, "branch", "melhoria/x")
        self.trocar("Repositório:", "Repositorio:")
        rc, saida = self.selar()
        self.assertEqual(rc, 1, saida)
        self.assertIn("o cabeçalho não tem a linha `Repositório:`", saida)
        self.assertNotIn("corrigido: Revisar-sha", saida)

    def reprova_a_copia(self):
        git(self.codigo, "switch", "-q", "melhoria/x")
        commit(self.codigo, "volta.txt")
        antes = self.brief.read_text(encoding="utf-8")
        rc, saida = self.selar()
        self.assertEqual(rc, 1, saida)
        self.assertIn("a cópia do parecer no corpo (`worktree add` ou o sufixo `-parecer-`) diverge do Revisar-sha", saida)
        self.assertEqual(self.brief.read_text(encoding="utf-8"), antes)

    def test_s4_revisar_sha_editado_com_a_branch_que_anda_reprova(self):  # segurança 6f043e3 A4
        self.gerar("--codigo-em", self.codigo)
        self.trocar(f"Revisar-sha: {self.head}", f"Revisar-sha: {ZEROS}")
        self.reprova_a_copia()

    def test_s5_revisar_sha_apagado_com_a_branch_que_anda_reprova(self):
        self.gerar("--codigo-em", self.codigo)
        self.trocar(f"Revisar-sha: {self.head}\n", "")
        self.reprova_a_copia()

    def test_s6_so_o_corpo_editado_reprova(self):
        self.gerar("--codigo-em", self.codigo)
        self.trocar(f" {self.head}`", f" {self.base}`")
        rc, saida = self.selar()
        self.assertEqual(rc, 1, saida)
        self.assertIn("diverge do Revisar-sha", saida)

    def test_s6_so_o_sufixo_do_corpo_editado_reprova(self):
        self.gerar("--codigo-em", self.codigo)
        self.trocar(f"-parecer-revisor-exemplo-{self.head[:12]}", f"-parecer-revisor-exemplo-{self.base[:12]}")
        rc, saida = self.selar()
        self.assertEqual(rc, 1, saida)
        self.assertIn("diverge do Revisar-sha", saida)

    def reprova_a_grafia(self, de, para):  # segurança f2fa28a A5: só o literal do Revisar-sha passa, em qualquer grafia
        self.gerar("--codigo-em", self.codigo)
        self.trocar(de, para)
        antes = self.brief.read_text(encoding="utf-8")
        rc, saida = self.selar()
        self.assertEqual(rc, 1, saida)
        self.assertIn("diverge do Revisar-sha", saida)
        self.assertEqual(self.brief.read_text(encoding="utf-8"), antes)

    def test_s7_ref_no_worktree_add_reprova(self):
        self.reprova_a_grafia(f" {self.head}`", " refs/heads/develop`")

    def test_s8_sha_em_maiusculas_no_worktree_add_reprova(self):
        self.reprova_a_grafia(f" {self.head}`", f" {self.base.upper()}`")

    def test_s9_sha_curto_no_worktree_add_reprova(self):
        self.reprova_a_grafia(f" {self.head}`", f" {self.base[:12]}`")

    def test_sufixo_em_maiusculas_reprova(self):
        self.reprova_a_grafia(f"-parecer-revisor-exemplo-{self.head[:12]}", "-parecer-revisor-exemplo-ABCDEF012345")

    def test_sufixo_de_outro_tamanho_reprova(self):
        self.reprova_a_grafia(f"-parecer-revisor-exemplo-{self.head[:12]}", f"-parecer-revisor-exemplo-{self.base[:13]}")

    def test_s10_espaco_antes_da_crase_reprova(self):  # segurança f01a2c78 A6: sem token colado à crase, nada a comparar
        self.reprova_a_grafia(f" {self.head}`", f" {self.base} `")

    def test_s11_linha_sem_crase_de_fecho_reprova(self):
        self.reprova_a_grafia(f" {self.head}`", f" {self.base}")

    def test_s12_outro_comando_depois_do_sha_reprova(self):  # o último argumento não é o commit-ish do git
        self.reprova_a_grafia(f" {self.head}`", f" {self.base} && echo {self.head}`")

    def test_sufixo_parecer_apagado_reprova(self):  # sem `-parecer-`, o conjunto de sufixos ficava vazio e passava
        self.reprova_a_grafia(f"-parecer-revisor-exemplo-{self.head[:12]}", "")

    def test_texto_a_mais_no_fim_da_linha_reprova(self):  # a linha inteira, não um prefixo dela
        self.reprova_a_grafia("nunca a cópia de outro agente\n", f"nunca a cópia de outro agente; ou `git worktree add /wt/z {self.base}`\n")

    def test_git_c_diferente_do_repositorio_reprova_na_funcao(self):  # o `git -C` da linha é o `Repositório:` do cabeçalho
        sha = "a" * 40
        linha = fc.linha_da_copia_local("/outro", "/wt/y", "melhoria/x", None, (f"melhoria/x-parecer-tl-{sha[:12]}", sha))
        cabecalho = f"Agente destino: forge:tl\nPedido: exemplo\nBranch: melhoria/x   Base: develop\nRevisar-sha: {sha}\n"
        reprovas = []
        fc.copia_fora_do_sha(f"{cabecalho}Repositório: /r\n\n## Ler\n{linha}\n", sha, reprovas)
        self.assertEqual(len(reprovas), 1, reprovas)
        reprovas = []
        fc.copia_fora_do_sha(f"{cabecalho}Repositório: /outro\n\n## Ler\n{linha}\n", sha, reprovas)
        self.assertEqual(reprovas, [])

    def reprova_a_copia_trocada(self, sufixo, troca=None):  # segurança e5427caa A7: a cópia só na forma de `valor_de_shell_seguro("raiz")`
        texto = self.gerar("--codigo-em", self.codigo)
        copia = re.search(r"\(CLONE-NOME-UNICO\): `([^`]+)`", texto).group(1)
        self.assertEqual(texto.count(copia), 2, texto)
        self.brief.write_text(texto.replace(copia, troca or copia + sufixo), encoding="utf-8")
        antes = self.brief.read_text(encoding="utf-8")
        rc, saida = self.selar()
        self.assertEqual(rc, 1, saida)
        self.assertIn("diverge do Revisar-sha", saida)
        self.assertEqual(self.brief.read_text(encoding="utf-8"), antes)

    def test_s13_copia_com_ponto_e_virgula_e_comentario_reprova(self):  # o `#` apagava o Revisar-sha no shell
        self.reprova_a_copia_trocada(";#")

    def test_s14_copia_com_substituicao_de_comando_reprova(self):  # o `$(...)` executava no shell
        self.reprova_a_copia_trocada("$(git${IFS}-C${IFS}A${IFS}rev-parse${IFS}develop)")

    def test_s15_copia_com_traco_inicial_reprova(self):  # segurança f84ef71 A7: `-f` virava opção do `git worktree add`
        self.reprova_a_copia_trocada("", troca="-f")

    def molde_reprova(self, codigo_em, copia):  # sem `Repositório:` no cabeçalho, o `git -C` e a cópia na forma da geração
        sha = "a" * 40
        linha = fc.linha_da_copia_local(codigo_em, copia, "melhoria/x", None, (f"melhoria/x-parecer-tl-{sha[:12]}", sha))
        reprovas = []
        fc.copia_fora_do_sha(f"Agente destino: forge:tl\nPedido: exemplo\nBranch: melhoria/x   Base: develop\nRevisar-sha: {sha}\n\n"
                             f"## Ler\n{linha}\n", sha, reprovas)
        return reprovas

    def test_git_c_com_ponto_e_virgula_sem_repositorio_reprova_na_funcao(self):  # segurança e5427caa A7
        self.assertEqual(self.molde_reprova("/r", "/wt/y"), [])
        self.assertEqual(len(self.molde_reprova("/r;#", "/wt/y")), 1)

    def test_git_c_com_traco_inicial_sem_repositorio_reprova_na_funcao(self):  # segurança f84ef71 A7: só `/` ou `~` no início
        self.assertEqual(len(self.molde_reprova("-x", "/wt/y")), 1)

    def test_copia_com_ponto_ponto_reprova_na_funcao(self):  # `valor_de_shell_seguro("raiz")` recusa `..` na geração
        self.assertEqual(len(self.molde_reprova("/r", "/wt/../y")), 1)

    def test_s1_copia_de_rodada_anterior_citada_fora_da_linha_nao_reprova(self):  # review f2fa28a A1
        self.gerar("--codigo-em", self.codigo)
        self.trocar("## Entregar\n", "## Entregar\n- volta 1 revisada na cópia /wt/x-parecer-revisor-exemplo-bbbbbbbbbbbb, "
                                     "`git worktree add /wt/y cccccccccccccccccccccccccccccccccccccccc`\n")
        rc, saida = self.selar()
        self.assertEqual(rc, 0, saida)
        self.assertNotIn("diverge do Revisar-sha", saida)

    def test_s2_linha_da_copia_reescrita_com_o_sha_da_develop_reprova(self):  # review 4466dc1 A2 (S2): em 86910fa dava rc=0
        self.gerar("--codigo-em", self.codigo)
        texto = self.brief.read_text(encoding="utf-8")
        self.assertIn("criada no repositório do código com", texto)
        self.brief.write_text(texto.replace("criada no repositório do código com", "criada com", 1)
                              .replace(f" {self.head}`", f" {self.base}`", 1), encoding="utf-8")
        antes = self.brief.read_text(encoding="utf-8")
        rc, saida = self.selar()
        self.assertEqual(rc, 1, saida)
        self.assertIn("o corpo não tem a linha da cópia do parecer", saida)
        self.assertEqual(self.brief.read_text(encoding="utf-8"), antes)

    def test_s1_copia_sem_a_linha_canonica_reprova_na_funcao(self):  # review 4466dc1 A2 (S1)
        sha = "a" * 40
        texto = (f"Pedido: exemplo\nBranch: melhoria/x   Base: develop   Base-sha: 0\nRepositório: /r\nRevisar-sha: {sha}\n\n## Ler\n"
                 f"- cópia: `git -C /r worktree add --no-track -b melhoria/x-parecer-tl-{'c' * 12} /wt/y {'c' * 40}`\n")
        reprovas = []
        fc.copia_fora_do_sha(texto, sha, reprovas)
        self.assertEqual(len(reprovas), 1, reprovas)
        self.assertIn("o corpo não tem a linha da cópia do parecer", reprovas[0])

    def test_sem_repositorio_e_sem_a_linha_nao_reprova_na_funcao(self):  # a guarda do A2 vale só com `Repositório:`
        sha = "a" * 40
        reprovas = []
        fc.copia_fora_do_sha(f"Pedido: exemplo\nBranch: melhoria/x   Base: develop\nRevisar-sha: {sha}\n\n## Ler\n- cópia: clone\n",
                             sha, reprovas)
        self.assertEqual(reprovas, [])

    def test_exemplo_de_git_c_fora_da_linha_da_copia_nao_reprova(self):  # review 6f043e3 A1 (S1)
        texto = ("Pedido: exemplo\nBranch: melhoria/x   Base: develop   Base-sha: 0\n\n## Decisões\n"
                 "- `git -C <repo> worktree add --no-track -b <b> <destino>`\n")
        self.assertEqual(fc.repositorio_do_brief(str(self.controle), texto), (str(self.controle), "refs/remotes/origin/", None))

    def test_brief_vencido_avisa_a_pasta_do_codigo_que_sumiu(self):  # review 1d254b5 A2: o hook `agentes` mostra o motivo
        self.gerar("--codigo-em", self.codigo)
        self.assertEqual(fc.brief_vencido(str(self.controle), self.brief, self.brief.read_bytes()), [])
        shutil.rmtree(self.codigo)
        avisos = fc.brief_vencido(str(self.controle), self.brief, self.brief.read_bytes())
        self.assertEqual(len(avisos), 1, avisos)
        self.assertIn("a linha `Repositório:` não vale", avisos[0])


class EntregaNoCodigo(Base):
    """Review 1d254b5 A1: o head e o `--desde` das linhas `forge-check entrega` saem do repositório do código."""

    def test_head_e_desde_no_codigo(self):
        git(self.codigo, "switch", "-q", "melhoria/x")
        commit(self.codigo, "depois.txt")
        de_outra = commit(self.controle, "outra.txt")  # a última conferida do pedido, de fora da branch: nunca o Desde (E12)
        pedido = self.controle / "docs/pedidos/exemplo.md"
        pedido.write_text(pedido.read_text(encoding="utf-8") + f"\n## Histórico\n- 2026-01-01: entrega conferida {self.head}\n"
                          f"- 2026-01-02: entrega conferida {de_outra}\n", encoding="utf-8")
        self.gerar("--codigo-em", self.codigo, destino="dev-exemplo", etapa="codigo", cobre="E1.1")
        with self.brief.open("a", encoding="utf-8") as f:
            f.write(f"- PQ-9 (cmd): `bin/forge-check entrega exemplo --branch melhoria/x --base-sha {ZEROS} --desde {ZEROS}`\n")
        rc, saida = self.selar()
        self.assertEqual(rc, 0, saida)
        self.assertIn(f"--base-sha {self.base} --desde {self.head}`", self.brief.read_text(encoding="utf-8"))


# v049 E1.2648 (REPO-CODIGO-SEGUNDO-REPO-FERRAMENTAS C2, issues 1524 e 1529), sobre os ataques A1-A8 e B1-B6 do commit 09b6649f
# (docs/security/ameacas/v049-codigo-em-selo-base.md). (1) O `brief selar` confere o Revisar-sha da linha canônica da cópia do parecer
# no repositório do código declarado (antes: `citação: sha ... não existe` no brief legítimo); o sha que não está nos dois segue recusado.
# (2) O `brief gerar --codigo-em` e o selo leem a base em `refs/remotes/origin/<base>` do código, e na local só sem ela (antes: o clone
# sem a develop local dava `Base-sha: PREENCHER`). Os testes passam pela conferência das citações (`selar` e `brief <arquivo>`), não
# só pelo `--sem-selar`.
FALSO = "f" * 40
CITACAO_DA_COPIA = "da cópia do parecer não existe ou não está na base nem na branch do repositório do código"


class Preenchido(Base):
    """O brief gerado com os PREENCHER resolvidos: só as checagens deste pedido decidem o selo."""

    def setUp(self):
        super().setUp()
        (self.controle / "docs/economia-de-tokens.md").write_text("x\n", encoding="utf-8")
        self.brief = self.controle / "docs/briefs/exemplo-revisor-exemplo-1.md"

    def preenchido(self, *extra):
        texto = self.gerar("--codigo-em", self.codigo, *extra)
        texto = "".join(l for l in texto.splitlines(True) if "PREENCHER" not in l and "## Marca de corte" not in l and not l.startswith("<!--"))
        texto = texto.replace("\n## Entregar", "\n## Objetivo\nRevisar o recurso X.\n\n## Entregar", 1)
        texto = texto.replace("- aprova só", "- PQ-1 (cmd): `git log -1` · espera: rc=0\n- aprova só", 1)
        self.brief.write_text(texto, encoding="utf-8")
        return texto

    def selar_completo(self):
        return self.forge_check("brief", "selar", "--pedido", "exemplo", "--arquivo", f"docs/briefs/{self.brief.name}")

    def conferir(self):  # a conferência sem a correção dos campos calculados: a citação editada chega a ela
        return self.forge_check("brief", str(self.brief), "--pedido", "exemplo")

    def trocar_o_revisar(self, sha):  # o cabeçalho, a cópia e o sufixo juntos: a linha segue a canônica (o A4 de 6f043e3 não pega)
        texto = self.brief.read_text(encoding="utf-8")
        self.assertEqual(texto.count(self.head[:12]), 4, texto)
        self.brief.write_text(texto.replace(self.head, sha).replace(self.head[:12], sha[:12]), encoding="utf-8")


class CodigoEmCitacao(Preenchido):
    def test_sha_so_no_codigo_sela(self):  # A1, o caso da issue 1524
        self.preenchido()
        rc, saida = self.selar_completo()
        self.assertEqual(rc, 0, saida)
        self.assertNotIn("citação: sha", saida)
        self.assertIn("resultado: selado", saida)

    def test_sha_inexistente_nos_dois_reprova(self):  # A2: falha fechada, sem sugerir a marca de fora
        self.preenchido()
        self.trocar_o_revisar(FALSO)
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        self.assertIn(f"citação: sha {FALSO[:7]} {CITACAO_DA_COPIA}", saida)
        self.assertNotIn(f"sha {FALSO[:7]} não existe ou não está na base nem na branch; de outro", saida)

    def test_sha_de_branch_solta_do_codigo_reprova(self):  # A3: existir no código não basta
        git(self.codigo, "switch", "-q", "--no-track", "-c", "solta")
        solto = commit(self.codigo, "solto.txt")
        self.preenchido()
        self.trocar_o_revisar(solto)
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        self.assertIn(f"citação: sha {solto[:7]} {CITACAO_DA_COPIA}", saida)

    def test_sha_de_terceiro_repositorio_reprova(self):  # A3
        terceiro = repositorio(self.tmp / "terceiro", {"t.txt": "t\n"})
        self.preenchido()
        self.trocar_o_revisar(git(terceiro, "rev-parse", "HEAD"))
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        self.assertIn(CITACAO_DA_COPIA, saida)

    def declarar_no_pedido(self, pasta):
        pedido = self.controle / "docs/pedidos/exemplo.md"
        pedido.write_text(pedido.read_text(encoding="utf-8").replace("## Escopo", f"Repositório de código: {pasta}\n\n## Escopo", 1),
                          encoding="utf-8")

    def test_repositorio_do_pedido_igual_sela(self):  # A4, o lado legítimo
        self.declarar_no_pedido(self.codigo)
        self.preenchido()
        rc, saida = self.selar_completo()
        self.assertEqual(rc, 0, saida)

    def test_repositorio_do_cabecalho_diferente_do_pedido_reprova(self):  # A4: o cabeçalho e o `git -C` trocados juntos
        outro = repositorio(self.tmp / "outro", {"leia.txt": "código\n"})
        git(outro, "fetch", "-q", str(self.codigo), "melhoria/x:melhoria/x")  # o outro tem o sha citado
        self.preenchido()
        self.declarar_no_pedido(self.codigo)
        self.brief.write_text(self.brief.read_text(encoding="utf-8").replace(str(self.codigo), str(outro)), encoding="utf-8")
        antes = self.brief.read_text(encoding="utf-8")
        rc, saida = self.selar_completo()
        self.assertEqual(rc, 1, saida)
        self.assertIn("não é o `Repositório de código:` do pedido", saida)
        self.assertIn(f"citação: sha {self.head[:7]} não existe ou não está na base nem na branch; de outro", saida)  # a regra da raiz
        self.assertEqual(self.brief.read_text(encoding="utf-8"), antes)

    def test_caminho_invalido_nao_dispensa_o_sha(self):  # A5: o motivo do `repositorio_do_brief` vale, sem segundo parser
        (self.codigo / "sub").mkdir()
        (self.tmp / "solta").mkdir()
        worktree = self.tmp / "wt-controle"
        git(self.controle, "worktree", "add", "-q", "--detach", str(worktree))
        for valor in ("codigo", f"{self.codigo}/../controle", self.codigo / "sub", self.controle, worktree, self.tmp / "solta"):
            with self.subTest(valor=str(valor)):
                self.preenchido()
                self.trocar(f"Repositório: {self.codigo}", f"Repositório: {valor}")
                rc, saida = self.conferir()
                self.assertEqual(rc, 1, saida)
                self.assertRegex(saida, r"(?m)^base: .*`Repositório:`")
                self.assertIn(f"citação: sha {self.head[:7]} não existe ou não está na base nem na branch; de outro", saida)

    def test_link_para_o_controle_reprova(self):  # A6
        link = self.tmp / "link"
        link.symlink_to(self.controle)
        self.preenchido()
        self.trocar(f"Repositório: {self.codigo}", f"Repositório: {link}")
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        self.assertIn(f"citação: sha {self.head[:7]} não existe", saida)

    def test_link_trocado_depois_da_validacao_nao_muda_o_repositorio(self):  # A6: o caminho real resolvido uma vez vai ao git
        link = self.tmp / "link"
        link.symlink_to(self.codigo)
        texto = self.preenchido().replace(str(self.codigo), str(link))
        pedido = self.controle / "docs/pedidos/exemplo.md"
        codigo = fc.repositorio_conferido(str(self.controle), texto, pedido)[0]
        self.assertEqual(codigo, str(self.codigo))
        link.unlink()
        link.symlink_to(repositorio(self.tmp / "vazio", {"v.txt": "v\n"}))  # a troca entre a validação e a consulta do sha
        corpo = texto[len(fc.cabecalho_do_brief(texto)):].splitlines()
        self.assertEqual(fc.shas_fora_da_base(str(self.controle), texto, corpo, codigo=codigo), [])
        self.assertEqual(len(fc.shas_fora_da_base(str(self.controle), texto, corpo)), 1)  # sem o código, a raiz recusa

    def test_sha_do_codigo_fora_da_linha_da_copia_reprova(self):  # A7: só a linha canônica, mesmo depois dela
        self.preenchido()
        self.trocar("- paralelo na mesma branch", f"- o código revisado é o {self.head}\n- paralelo na mesma branch")
        rc, saida = self.selar_completo()
        self.assertEqual(rc, 1, saida)
        self.assertIn(f"citação: sha {self.head[:7]} não existe ou não está na base nem na branch; de outro", saida)

    def test_o_mesmo_sha_reprova_uma_vez(self):
        texto = self.preenchido()
        self.assertEqual(len(fc.shas_fora_da_base(str(self.controle), texto, [f"- a {FALSO}", f"- b {FALSO}"])), 1)

    def test_sem_a_linha_no_brief_vale_a_raiz_mesmo_com_o_pedido(self):  # A4: sem `Repositório:`, como hoje
        self.declarar_no_pedido(self.codigo)
        texto = "Pedido: exemplo\nBranch: melhoria/x   Base: develop\n\n## Entregar\n"
        self.assertEqual(fc.repositorio_conferido(str(self.controle), texto, self.controle / "docs/pedidos/exemplo.md"),
                         (str(self.controle), "refs/remotes/origin/", None))

    def test_pedido_ilegivel_reprova(self):  # A4: a declaração que não se lê não vale como ausente
        self.declarar_no_pedido("relativo/codigo")
        texto = f"Pedido: exemplo\nBranch: melhoria/x   Base: develop\nRepositório: {self.codigo}\n\n## Entregar\n"
        repo, _, motivo = fc.repositorio_conferido(str(self.controle), texto, self.controle / "docs/pedidos/exemplo.md")
        self.assertIsNone(repo)
        self.assertIn("não é o `Repositório de código:` do pedido", motivo)

    def test_fsmonitor_do_codigo_nao_executa(self):  # A8: só leitura de objetos e refs no repositório de outro dono
        marca = self.tmp / "marca"
        script = self.tmp / "fsmonitor.sh"
        script.write_text(f"#!/bin/sh\ntouch {marca}\n", encoding="utf-8")
        script.chmod(0o755)
        git(self.codigo, "config", "core.fsmonitor", str(script))
        self.preenchido()
        rc, saida = self.selar_completo()
        self.assertEqual(rc, 0, saida)
        self.assertFalse(marca.exists())


class CodigoEmBaseNoRemoto(Preenchido):
    """O clone do código com a base só em `refs/remotes/origin/<base>` (issue 1529)."""

    def so_no_remoto(self, sha):
        git(self.codigo, "update-ref", "refs/remotes/origin/develop", sha)
        git(self.codigo, "switch", "-q", "--detach")
        git(self.codigo, "update-ref", "-d", "refs/heads/develop")

    def gerar_novo(self, *extra):  # branch que ainda vai nascer: o Base-sha é a ponta da base, sem merge-base que o esconda
        rc, saida = self.forge_check("brief", "gerar", "--pedido", "exemplo", "--destino", "forge:dev-exemplo", "--branch", "melhoria/novo",
                                     "--etapa", "codigo", "--cobre", "E1.1", "--codigo-em", self.codigo, *extra)
        self.assertEqual(rc, 0, saida)
        self.brief.write_text(saida[saida.index("<!--"):], encoding="utf-8")

    def test_base_sha_do_remoto_do_codigo(self):  # B1
        self.so_no_remoto(self.base)
        self.preenchido()
        self.assertEqual(self.cabecalho("Base-sha"), self.base)
        rc, saida = self.selar_completo()
        self.assertEqual(rc, 0, saida)
        self.assertNotIn("corrigido: Base-sha", saida)

    def test_sem_base_no_codigo_nao_usa_a_do_controle(self):  # B2: sem fallback para a raiz
        git(self.controle, "update-ref", "refs/remotes/origin/develop", commit(self.controle, "servidor.txt"))
        git(self.codigo, "switch", "-q", "--detach")
        git(self.codigo, "update-ref", "-d", "refs/heads/develop")
        self.gerar_novo()
        self.assertEqual(self.cabecalho("Base-sha"), "PREENCHER")
        rc, saida = self.selar()
        self.assertNotIn("corrigido: Base-sha", saida)
        self.assertEqual(self.cabecalho("Base-sha"), "PREENCHER")

    def test_ref_homonima_nao_sombreia_o_remoto(self):  # B3: a tag e a branch `origin/develop` não valem
        self.so_no_remoto(self.base)
        git(self.codigo, "tag", "origin/develop", self.head)
        git(self.codigo, "update-ref", "refs/heads/origin/develop", self.head)
        self.gerar_novo()
        self.assertEqual(self.cabecalho("Base-sha"), self.base)
        rc, saida = self.selar()
        self.assertEqual(rc, 0, saida)
        self.assertNotIn("corrigido: Base-sha", saida)

    def test_base_sha_editado_e_recalculado_pelo_remoto(self):  # B3: o digitado nunca vale
        self.so_no_remoto(self.base)
        self.gerar_novo()
        self.trocar(f"Base-sha: {self.base}", f"Base-sha: {ZEROS}")
        rc, saida = self.selar()
        self.assertEqual(rc, 0, saida)
        self.assertIn(f"corrigido: Base-sha {ZEROS} -> {self.base}", saida)

    def test_codigo_com_origin_do_controle_recusa(self):  # B4: outro clone do controle, com a normalização do E166.1
        git(self.controle, "remote", "add", "origin", "https://exemplo.invalid/r.git")
        git(self.codigo, "remote", "add", "origin", "https://exemplo.invalid/r/")
        rc, saida = self.forge_check("brief", "gerar", "--pedido", "exemplo", "--destino", "forge:dev-exemplo", "--branch", "melhoria/x",
                                     "--etapa", "codigo", "--cobre", "E1.1", "--codigo-em", self.codigo)
        self.assertEqual(rc, 1, saida)
        self.assertIn("tem o origin do repositório de controle", saida)
        git(self.codigo, "remote", "set-url", "origin", "https://exemplo.invalid/outro.git")
        self.gerar_novo()

    def test_local_atrasada_e_remoto_dao_o_mesmo_no_gerar_e_no_selo(self):  # B5: o remoto primeiro, nos dois
        git(self.codigo, "update-ref", "refs/remotes/origin/develop", commit(self.codigo, "servidor.txt"))
        remota = git(self.codigo, "rev-parse", "HEAD")
        git(self.codigo, "update-ref", "refs/heads/develop", self.base)
        self.gerar_novo()
        self.assertEqual(self.cabecalho("Base-sha"), remota)
        rc, saida = self.selar()
        self.assertEqual(rc, 0, saida)
        self.assertNotIn("corrigido: Base-sha", saida)

    def test_codigo_em_por_link_grava_o_caminho_real(self):  # B6
        link = self.tmp / "link"
        link.symlink_to(self.codigo)
        self.gerar("--codigo-em", link)
        self.assertEqual(self.cabecalho("Repositório"), str(self.codigo))
        link.unlink()
        link.symlink_to(self.controle)
        rc, saida = self.forge_check("brief", "gerar", "--pedido", "exemplo", "--destino", "forge:dev-exemplo", "--branch", "melhoria/x",
                                     "--etapa", "codigo", "--cobre", "E1.1", "--codigo-em", link)
        self.assertEqual(rc, 1, saida)
        self.assertIn("é o repositório de controle do pedido", saida)


if __name__ == "__main__":
    unittest.main()
