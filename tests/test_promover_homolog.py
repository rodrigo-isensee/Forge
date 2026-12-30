"""D5b (PA-5): `scripts/promover-homolog.py` prepara e confere a promoção develop -> homolog. Sem rede.

Repositório temporário com remoto local; `gh` é falso (FORGE_GH, só vale com FORGE_PROMOVER_TESTE=1) e registra cada chamada.
"""
import hashlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest import mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import remoto_sem_manutencao, sem_manutencao  # noqa: E402
import test_fechar_lote as lote  # noqa: E402  (o módulo: o ambiente do --promover do bin/forge-fechar, sem herdar os testes dele)
from trocar_texto import trocar  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
SCRIPT = RAIZ / "scripts" / "promover-homolog.py"

GH_FALSO = r'''#!/usr/bin/env bash
echo "gh $*" >> "$REGISTRO"
case "$1 $2" in
  "pr list") cat "$ESTADO/aberto" 2>/dev/null; exit 0 ;;
  "pr create") echo "9 homolog" > "$ESTADO/aberto"; exit 0 ;;
  "pr checks") cat "$ESTADO/checks"; exit 0 ;;
  "pr view") cat "$ESTADO/rotulos" 2>/dev/null; exit 0 ;;
esac
exit 64
'''

REPOSITORIO = "https://github.com/rodrigo-isensee/Forge"  # o `repository` do plugin.json: a promoção não tem exceção de teste
ORIGEM = "git@github.com:rodrigo-isensee/Forge"
# o último argumento é `<programa> '<caminho>'`; `caso` troca o `$remoto` conforme o endereço pedido
SSH_FALSO = '#!/bin/sh\nremoto="{remoto}"\n{caso}\nfor ultimo; do :; done\nexec ${{ultimo%% *}} "$remoto"\n'

PARECER = "---\ntipo: review\ncontrato: 1\npedido: {p}\nbranch: melhoria/{p}\ncommit: abc\nparecer: {v}\nrevisor: x\ndata: 2026-10-22\n---\n# R\n"
QA = ("---\ntipo: qa\ncontrato: 1\npedido: {p}\nbranch: melhoria/{p}\ncommit: {c}\nparecer: aprovado\nescopo: completo\n"
      "bugs_criticos: 0\nbugs_altos: 0\nbugs_medios: 0\nbugs_baixos: 0\ndata: 2026-10-22\n---\n# Q\n")
ANTIGO = "---\ntipo: review\ncontrato: 0\npedido: velho\n---\n# Documento anterior ao contrato\n"  # E1.1685
CHANGELOG = "# Changelog\n\n## [Não publicado]\n{np}\n## [{v}] - 2026-10-22\n- x\n"
MERGE = "gh pr " + "merge"  # montado: o texto do comando não aparece solto no arquivo
AUTO = "--" + "auto"  # PROMOVER-SEM-AUTO-MERGE: o merge automático é proibido em qualquer PR (decisão do dono)
# os obrigatórios de CHECKS_EXIGIDOS do bin/forge-fechar, todos em pass
RETRO = "Autor: forge:agile-coach\nJanela: 2026-01-01 00:00 a 2026-01-02 00:00\n\n| chave | classe | autor | repetido | cartão |\n"
ERRO_NA_JANELA = "# P\n\n## Histórico\n- 2026-01-01 12:00: ERRO-JARVIS: estado: abri sem reproduzir. Prevenção: reproduzir antes.\n"
VERDES = (("bateria", "pass"), ("bateria (python 3.14)", "pass"), ("catraca", "pass"))


ESTADOS_LOCAIS = ("enxerto", "raso", "grafo", "grafo do alternate")
COM_ACENTO = 'cópia "a".git'  # o git escreve este caminho entre aspas, com escape


def dar_pai_no_grafo(arquivo, commit, pai):
    """Dá `pai` a `commit` (mais um, ou o primeiro da raiz) no commit-graph (formato v1, SHA-1) e refaz a soma do fim."""
    dados = bytearray(arquivo.read_bytes())
    indice = {bytes(dados[8 + 12 * i:12 + 12 * i]): int.from_bytes(dados[12 + 12 * i:20 + 12 * i], "big")
              for i in range(dados[6])}
    total = int.from_bytes(dados[indice[b"OIDF"] + 1020:indice[b"OIDF"] + 1024], "big")
    shas = [dados[indice[b"OIDL"] + 20 * i:indice[b"OIDL"] + 20 * (i + 1)].hex() for i in range(total)]
    onde = indice[b"CDAT"] + 36 * shas.index(commit) + 20  # árvore (20), primeiro pai (4), segundo pai (4)
    if dados[onde:onde + 4] != bytes.fromhex("70000000"):  # "sem pai": o segundo só vale depois do primeiro
        onde += 4
    dados[onde:onde + 4] = shas.index(pai).to_bytes(4, "big")
    dados[-20:] = hashlib.sha1(dados[:-20]).digest()
    arquivo.chmod(0o644)
    arquivo.write_bytes(dados)


def checks(*itens, evento="pull_request"):
    """Saída de `gh pr checks --json name,bucket,event,link`: itens (nome, bucket) ou (nome, bucket, evento)."""
    return json.dumps([{"name": i[0], "bucket": i[1], "event": i[2] if len(i) > 2 else evento,
                        "link": f"https://x/runs/1/job/{n}"} for n, i in enumerate(itens, 2)])


class Promover(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="promover-"))
        self.estado = self.tmp / "estado"
        self.estado.mkdir()
        self.registro = self.tmp / "registro"
        self.registro.write_text("")
        (self.tmp / "gh").write_text(GH_FALSO, encoding="utf-8")
        (self.tmp / "gh").chmod(0o755)
        self.ssh = self.tmp / "ssh"  # o do usuário: serve o remoto local em qualquer endereço ssh
        self.ssh.write_text(SSH_FALSO.format(caso="", remoto=self.tmp / "remoto.git"), encoding="utf-8")
        self.ssh.chmod(0o755)
        (self.tmp / "gitconfig").write_text(f"[user]\n\tname = T\n\temail = t@exemplo.test\n[core]\n\tsshCommand = {self.ssh}\n",
                                            encoding="utf-8")
        (self.tmp / ".gitconfig").symlink_to("gitconfig")  # o git() do forge-check não herda a GIT_CONFIG_GLOBAL
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_") and k != "CLAUDE_PROJECT_DIR"}
        env.update(HOME=str(self.tmp), GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=str(self.tmp / "gitconfig"),
                   FORGE_GH=str(self.tmp / "gh"), FORGE_PROMOVER_TESTE="1", REGISTRO=str(self.registro),
                   ESTADO=str(self.estado))
        self.env = sem_manutencao(env)
        self.remoto, self.proj = self.tmp / "remoto.git", self.tmp / "proj"
        self.git("init", "-q", "--bare", str(self.remoto), cwd=self.tmp)
        remoto_sem_manutencao(self.remoto)
        self.git("clone", "-q", str(self.remoto), str(self.proj), cwd=self.tmp)
        self.git("remote", "set-url", "origin", ORIGEM)
        self.escrever(".claude-plugin/plugin.json", json.dumps({"name": "forge", "version": "0.1.0"}))
        self.escrever("CHANGELOG.md", CHANGELOG.format(np="", v="0.1.0"))
        self.git("add", ".")
        self.git("commit", "-q", "-m", "chore: base")
        self.git("branch", "-M", "develop")
        self.git("push", "-q", "origin", "develop")
        self.git("push", "-q", "origin", "develop:homolog", "develop:main")
        self.git("fetch", "-q", "origin")
        (self.estado / "checks").write_text(checks(*VERDES))
        self.retro = self.tmp / ".forge-contrib" / "docs" / "retrospectivas" / "erros-0.2.0.md"  # HOME é o tmp
        self.retro.parent.mkdir(parents=True)
        self.retro.write_text(RETRO, encoding="utf-8")  # a retro dos erros da 0.2.0, sem erro na janela (regra 1)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def git(self, *args, cwd=None):
        return subprocess.run(["git", *args], cwd=cwd or self.proj, env=self.env, capture_output=True, text=True,
                              check=True).stdout.strip()

    def escrever(self, rel, texto):
        arquivo = self.proj / rel
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        arquivo.write_text(texto, encoding="utf-8")

    def avancar(self, **arquivos):
        """Novo commit na develop, enviado ao remoto (o que a promoção vai levar). `__` vira `/`; o último `_` antes de
        `md` vira `.`."""
        for chave, texto in arquivos.items():
            self.escrever(chave.replace("__", "/").replace("_md", ".md").replace("changelog_d", "changelog.d"), texto)
        self.git("add", ".")
        self.git("commit", "-q", "--allow-empty", "-m", "feat: mudanca")
        self.git("push", "-q", "origin", "develop")
        self.git("fetch", "-q", "origin")

    def pronta(self, **extra):
        """Develop à frente da homolog, com release 0.2.0, parecer aprovado e changelog fechado; os pareceres da release
        (review e QA de release-0.2.0) valem sobre o commit da release (P-N3)."""
        self.release(**extra)
        self.avancar(docs__reviews__d5b_md=PARECER.format(p="d5b", v="aprovado"))

    def release(self, **extra):
        self.escrever(".claude-plugin/plugin.json", json.dumps({"name": "forge", "version": "0.2.0"}))
        self.avancar(CHANGELOG_md=CHANGELOG.format(np="", v="0.2.0") + "\n## [0.1.0] - 2026-10-21\n- y\n", **extra)
        sha = self.git("rev-parse", "HEAD")
        self.escrever("docs/reviews/release-0.2.0.md", trocar(PARECER.format(p="release-0.2.0", v="aprovado"), "abc", sha))
        self.escrever("docs/qa/release-0.2.0.md", QA.format(p="release-0.2.0", c=sha))

    def roda(self, *args, env=None):
        return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=self.proj, env={**self.env, **(env or {})},
                              capture_output=True, text=True, timeout=60)

    def gh_chamadas(self):
        return self.registro.read_text().splitlines()

    def refs(self):
        return self.git("for-each-ref", "--format=%(refname) %(objectname)")

    def enganar(self, estado):
        """Release com código mudado depois do parecer e um estado local do clone (`ESTADOS_LOCAIS`) que, sem a guarda,
        troca o que o forge-check lê. Devolve o sha da develop e o trecho da recusa."""
        self.pronta()
        self.escrever("codigo.py", "x = 1\n")
        self.avancar()
        meio = self.git("rev-parse", "HEAD")
        self.avancar()
        sha = self.git("rev-parse", "HEAD")
        main = self.git("rev-parse", "refs/remotes/origin/main")
        pais = self.git("rev-list", "--parents", "-n1", main).split()[1:]
        info = self.proj / ".git" / "info"
        info.mkdir(exist_ok=True)
        if estado == "enxerto":
            (info / "grafts").write_text(" ".join([main, *pais, meio]) + "\n")
            return sha, "info/grafts"
        if estado == "raso":
            (self.proj / ".git" / "shallow").write_text(main + "\n")
            return sha, "git fetch --unshallow"
        self.git("commit-graph", "write", "--reachable")
        objetos = self.proj / ".git" / "objects"
        grafo = objetos / "info" / "commit-graph"
        dar_pai_no_grafo(grafo, main, meio)
        if estado == "grafo do alternate":
            outro = self.tmp / COM_ACENTO
            self.git("init", "-q", "--bare", str(outro), cwd=self.tmp)
            remoto_sem_manutencao(outro)
            grafo.replace(outro / "objects" / "info" / "commit-graph")
            (objetos / "info" / "alternates").write_text(f"{outro / 'objects'}\n")
        return sha, "não confere com os objetos"


class DryRun(Promover):
    def test_dry_run_nao_muda_nada_e_nao_chama_gh(self):
        self.pronta()
        antes, status = self.refs(), self.git("status", "--porcelain")
        outro = self.tmp / "outro"
        self.git("clone", "-q", "-b", "develop", str(self.remoto), str(outro), cwd=self.tmp)
        (outro / "z").write_text("1\n")
        self.git("add", "z", cwd=outro)
        self.git("commit", "-q", "-m", "feat: z", cwd=outro)
        self.git("push", "-q", "origin", "develop", cwd=outro)  # só o remoto sabe: o fetch mudaria a ref local
        r = self.roda("--dry-run")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.refs(), antes)  # nem o fetch rodou
        self.assertEqual(self.git("status", "--porcelain"), status)
        self.assertEqual(self.gh_chamadas(), [])
        self.assertFalse((self.estado / "aberto").exists())
        for trecho in ("--dry-run", "pareceres", "versão", "CHANGELOG", "checks"):
            self.assertIn(trecho, r.stdout)

    def test_dry_run_confere_o_local_e_acusa_parecer_reprovado(self):
        self.pronta()
        self.avancar(docs__qa__d5b_md=PARECER.format(p="d5b", v="reprovado"))
        r = self.roda("--dry-run")
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("docs/qa/d5b.md", r.stdout + r.stderr)
        self.assertEqual(self.gh_chamadas(), [])

    def test_dry_run_nunca_mescla(self):
        self.pronta()
        r = self.roda("--dry-run")
        self.assertNotIn(MERGE, "\n".join(self.gh_chamadas()))
        self.assertIn("não mescla", r.stdout)


class Recusas(Promover):
    def test_recusa_main_como_base_e_branch_fora_do_fluxo(self):
        self.pronta()
        for args in (("--base", "origin/main"), ("--base", "main"), ("--ref", "origin/main"), ("--ref", "melhoria/x")):
            r = self.roda("--dry-run", *args)
            self.assertEqual(r.returncode, 1, args)
            self.assertIn("R-FLUXO", r.stdout + r.stderr)

    def test_nada_a_promover_para(self):
        r = self.roda("--dry-run")
        self.assertEqual(r.returncode, 1)
        self.assertIn("nada a promover", r.stdout + r.stderr)

    def test_gh_falso_sem_a_variavel_de_teste_e_ignorado_com_aviso(self):
        self.pronta()
        env = {k: v for k, v in self.env.items() if k != "FORGE_PROMOVER_TESTE"}
        r = subprocess.run([sys.executable, str(SCRIPT), "--dry-run"], cwd=self.proj, env=env, capture_output=True, text=True)
        self.assertIn("FORGE_PROMOVER_TESTE", r.stderr)


class Pareceres(Promover):
    def test_parecer_aprovado_passa(self):
        self.pronta()
        r = self.roda("--dry-run")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_parecer_sem_frontmatter_ou_sem_valor_para(self):
        """Com frontmatter e sem o valor de `parecer`, para. O .md sem frontmatter deixou de ser parecer (E14.714): o
        caso está em test_documento_sem_frontmatter_nao_e_parecer_e_sai_da_conta."""
        self.pronta()
        self.avancar(docs__security__d5b_md=trocar(PARECER.format(p="d5b", v="aprovado"), "parecer: aprovado\n", ""))
        r = self.roda("--dry-run")
        self.assertEqual(r.returncode, 1)
        self.assertIn("docs/security/d5b.md: parecer ''", r.stderr)

    def test_documento_sem_frontmatter_nao_e_parecer_e_sai_da_conta(self):
        """E14.714: relatório de docs/devops (como ci-tempos.md) não barra (PASTAS_LIVRES do forge-check); o parecer
        reprovado ao lado barra."""
        self.pronta()
        self.avancar(docs__devops__tempos_md="# Tempos do CI\n")
        r = self.roda("--dry-run")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("fora da conta: docs/devops/tempos.md", r.stdout)
        self.avancar(docs__qa__x_md=PARECER.format(p="x", v="reprovado"))
        r = self.roda("--dry-run")
        self.assertEqual(r.returncode, 1)
        self.assertIn("docs/qa/x.md: parecer 'reprovado'", r.stderr)
        self.assertNotIn("tempos", r.stderr)

    def test_sem_frontmatter_fora_da_regra_livre_segue_parando(self):
        """E14.725 (A1 e A2 do review e da segurança do PR 1052): só o .md de docs/devops ou docs/security que não começa
        com `---` é documento livre; nas pastas de review e QA e com o `---` sem fechamento, para (sondas S1 a S4)."""
        sem_fechamento = trocar(PARECER.format(p="s", v="reprovado"), "---\n# R\n", "# R\n")
        casos = {
            "docs/qa/s.md": "# QA reprovado\nparecer: reprovado\n",
            "docs/reviews/s.md": "# Review reprovado\nparecer: reprovado\n",
            "docs/reviews/f.md": sem_fechamento,
            "docs/security/f.md": trocar(sem_fechamento, "tipo: review", "tipo: revisao-seguranca"),
            "docs/devops/f.md": trocar(sem_fechamento, "tipo: review", "tipo: revisao-devops"),
            "docs/reviews/bom.md": "\ufeff" + PARECER.format(p="s", v="reprovado"),
            "docs/reviews/branco.md": "\n" + PARECER.format(p="s", v="reprovado"),
        }
        self.pronta()
        for rel, texto in casos.items():
            with self.subTest(rel):
                self.escrever(rel, texto)
                self.avancar()
                r = self.roda("--dry-run")
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertIn(f"{rel}: sem frontmatter", r.stderr)
                (self.proj / rel).unlink()
                self.avancar()

    def test_contrato_zero_sem_parecer_e_documento_livre(self):
        """E1.1685: o .md com `contrato: 0` no frontmatter e sem o campo `parecer` é documento anterior ao contrato (como o
        `validar_documento` do forge-check): fica fora da conta e não para a promoção."""
        self.pronta()
        self.avancar(docs__reviews__antigo_md=ANTIGO)
        r = self.roda("--dry-run")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("fora da conta: docs/reviews/antigo.md", r.stdout)

    def test_contrato_zero_com_parecer_nao_aprovado_segue_parando(self):
        """E1.1685 A1: com o campo `parecer` (reprovado ou vazio), o `contrato: 0` não esconde o parecer."""
        self.pronta()
        for valor in ("reprovado", ""):
            with self.subTest(valor=valor):
                self.avancar(docs__devops__antigo_md=trocar(ANTIGO, "pedido: velho", f"pedido: velho\nparecer: {valor}"))
                r = self.roda("--dry-run")
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertIn(f"docs/devops/antigo.md: parecer '{valor}'", r.stderr)

    def test_contrato_zero_fora_do_frontmatter_ou_inexato_segue_parando(self):
        """E1.1685 A2 e A3: `contrato: 0` só no corpo não vale; `00`, `0 x` e `Contrato: 0` não são o `0` exato."""
        casos = {
            "corpo": "---\ntipo: review\ncontrato: 1\n---\ncontrato: 0\n",
            "00": trocar(ANTIGO, "contrato: 0", "contrato: 00"),
            "0 x": trocar(ANTIGO, "contrato: 0", "contrato: 0 x"),
            "maiuscula": trocar(ANTIGO, "contrato: 0", "Contrato: 0"),
        }
        self.pronta()
        for nome, texto in casos.items():
            with self.subTest(nome):
                self.avancar(docs__reviews__antigo_md=texto)
                r = self.roda("--dry-run")
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertIn("docs/reviews/antigo.md: parecer ''", r.stderr)

    def test_contrato_zero_com_frontmatter_com_erro_segue_parando(self):
        """E1.2385: o `contrato: 0` só tira da conta o frontmatter sem erro pelo critério do forge-check (ler_frontmatter):
        chave indentada, chave com maiúscula (o `Parecer: reprovado` sumia) e chave repetida param a promoção."""
        casos = {
            "indentada": trocar(ANTIGO, "contrato: 0", " contrato: 0"),
            "maiuscula": trocar(ANTIGO, "pedido: velho", "pedido: velho\nParecer: reprovado"),
            "repetida": trocar(ANTIGO, "contrato: 0", "contrato: 1\ncontrato: 0"),
        }
        self.pronta()
        for nome, texto in casos.items():
            with self.subTest(nome):
                self.avancar(docs__reviews__antigo_md=texto)
                r = self.roda("--dry-run")
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertIn("docs/reviews/antigo.md: parecer ''", r.stderr)

    def test_contrato_zero_com_separador_que_nao_e_lf_segue_parando(self):
        """E1.2436 (sonda S1 da segurança): o forge-check corta as linhas só no LF; CR, FF, U+2028 e os demais separadores
        do splitlines antes do `---` não fecham o frontmatter, e o `parecer: reprovado` de depois não some."""
        self.pronta()
        for sep in ("\r", "\x0b", "\x0c", "\x1c", "\x1d", "\x1e", "\x85", " ", " "):
            with self.subTest(sep=repr(sep)):
                self.avancar(docs__reviews__antigo_md=trocar(ANTIGO, "pedido: velho\n---", f"pedido: velho{sep}---\nparecer: reprovado\n---"))
                r = self.roda("--dry-run")
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertIn("docs/reviews/antigo.md: parecer '", r.stderr)

    def test_contrato_zero_com_crlf_em_todas_as_linhas_segue_fora_da_conta(self):
        """E1.2436: com CRLF em toda linha os dois leitores concordam (cada linha é um pedaço só); segue fora da conta."""
        self.pronta()
        self.avancar(docs__reviews__antigo_md=trocar(ANTIGO, "\n", "\r\n"))
        r = self.roda("--dry-run")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("fora da conta: docs/reviews/antigo.md", r.stdout)

    def test_contrato_zero_com_linha_em_branco_no_frontmatter_segue_fora_da_conta(self):
        """E1.2385: a linha em branco no frontmatter não é erro no forge-check; o documento antigo segue fora da conta."""
        self.pronta()
        self.avancar(docs__reviews__antigo_md=trocar(ANTIGO, "pedido: velho", "\npedido: velho"))
        r = self.roda("--dry-run")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("fora da conta: docs/reviews/antigo.md", r.stdout)

    def test_contrato_zero_fora_dos_pareceres_fica_como_hoje(self):
        """E1.1685 A4: o que não é `.md` ou começa com `_` segue ignorado, com ou sem `contrato: 0`."""
        self.pronta()
        reprovado = trocar(ANTIGO, "pedido: velho", "pedido: velho\nparecer: reprovado")
        self.escrever("docs/reviews/velho.txt", reprovado)
        self.avancar(docs__reviews___velho_md=reprovado)
        r = self.roda("--dry-run")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("velho", r.stdout + r.stderr)

    def test_modelo_com_sublinhado_e_ignorado_e_parecer_antigo_nao_conta(self):
        self.escrever("docs/reviews/velho.md", PARECER.format(p="velho", v="reprovado"))
        self.git("add", ".")
        self.git("commit", "-q", "-m", "docs: velho")
        self.git("push", "-q", "origin", "develop", "develop:homolog")  # já está na homolog: fora do intervalo
        self.git("fetch", "-q", "origin")
        self.pronta(docs__reviews___modelo_md=PARECER.format(p="m", v="reprovado"))
        r = self.roda("--dry-run")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_aprovado_com_cabecalho_malformado_para(self):
        """v052 E900.913: o `aprovado` só conta com o cabeçalho sem erro pelo critério do forge-check."""
        bom = PARECER.format(p="x", v="aprovado")
        casos = {
            "separador no campo": trocar(bom, "parecer: aprovado", "parecer: reprovado\rparecer: aprovado"),
            "separador na primeira linha": "---\rparecer: aprovado\n---\n# R\n",
            "repetida": trocar(bom, "parecer: aprovado", "parecer: reprovado\nparecer: aprovado"),
            "indentada": trocar(bom, "parecer: aprovado", " parecer: aprovado"),
        }
        self.pronta()
        for nome, texto in casos.items():
            with self.subTest(nome):
                self.avancar(docs__reviews__x_md=texto)
                r = self.roda("--dry-run")
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertIn("docs/reviews/x.md: cabeçalho malformado", r.stderr)

    def test_aprovado_com_crlf_ou_linha_em_branco_no_cabecalho_passa(self):
        """v052 E900.913: as formas que o forge-check aceita seguem aprovadas."""
        bom = PARECER.format(p="x", v="aprovado")
        self.pronta()
        for nome, texto in {"crlf": trocar(bom, "\n", "\r\n"), "branco": trocar(bom, "parecer:", "\nparecer:")}.items():
            with self.subTest(nome):
                self.avancar(docs__reviews__x_md=texto)
                r = self.roda("--dry-run")
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_parecer_reprovado_regravado_como_aprovado_vale_o_da_ref(self):
        self.pronta()
        self.avancar(docs__reviews__d5b_md=PARECER.format(p="d5b", v="reprovado"))
        self.avancar(docs__reviews__d5b_md=PARECER.format(p="d5b", v="aprovado"))
        self.assertEqual(self.roda("--dry-run").returncode, 0)


class Versao(Promover):
    def test_sem_versao_nova_nao_e_release_e_nao_confere_changelog(self):
        self.avancar(docs__reviews__d5b_md=PARECER.format(p="d5b", v="aprovado"),
                     changelog_d__esquecido_md="### Adicionado\n- x\n")  # reprovaria se fosse release
        r = self.roda("--dry-run")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("não é release", r.stdout)
        self.assertIn("não roda contra a main", r.stdout)

    def test_versao_menor_que_a_da_homolog_para(self):
        self.escrever(".claude-plugin/plugin.json", json.dumps({"name": "forge", "version": "0.0.9"}))
        self.avancar()
        r = self.roda("--dry-run")
        self.assertEqual(r.returncode, 1)
        self.assertIn("versão", r.stdout + r.stderr)

    def test_entrada_da_versao_ausente_no_changelog_para(self):
        self.escrever(".claude-plugin/plugin.json", json.dumps({"name": "forge", "version": "0.2.0"}))
        self.avancar(CHANGELOG_md=CHANGELOG.format(np="", v="0.1.0"))
        r = self.roda("--dry-run")
        self.assertEqual(r.returncode, 1)
        self.assertIn("## [0.2.0]", r.stdout + r.stderr)

    def test_nao_publicado_com_conteudo_para(self):
        self.escrever(".claude-plugin/plugin.json", json.dumps({"name": "forge", "version": "0.2.0"}))
        self.avancar(CHANGELOG_md=CHANGELOG.format(np="- sobrou\n", v="0.2.0"))
        r = self.roda("--dry-run")
        self.assertEqual(r.returncode, 1)
        self.assertIn("Não publicado", r.stdout + r.stderr)

    def test_fragmento_pendente_em_changelog_d_para_mas_readme_nao(self):
        self.pronta(changelog_d__README_md="# pasta\n")
        self.assertEqual(self.roda("--dry-run").returncode, 0)
        self.avancar(changelog_d__novo_md="### Adicionado\n- x\n")
        r = self.roda("--dry-run")
        self.assertEqual(r.returncode, 1)
        self.assertIn("changelog.d/novo.md", r.stdout + r.stderr)


class Execucao(Promover):
    def test_abre_o_pr_para_a_homolog_le_os_checks_e_imprime_o_merge_sem_executar(self):
        self.pronta()
        r = self.roda()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        chamadas = "\n".join(self.gh_chamadas())
        self.assertIn("pr create --base homolog --head develop", chamadas)
        self.assertNotIn("pr merge", chamadas)
        self.assertNotIn("--force", chamadas)
        sha = self.git("rev-parse", "origin/develop")
        self.assertIn(f"{MERGE} develop --merge --match-head-commit {sha}", r.stdout)
        self.assertNotIn(AUTO, r.stdout + r.stderr)
        self.assertIn("check bateria pass run=1 job=2", r.stdout)

    def test_pr_ja_aberto_e_reusado(self):
        self.pronta()
        (self.estado / "aberto").write_text("9 homolog\n")
        r = self.roda()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("pr create", "\n".join(self.gh_chamadas()))

    def test_pr_aberto_com_base_main_para(self):
        self.pronta()
        (self.estado / "aberto").write_text("9 main\n")
        r = self.roda()
        self.assertEqual(r.returncode, 1)
        self.assertIn("R-MAIN", r.stdout + r.stderr)

    def test_parecer_ruim_para_antes_de_abrir_o_pr(self):
        self.pronta()
        self.avancar(docs__qa__d5b_md=PARECER.format(p="d5b", v="reprovado"))
        r = self.roda()
        self.assertEqual(r.returncode, 1)
        self.assertEqual(self.gh_chamadas(), [])

    def test_check_pendente_nao_imprime_merge_e_sai_com_4(self):
        self.pronta()
        (self.estado / "checks").write_text(checks(*VERDES[1:], ("bateria", "pending")))
        r = self.roda()
        self.assertEqual(r.returncode, 4, r.stdout + r.stderr)
        self.assertNotIn(MERGE, r.stdout)
        self.assertNotIn(AUTO, r.stdout + r.stderr)
        self.assertNotIn("pr merge", "\n".join(self.gh_chamadas()))

    def test_check_vermelho_para(self):
        self.pronta()
        (self.estado / "checks").write_text(checks(("bateria", "fail")))
        r = self.roda()
        self.assertEqual(r.returncode, 1)
        self.assertNotIn(MERGE, r.stdout)

    def test_catraca_vermelha_sem_rotulo_aguarda_o_dono(self):
        self.pronta()
        (self.estado / "checks").write_text(checks(("bateria", "pass"), ("catraca", "fail")))
        r = self.roda()
        self.assertEqual(r.returncode, 3, r.stdout + r.stderr)
        self.assertIn("afrouxa-regra", r.stdout)
        self.assertNotIn(MERGE, r.stdout)
        self.assertNotIn("pr edit", "\n".join(self.gh_chamadas()))  # nunca aplica o rótulo

    def test_sem_checks_ainda_nao_imprime_merge(self):
        self.pronta()
        (self.estado / "checks").write_text("")
        r = self.roda()
        self.assertEqual(r.returncode, 4, r.stdout + r.stderr)
        self.assertNotIn(MERGE, r.stdout)

    def test_obrigatorio_sem_execucao_do_pr_nao_imprime_merge(self):
        self.pronta()  # bateria e catraca verdes, mas falta a bateria (python 3.14), obrigatória no bin/forge-fechar
        (self.estado / "checks").write_text(checks(("bateria", "pass"), ("catraca", "pass"), ("outro", "skipping")))
        r = self.roda()
        self.assertEqual(r.returncode, 4, r.stdout + r.stderr)
        self.assertIn("bateria (python 3.14)", r.stdout)
        self.assertNotIn("checks verdes", r.stdout)
        self.assertNotIn(MERGE, r.stdout)

    def test_obrigatorio_pulado_para(self):
        self.pronta()
        (self.estado / "checks").write_text(checks(*VERDES[1:], ("bateria", "skipping")))
        r = self.roda()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("check obrigatório bateria fora de pass", r.stderr)
        self.assertNotIn(MERGE, r.stdout)

    def test_nunca_imprime_merge_automatico(self):
        """PROMOVER-SEM-AUTO-MERGE: em nenhum caminho (verde, pendente, sem check, vermelho, rótulo, dry-run) sai o --auto."""
        self.pronta()
        casos = {"verde": checks(*VERDES), "pendente": checks(("bateria", "pending")), "sem check": "",
                 "só push": checks(*VERDES, evento="push"), "vermelho": checks(("bateria", "fail")),
                 "rótulo": checks(*VERDES[:2], ("catraca", "fail"))}
        for caso, saida in casos.items():
            (self.estado / "checks").write_text(saida)
            r = self.roda()
            self.assertNotIn(AUTO, r.stdout + r.stderr, caso)
        r = self.roda("--dry-run")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn(AUTO, r.stdout + r.stderr)

    def test_le_os_checks_em_json_com_o_evento(self):
        self.pronta()
        self.roda()
        self.assertIn("pr checks 9 --json name,bucket,event,link", "\n".join(self.gh_chamadas()))

    def test_so_checks_do_push_nao_sao_verdes_e_nao_ha_merge(self):
        self.pronta()  # PROMOVER-SEM-AUTO (#371): logo após abrir o PR, só os checks do push da develop existem
        (self.estado / "checks").write_text(checks(*VERDES, evento="push"))
        r = self.roda()
        self.assertEqual(r.returncode, 4, r.stdout + r.stderr)
        self.assertNotIn("checks verdes", r.stdout)
        self.assertIn("nenhum check do evento pull_request", r.stdout)
        self.assertNotIn(MERGE, r.stdout)

    def test_check_do_push_nao_decide_o_vermelho_nem_o_verde(self):
        self.pronta()
        (self.estado / "checks").write_text(checks(("bateria", "fail", "push"), *VERDES))
        r = self.roda()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("checks verdes", r.stdout)
        (self.estado / "checks").write_text(checks(("bateria", "pass", "push"), ("bateria", "fail")))
        r = self.roda()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertNotIn(MERGE, r.stdout)

    def test_saida_que_nao_e_lista_json_para(self):
        self.pronta()
        for saida in ("bateria\tpass\t1m\turl\n", '{"name": "bateria"}'):
            (self.estado / "checks").write_text(saida)
            r = self.roda()
            self.assertEqual(r.returncode, 1, saida)
            self.assertIn("não consegui ler os checks", r.stderr)
            self.assertNotIn(MERGE, r.stdout)
        (self.estado / "checks").write_text("no checks reported on the 'develop' branch\n")
        r = self.roda()
        self.assertEqual(r.returncode, 4, r.stdout + r.stderr)
        self.assertNotIn(MERGE, r.stdout)

    def test_fetch_traz_a_develop_nova_do_remoto(self):
        self.pronta()
        outro = self.tmp / "outro"
        self.git("clone", "-q", "-b", "develop", str(self.remoto), str(outro), cwd=self.tmp)
        (outro / "docs" / "reviews" / "z.md").write_text(PARECER.format(p="z", v="aprovado"))  # só parecer: a release vale
        self.git("add", "docs", cwd=outro)
        self.git("commit", "-q", "-m", "docs: z", cwd=outro)
        self.git("push", "-q", "origin", "develop", cwd=outro)
        r = self.roda()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn(self.git("rev-parse", "origin/develop"), r.stdout)


class ContraMain(Promover):
    """P-N3: na release, o forge-check pr do pedido release-<versão> roda contra a main antes de abrir o PR."""

    def test_release_valendo_contra_a_main_passa_e_diz_o_comando(self):
        self.pronta()
        r = self.roda("--dry-run")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn(f"forge-check pr release-0.2.0 --ref {self.git('rev-parse', 'refs/remotes/origin/develop')} --base main", r.stdout)
        self.assertIn("valem contra a main", r.stdout)

    def test_parecer_da_release_desatualizado_para_antes_de_abrir_o_pr(self):
        self.pronta()
        self.avancar(codigo_py="x = 1\n")  # código depois do parecer da release
        r = self.roda()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("docs/reviews/release-0.2.0.md", r.stderr)
        self.assertIn("desatualizado", r.stderr)
        self.assertEqual(self.gh_chamadas(), [])

    def test_parecer_da_release_faltando_para(self):
        self.escrever(".claude-plugin/plugin.json", json.dumps({"name": "forge", "version": "0.2.0"}))
        self.avancar(CHANGELOG_md=CHANGELOG.format(np="", v="0.2.0"))
        r = self.roda()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("sem parecer para o pedido `release-0.2.0`", r.stderr)
        self.assertEqual(self.gh_chamadas(), [])


    def test_devops_e_seguranca_da_leva_nao_param_a_release(self):
        self.pronta(**{".github/workflows/ci.yml": "on: push\n"})  # gatilho de devops e de segurança na leva
        r = self.roda("--dry-run")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("não conta (devops e segurança", r.stdout)
        self.assertIn("docs/devops: revisao-devops: sem parecer", r.stdout)


class RetroDosErros(Promover):
    """E14.1058 (regra 1 dos erros): a release só passa com a retro dos erros da versão completa em ~/.forge-contrib."""

    def pedido_com_erro(self):
        pedido = self.tmp / ".forge-contrib" / "docs" / "pedidos" / "p.md"
        pedido.parent.mkdir(parents=True)
        pedido.write_text(ERRO_NA_JANELA, encoding="utf-8")

    def test_retro_completa_passa_e_diz(self):
        self.pronta()
        for args in (("--dry-run",), ("--conferir-ref", self.git("rev-parse", "HEAD"))):
            r = self.roda(*args)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("retro dos erros: 0.2.0", r.stdout)

    def test_sem_retro_a_release_para_antes_do_pr(self):
        self.pronta()
        self.retro.unlink()
        for args in ((), ("--conferir-ref", self.git("rev-parse", "HEAD"))):
            r = self.roda(*args)
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertIn("erros-0.2.0.md: ausente", r.stderr)
        self.assertEqual(self.gh_chamadas(), [])

    def test_erro_da_janela_fora_da_retro_para(self):
        self.pronta()
        self.pedido_com_erro()
        for args in (("--dry-run",), ("--conferir-ref", self.git("rev-parse", "HEAD"))):
            r = self.roda(*args)
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertIn("incompleta", r.stderr)
            self.assertIn("p@2026-01-01 12:00#", r.stderr)
            self.assertIn("fora da retro", r.stderr)

    def test_sem_versao_nova_nao_pede_retro(self):
        self.retro.unlink()
        self.pedido_com_erro()
        self.avancar(docs__reviews__d5b_md=PARECER.format(p="d5b", v="aprovado"))
        r = self.roda("--dry-run")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("retro dos erros", r.stdout + r.stderr)


class RetroDosErrosFalha(unittest.TestCase):
    """E14.1058: módulo dos erros ausente ou que cai: a promoção para (falha fechada)."""

    def setUp(self):
        spec = importlib.util.spec_from_file_location("promover_homolog", SCRIPT)
        self.mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.mod)
        self.tmp = Path(tempfile.mkdtemp(prefix="promover-erros-"))
        self.addCleanup(shutil.rmtree, self.tmp)

    def para(self, modulo):
        erro = io.StringIO()
        with mock.patch.object(self.mod, "FORGE_ERROS", modulo), redirect_stdout(io.StringIO()), redirect_stderr(erro), \
                self.assertRaises(SystemExit) as saida:
            self.mod.conferir_retro_de_erros("0.2.0")
        self.assertEqual(saida.exception.code, 1)
        return erro.getvalue()

    def test_modulo_ausente_ou_que_cai_para(self):
        self.assertIn("não conferida", self.para(self.tmp / "ausente.py"))
        caindo = self.tmp / "caindo.py"
        caindo.write_text("def falta_na_retro(raiz, versao):\n    raise RuntimeError('caiu')\n", encoding="utf-8")
        self.assertIn("RuntimeError('caiu')", self.para(caindo))


class ContraMainFalha(unittest.TestCase):
    """P-N3: forge-check que não roda, estoura o prazo ou cai sem veredito para a promoção (falha fechada)."""

    def setUp(self):
        spec = importlib.util.spec_from_file_location("promover_homolog", SCRIPT)
        self.mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.mod)

    def para(self, efeito):
        erro = io.StringIO()
        with mock.patch.object(self.mod.subprocess, "run", side_effect=[efeito]), redirect_stdout(io.StringIO()), \
                redirect_stderr(erro), self.assertRaises(SystemExit) as saida:
            self.mod.conferir_contra_main("origin/develop", "0.2.0")
        self.assertEqual(saida.exception.code, 1)
        return erro.getvalue()

    def test_prazo_estourado_para(self):
        self.assertIn("contra a main não rodou", self.para(subprocess.TimeoutExpired("forge-check", 300)))

    def test_forge_check_ausente_para(self):
        self.assertIn("contra a main não rodou", self.para(FileNotFoundError("forge-check")))

    def test_queda_sem_veredito_para(self):
        caiu = subprocess.CompletedProcess([], 1, stdout="", stderr="Traceback: erro\n")
        self.assertIn("Traceback: erro", self.para(caiu))
        self.assertIn("melhoria/release-0.2.0", self.para(caiu))


class ChecksObrigatorios(unittest.TestCase):
    """PROMOVER-SEM-AUTO-MERGE: os obrigatórios vêm de CHECKS_EXIGIDOS do bin/forge-fechar; sem a lista, nada de merge."""

    def setUp(self):
        spec = importlib.util.spec_from_file_location("promover_homolog", SCRIPT)
        self.mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.mod)
        self.tmp = Path(tempfile.mkdtemp(prefix="promover-obrig-"))
        self.addCleanup(shutil.rmtree, self.tmp)

    def le(self, texto):
        fechar = self.tmp / "forge-fechar"
        if texto is not None:
            fechar.write_text(texto, encoding="utf-8")
        with mock.patch.object(self.mod, "FORGE_FECHAR", fechar), redirect_stderr(io.StringIO()) as erro:
            try:
                return self.mod.checks_obrigatorios(), ""
            except SystemExit as saida:
                return saida.code, erro.getvalue()

    def test_le_os_nomes_do_forge_fechar_real(self):
        self.assertEqual(self.mod.checks_obrigatorios(), [n for n, _ in VERDES])

    def test_lista_ausente_vazia_ou_arquivo_faltando_para(self):
        for texto in (None, "#!/bin/bash\n", "readonly CHECKS_EXIGIDOS=()\n"):
            codigo, erro = self.le(texto)
            self.assertEqual(codigo, 1, texto)
            self.assertIn("nada a mesclar" if texto is None else "CHECKS_EXIGIDOS", erro, texto)
        self.assertEqual(self.le('readonly CHECKS_EXIGIDOS=("W/a b" "c")\n'), (["a b", "c"], ""))


class ConferirRef(Promover):
    """PH-1 (PROMOVER-CONFERIR): `--conferir-ref <sha40>` roda os passos 2 e 3 contra a origin/homolog, sem fetch nem gh."""

    def confere(self, sha=None):
        return self.roda("--conferir-ref", sha or self.git("rev-parse", "HEAD"))

    def test_parecer_reprovado_fora_da_homolog_da_rc_1_com_a_linha(self):
        self.avancar(docs__qa__x_md=PARECER.format(p="x", v="reprovado"))
        r = self.confere()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("docs/qa/x.md: parecer 'reprovado'", r.stderr)
        self.assertEqual(self.gh_chamadas(), [])

    def test_todos_aprovados_da_rc_0_sem_gh_e_sem_fetch(self):
        self.pronta()
        outro = self.tmp / "outro"
        self.git("clone", "-q", "-b", "develop", str(self.remoto), str(outro), cwd=self.tmp)
        self.git("commit", "-q", "--allow-empty", "-m", "feat: z", cwd=outro)
        self.git("push", "-q", "origin", "develop", cwd=outro)  # só o remoto sabe: o fetch mudaria a ref local
        antes = self.refs()
        r = self.confere()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("promovível", r.stdout)
        self.assertEqual((self.refs(), self.gh_chamadas()), (antes, []))

    def test_versao_nova_sem_entrada_no_changelog_da_rc_1(self):
        self.escrever(".claude-plugin/plugin.json", json.dumps({"name": "forge", "version": "0.2.0"}))
        self.avancar(CHANGELOG_md=CHANGELOG.format(np="", v="0.1.0"))
        r = self.confere()
        self.assertEqual(r.returncode, 1)
        self.assertIn("## [0.2.0]", r.stderr)

    def test_release_com_parecer_desatualizado_contra_a_main_da_rc_1(self):
        self.pronta()
        self.avancar(codigo_py="x = 1\n")
        r = self.confere()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("desatualizado", r.stderr)

    def test_ref_que_nao_e_sha40_de_commit_da_rc_1(self):
        sha = self.git("rev-parse", "HEAD")
        for valor in ("-x", "HEAD~0", "HEAD", sha[:12], "0" * 40, sha.upper()):
            r = self.roda(f"--conferir-ref={valor}")
            self.assertEqual(r.returncode, 1, valor)
            self.assertIn("40 hex", r.stderr, valor)
        for args in (("--conferir-ref", "-x"), ("--conferir-ref",)):
            self.assertEqual(self.roda(*args).returncode, 1, args)


class ConferirRefListaUnica(Promover):
    """FECHAR-1C-LISTA-UNICA (v049 E1.401, PR A): o --conferir-ref roda as quatro conferências e só para no fim, com
    `conferir-ref: N problema(s); não promovível` e rc 1."""

    def confere(self):
        return self.roda("--conferir-ref", self.git("rev-parse", "HEAD"))

    def test_a1_parecer_reprovado_e_versao_sem_entrada_dao_as_duas_linhas(self):
        self.escrever(".claude-plugin/plugin.json", json.dumps({"name": "forge", "version": "0.2.0"}))
        self.avancar(docs__qa__x_md=PARECER.format(p="x", v="reprovado"), CHANGELOG_md=CHANGELOG.format(np="", v="0.1.0"))
        r = self.confere()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("pareceres não aprovados", r.stderr)
        self.assertIn("CHANGELOG.md sem a entrada '## [0.2.0]'", r.stderr)
        self.assertIn("problema(s); não promovível", r.stderr)
        self.assertNotIn("promovível para a homolog", r.stdout)

    def test_a2_release_sem_retro_e_desatualizada_contra_a_main_da_as_duas_linhas(self):
        self.pronta()
        self.avancar(codigo_py="x = 1\n")
        self.retro.unlink()
        r = self.confere()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("erros-0.2.0.md: ausente", r.stderr)
        self.assertIn("contra a main: parecer desatualizado", r.stderr)
        self.assertIn("conferir-ref: 2 problema(s); não promovível", r.stderr)

    def test_a3_so_a_ultima_conferencia_falha_conta_1_e_da_rc_1(self):
        self.pronta()
        self.avancar(codigo_py="x = 1\n")
        r = self.confere()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("conferir-ref: 1 problema(s); não promovível", r.stderr)
        self.assertNotIn("promovível para a homolog", r.stdout)

    def test_a4_changelog_quebrado_nao_esconde_a_retro_da_versao_nova(self):
        self.escrever(".claude-plugin/plugin.json", json.dumps({"name": "forge", "version": "0.2.0"}))
        self.avancar(CHANGELOG_md=CHANGELOG.format(np="", v="0.1.0"))
        self.retro.unlink()
        r = self.confere()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("CHANGELOG.md sem a entrada '## [0.2.0]'", r.stderr)
        self.assertIn("erros-0.2.0.md: ausente", r.stderr)



class ConferirVersaoListaUnica(Promover):
    """FECHAR-1C-LISTA-UNICA (v049 E1.415, PR B): os três problemas de CHANGELOG de conferir_versao (entrada ausente,
    `[Não publicado]` com conteúdo e fragmento pendente) saem juntos num parar só, no --conferir-ref e na promoção."""

    def quebrado(self):
        self.escrever(".claude-plugin/plugin.json", json.dumps({"name": "forge", "version": "0.2.0"}))
        self.avancar(CHANGELOG_md=CHANGELOG.format(np="- sobrou\n", v="0.1.0"), changelog_d__novo_md="### Adicionado\n- x\n")

    def assert_tres_linhas(self, r):
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("CHANGELOG.md sem a entrada '## [0.2.0]'", r.stderr)
        self.assertIn("'## [Não publicado]' com conteúdo", r.stderr)
        self.assertIn("changelog.d/novo.md", r.stderr)
        self.assertIn("CHANGELOG: 3 problema(s)", r.stderr)

    def test_b1_changelog_sem_entrada_e_com_fragmento_da_as_linhas_juntas_no_conferir_ref(self):
        self.quebrado()
        r = self.roda("--conferir-ref", self.git("rev-parse", "HEAD"))
        self.assert_tres_linhas(r)
        self.assertIn("conferir-ref: 2 problema(s); não promovível", r.stderr)  # CHANGELOG conta 1 (um parar só) e a main 1

    def test_b1_promocao_lista_os_tres_com_rc_1(self):
        self.quebrado()
        r = self.roda("--dry-run")
        self.assert_tres_linhas(r)
        self.assertNotIn("promovível para a homolog", r.stdout)

    def test_sem_changelog_md_lista_a_entrada_e_o_fragmento(self):
        self.escrever(".claude-plugin/plugin.json", json.dumps({"name": "forge", "version": "0.2.0"}))
        self.git("rm", "-q", "CHANGELOG.md")
        self.avancar(changelog_d__novo_md="### Adicionado\n- x\n")
        r = self.roda("--dry-run")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("CHANGELOG.md sem a entrada '## [0.2.0]'", r.stderr)
        self.assertIn("changelog.d/novo.md", r.stderr)
        self.assertIn("CHANGELOG: 2 problema(s)", r.stderr)
        self.assertNotIn("Traceback", r.stderr)

    def test_versao_menor_continua_parando_antes_do_changelog(self):
        self.escrever(".claude-plugin/plugin.json", json.dumps({"name": "forge", "version": "0.0.9"}))
        self.avancar(changelog_d__novo_md="### Adicionado\n- x\n")
        r = self.roda("--dry-run")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("é menor que a da homolog", r.stderr)
        self.assertNotIn("changelog.d/novo.md", r.stderr)

class RefsPeloNomeInteiro(Promover):
    """E900.398: as refs se leem pelo nome inteiro e os objetos sem substituição; `--homolog` é o commit lido do remoto."""

    def reprovado(self):
        self.pronta()
        self.avancar(docs__qa__ruim_md=PARECER.format(p="ruim", v="reprovado"))
        return self.git("rev-parse", "HEAD")

    def recusa(self, r, motivo):
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn(motivo, r.stderr)

    def test_conferir_ref_com_ref_de_mesmo_nome_curto_le_a_remota(self):
        sha = self.reprovado()
        for ref in ("refs/heads/origin/homolog", "refs/tags/origin/homolog"):
            self.git("update-ref", ref, sha)
            with self.subTest(ref=ref):
                self.recusa(self.roda("--conferir-ref", sha), "docs/qa/ruim.md")
            self.git("update-ref", "-d", ref)

    def test_dry_run_com_ref_de_mesmo_nome_curto_le_a_remota(self):
        sha = self.reprovado()
        base = self.git("rev-parse", "refs/remotes/origin/homolog")
        for ref, alvo in (("refs/heads/origin/homolog", sha), ("refs/tags/origin/homolog", sha),
                          ("refs/heads/origin/develop", base), ("refs/tags/origin/develop", base)):
            self.git("update-ref", ref, alvo)
            with self.subTest(ref=ref):
                self.recusa(self.roda("--dry-run"), "docs/qa/ruim.md")
            self.git("update-ref", "-d", ref)

    def test_homolog_dada_vale_no_lugar_da_ref_local(self):
        sha = self.reprovado()
        homolog = self.git("rev-parse", "refs/remotes/origin/homolog")
        self.git("update-ref", "refs/remotes/origin/homolog", sha)
        self.recusa(self.roda("--conferir-ref", sha, "--homolog", homolog), "docs/qa/ruim.md")

    def test_homolog_que_nao_e_commit_ou_sem_conferir_ref_recusa(self):
        self.pronta()
        sha = self.git("rev-parse", "HEAD")
        for valor in ("origin/homolog", "0" * 40, ""):
            with self.subTest(valor=valor):
                self.recusa(self.roda("--conferir-ref", sha, f"--homolog={valor}"), "--homolog quer o sha")
        self.recusa(self.roda("--dry-run", "--homolog", sha), "--homolog só vale com --conferir-ref")

    def test_sem_a_origin_homolog_recusa(self):
        self.pronta()
        self.git("update-ref", "-d", "refs/remotes/origin/homolog")
        for args in (("--conferir-ref", self.git("rev-parse", "HEAD")), ("--dry-run",)):
            with self.subTest(args=args):
                self.recusa(self.roda(*args), "não achei a ref origin/homolog")

    def test_substituicao_nao_esconde_o_parecer_reprovado(self):
        sha = self.reprovado()
        self.git("replace", sha, self.git("rev-parse", "refs/remotes/origin/homolog"))
        self.recusa(self.roda("--conferir-ref", sha), "docs/qa/ruim.md")

    def test_release_com_substituicao_recusa_nos_dois_modos(self):
        self.pronta()
        sha = self.git("rev-parse", "HEAD")
        self.git("replace", self.git("rev-parse", "HEAD~1"), self.git("rev-parse", "refs/remotes/origin/homolog"))
        for args in (("--conferir-ref", sha), ("--dry-run",)):
            with self.subTest(args=args):
                self.recusa(self.roda(*args), "substituição de objeto")

    def test_estado_local_nao_salva_o_parecer_desatualizado(self):
        for estado in ESTADOS_LOCAIS:
            with self.subTest(estado=estado):
                sha, motivo = self.enganar(estado)
                self.recusa(self.roda("--conferir-ref", sha), motivo)
                self.recusa(self.roda("--dry-run"), motivo)
                self.tearDown()
                self.setUp()

    def test_estado_local_vale_no_worktree_e_com_git_common_dir_herdado(self):
        sha, motivo = self.enganar("enxerto")
        limpo = self.tmp / "limpo.git"
        shutil.copytree(self.proj / ".git", limpo)
        (limpo / "info" / "grafts").unlink()
        self.recusa(self.roda("--conferir-ref", sha, env={"GIT_COMMON_DIR": str(limpo)}), motivo)
        arvore = self.tmp / "arvore"
        self.git("worktree", "add", "-q", "--detach", str(arvore))
        self.proj = arvore
        self.recusa(self.roda("--conferir-ref", sha), motivo)

    def test_commit_graph_integro_nao_recusa(self):
        self.pronta()
        self.git("commit-graph", "write", "--reachable")
        r = self.roda("--conferir-ref", self.git("rev-parse", "HEAD"))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_alternate_com_acento_e_aspas_no_caminho_nao_recusa(self):
        self.pronta()
        self.git("commit-graph", "write", "--reachable")
        outro = self.tmp / COM_ACENTO
        self.git("clone", "-q", "--bare", str(self.proj), str(outro), cwd=self.tmp)
        remoto_sem_manutencao(outro)
        self.git("commit-graph", "write", "--reachable", cwd=outro)
        (self.proj / ".git" / "objects" / "info" / "alternates").write_text(f"{outro / 'objects'}\n", encoding="utf-8")
        for valor in ("true", "false"):
            self.git("config", "core.quotePath", valor)
            with self.subTest(quotePath=valor):
                r = self.roda("--conferir-ref", self.git("rev-parse", "HEAD"))
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_git_do_script_sem_o_aviso_de_descontinuado_no_stderr(self):
        self.pronta()
        r = self.roda("--dry-run")  # o stderr do processo: o do git não chega a quem roda
        self.assertEqual((r.returncode, r.stderr), (0, ""))

    def test_fetch_segue_com_a_configuracao_do_ambiente(self):
        self.pronta()
        self.git("remote", "set-url", "origin", "apelido:forge")
        r = self.roda(env={"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": f"url.{ORIGEM}.insteadOf",
                           "GIT_CONFIG_VALUE_0": "apelido:forge"})
        self.assertIn("[1] refs conferidas", r.stdout, r.stderr)


class ConferirRefSaida(unittest.TestCase):
    """C-3: no --conferir-ref, erro de opção e exceção saem com 1; fora dele, nada muda."""

    def setUp(self):
        spec = importlib.util.spec_from_file_location("promover_homolog", SCRIPT)
        self.mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.mod)

    def saida(self, argv, efeito):
        with mock.patch.object(self.mod, "principal", side_effect=efeito), mock.patch.object(sys, "argv", ["p", *argv]), \
                redirect_stderr(io.StringIO()):
            try:
                self.mod.main()
            except BaseException as e:  # noqa: BLE001 - o teste compara o que saiu
                return e
        return None

    def test_excecao_e_erro_de_opcao_viram_1_so_no_modo_de_leitura(self):
        sha = "a" * 40
        for argv in (["--conferir-ref", sha], [f"--conferir-ref={sha}"]):
            for efeito in (RuntimeError("x"), SystemExit(2)):
                e = self.saida(argv, efeito)
                self.assertEqual((type(e), getattr(e, "code", None)), (SystemExit, 1), (argv, efeito))
        self.assertIsInstance(self.saida(["--dry-run"], RuntimeError("x")), RuntimeError)
        self.assertEqual(self.saida(["--dry-run"], SystemExit(3)).code, 3)


class PromocaoP6Cancelado(lote.Ambiente):
    """PROMOCAO-P6-CANCELADO (v049 E1.13): no P6 do `bin/forge-fechar --promover`, a execução superada por outra mais nova do mesmo nome
    em success ou skipped sai da conta se terminou cancelled, ou em qualquer conclusão fora de success se o P3 achou cancelado o CI do push
    da marca. A forma é a do caso real da 0.48.4 (run 46491875052): jobs do push em cancelled e a checagem rápida em failure, o PR de
    promoção com os mesmos nomes em skipped e ids maiores. Falha ou cancelado sem execução mais nova verde ou pulada seguem parando."""
    ARVORE, RAPIDA = "árvore do PR já provada (push na develop)", "checagem rápida (push na develop)"
    VERDES_PR = ("bateria\t30\tcompleted\tsuccess", "bateria (python 3.14)\t31\tcompleted\tsuccess", "catraca\t32\tcompleted\tsuccess")

    def setUp(self):
        super().setUp()
        (self.proj / ".claude-plugin" / "plugin.json").write_text('{\n  "name": "forge",\n  "version": "0.9.0"\n}\n')
        self.git("commit", "-q", "-am", "chore(release): 0.9.0")
        self.marca = self.git("rev-parse", "HEAD")
        self.git("push", "-q", "origin", "develop")
        (self.estado / "base_final").write_text("homolog")

    def promover(self, push, linhas, verdes=VERDES_PR, **env):
        """push: a conclusão do run do push na develop no commit da marca (o que o P3 lê); linhas: os check-runs da marca."""
        (self.estado / f"runs_{self.marca}").write_text(f"46491875052\tcompleted\t{push}\n")
        (self.estado / f"check_runs_{self.marca}").write_text("".join(f"{l}\n" for l in (*linhas, *verdes)))
        return self.fechar("release-0.9.0", "--promover", self.marca, "--espera", "0", **env)

    def assert_promoveu(self, r):
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(len(self.merges()), 1, r.stdout)
        self.assertIn("promovida: a homolog recebeu o commit da marca", r.stdout)

    def assert_parou(self, r, texto):
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn(f"parou no passo P6: {texto}", r.stderr)
        self.assertEqual(self.merges(), [])

    def test_push_cancelado_da_marca_superado_pelo_skipped_do_pr_promove(self):
        r = self.promover("cancelled", [f"{self.RAPIDA}\t5\tcompleted\tskipped",  # vale a mais nova das verdes ou puladas, não a primeira lida
                                        f"{self.ARVORE}\t10\tcompleted\tcancelled", f"{self.RAPIDA}\t11\tcompleted\tfailure",
                                        f"{self.ARVORE}\t20\tcompleted\tskipped", f"{self.RAPIDA}\t21\tcompleted\tskipped",
                                        "bateria\t40\tcompleted\tskipped"])  # o exigido verde segue verde ao lado do skipped mais novo
        self.assertIn("sem a prova da develop, decide o CI do PR de promoção", r.stderr)
        self.assert_promoveu(r)

    def test_cancelado_superado_promove_mesmo_com_o_push_verde(self):
        self.assert_promoveu(self.promover("success", [f"{self.ARVORE}\t10\tcompleted\tcancelled", f"{self.ARVORE}\t20\tcompleted\tskipped"]))

    def test_falha_de_verdade_para(self):
        casos = {
            "push verde: a falha superada fica": ("success", [f"{self.RAPIDA}\t11\tcompleted\tfailure", f"{self.RAPIDA}\t21\tcompleted\tskipped"]),
            "falha mais nova que o skipped": ("cancelled", [f"{self.RAPIDA}\t20\tcompleted\tskipped", f"{self.RAPIDA}\t25\tcompleted\tfailure"]),
            "falha sem execução mais nova": ("cancelled", [f"{self.RAPIDA}\t11\tcompleted\tfailure"]),
        }
        for caso, (push, linhas) in casos.items():
            with self.subTest(caso):
                self.setUp()
                self.assert_parou(self.promover(push, linhas), f"o check-run {self.RAPIDA} do head {self.marca[:12]} terminou em failure")

    def test_cancelado_sem_execucao_mais_nova_verde_ou_pulada_para(self):
        parte = "suíte (push na develop, python 3.12, parte 1/5)"  # a parte expandida não tem o mesmo nome no PR
        for linhas in ([f"{parte}\t10\tcompleted\tcancelled"], [f"{parte}\t10\tcompleted\tcancelled", f"{parte}\t20\tcompleted\tfailure"]):
            with self.subTest(linhas=linhas):
                self.setUp()
                self.assert_parou(self.promover("cancelled", linhas), f"o check-run {parte} do head {self.marca[:12]} terminou em")

    def test_exigido_so_cancelado_e_pulado_fica_ausente_e_para(self):
        r = self.promover("cancelled", ["catraca\t40\tcompleted\tcancelled", "catraca\t41\tcompleted\tskipped"], verdes=self.VERDES_PR[:2])
        self.assert_parou(r, f"o check obrigatório catraca do head {self.marca[:12]} não está verde (completed/success) na execução mais "
                             "recente (lida: ausente)")

    def test_o_ambiente_nao_liga_o_p3_cancelado(self):
        r = self.promover("success", [f"{self.RAPIDA}\t11\tcompleted\tfailure", f"{self.RAPIDA}\t21\tcompleted\tskipped"], p3_cancelado="1")
        self.assert_parou(r, f"o check-run {self.RAPIDA} do head {self.marca[:12]} terminou em failure")


class Executavel(unittest.TestCase):
    def test_script_e_executavel(self):
        self.assertTrue(os.access(SCRIPT, os.X_OK))


class LeitoresConcordam(unittest.TestCase):
    """E1.2436 (A1 e A2 do review): o frontmatter_limpo e o ler_frontmatter do forge-check dão o mesmo veredito (zero erro
    ou erro) em cada forma; se a regex ou a regra de uma fonte mudar sem a outra, este teste cai."""

    def test_mesmo_veredito_que_o_forge_check(self):
        from importlib.machinery import SourceFileLoader
        carregador = SourceFileLoader("forge_check", str(RAIZ / "bin" / "forge-check"))
        forge_check = importlib.util.module_from_spec(importlib.util.spec_from_loader("forge_check", carregador))
        carregador.exec_module(forge_check)
        spec = importlib.util.spec_from_file_location("promover_homolog", SCRIPT)
        promover = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(promover)
        casos = {
            "limpo": ANTIGO, "crlf": trocar(ANTIGO, "\n", "\r\n"), "branco": trocar(ANTIGO, "pedido: velho", "\npedido: velho"),
            "lista": trocar(ANTIGO, "pedido: velho", "pedido: [a, b]"), "sem espaço": trocar(ANTIGO, "contrato: 0", "contrato:0"),
            "indentada": trocar(ANTIGO, "contrato: 0", " contrato: 0"), "maiuscula": trocar(ANTIGO, "pedido", "Pedido"),
            "repetida": trocar(ANTIGO, "contrato: 0", "contrato: 1\ncontrato: 0"), "digito": trocar(ANTIGO, "pedido", "1pedido"),
            "lista sem ]": trocar(ANTIGO, "pedido: velho", "pedido: [a, b"), "lista sem [": trocar(ANTIGO, "pedido: velho", "pedido: a]"),
            "sem fechamento": "---\ntipo: review\ncontrato: 0\n# corpo\n",
            "separador na primeira linha": "---\rcontrato: 0\n---\n", "sem abertura": "contrato: 0\n---\n",
        }
        for nome, texto in casos.items():
            with self.subTest(nome):
                self.assertEqual(promover.frontmatter_limpo(texto), forge_check.ler_frontmatter(texto)[1] == [])


if __name__ == "__main__":
    unittest.main()
