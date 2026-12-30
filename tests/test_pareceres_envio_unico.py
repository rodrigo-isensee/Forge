"""v052 E900.14 (PARECERES-ENVIO-UNICO): `forge-enviar-pareceres` junta os commits de parecer dos revisores na branch do PR e faz um
envio só. Sem rede: o `gh` falso de tests/test_forge_pareceres.py e um repositório nu local como destino do envio; um gancho
pre-push do teste conta os envios (e prova que o comando não o pula)."""
import re
import shlex
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_forge_pareceres as tfp  # noqa: E402  (o módulo, não as classes: os testes dele não rodam de novo aqui)
from ambiente_git import remoto_sem_manutencao, sem_manutencao  # noqa: E402

COMANDO = tfp.RAIZ / "bin" / "forge-enviar-pareceres"
PASTA = {"review": "docs/reviews", "qa": "docs/qa", "revisao-seguranca": "docs/security"}
CONTEXTO = {"review": "parecer-review", "qa": "parecer-qa", "revisao-seguranca": "parecer-seguranca"}
MARCAS = ("CHERRY_PICK_HEAD", "REVERT_HEAD", "MERGE_HEAD", "sequencer", "rebase-merge", "rebase-apply")
# v052 E900.216: o texto da recusa por marca; `{git}` é o `git -C <raiz absoluta>` que o comando sugere
QUIT = "{op} parado: `{git} {op} --quit` o encerra e deixa os arquivos como estão; `--abort` apagaria a resolução e os commits da sequência"
REBASE = ("rebase parado: resolva, dê `git add` e rode `{git} rebase --continue`; `--abort` apagaria a resolução e as mudanças não "
          "gravadas")
SEM_HEAD = "rebase parado sem `head-name`, que o git não continua: `{git} rebase --quit` o encerra e deixa os arquivos como estão"
SAIDAS = {
    "CHERRY_PICK_HEAD": QUIT.replace("{op}", "cherry-pick"),
    "REVERT_HEAD": QUIT.replace("{op}", "revert"),
    "MERGE_HEAD": "merge parado: resolva, dê `git add` e rode `{git} merge --continue`; `--abort` apagaria a resolução",
    "sequencer": ("sequência de cherry-pick ou revert parada (o `git status` pode não mostrar): `{git} cherry-pick --quit`; os commits "
                  "já feitos ficam, os que faltam não entram"),
    "rebase-merge": SEM_HEAD,  # as pastas que os testes criam não têm `head-name`
    "rebase-apply": SEM_HEAD,
}
PATCHES = ("aplicação de patches parada: resolva, dê `git add` e rode `{git} am --continue`; `--abort` apagaria a resolução e os "
           "patches já aplicados")


class EnvioUnico(tfp.GhFalso):
    publicado, registrar, URL = tfp.Ler.publicado, tfp.Ler.registrar, tfp.Ler.URL

    def setUp(self):
        super().setUp()
        self.env = sem_manutencao({**self.env, "PATH": f"{self.bin}:/usr/bin:/bin", "GH_FALSO": str(self.tmp)})
        self.nu, self.statuses, self.copias = self.tmp / "origem.git", [], {}
        self.git("init", "-q", "--bare", str(self.nu))
        remoto_sem_manutencao(self.nu)
        self.git("switch", "-q", "-c", tfp.BRANCH)
        self.git("config", "remote.origin.pushurl", str(self.nu))
        self.git("config", "user.name", "Quem Junta"), self.git("config", "user.email", "junta@t")
        self.git("push", "-q", "origin", tfp.BRANCH)
        gancho = self.repo / ".git" / "hooks" / "pre-push"
        gancho.parent.mkdir(exist_ok=True)
        gancho.write_text(f"#!/bin/sh\necho envio >> '{self.tmp}/envios.log'\n", encoding="utf-8")
        gancho.chmod(0o755)
        self.estado(pr_view={"number": 7, "headRefName": tfp.BRANCH, "url": "https://github.com/dono/repo/pull/7",
                             "commits": [{"oid": self.sha}]})

    def git(self, *args, cwd=None):
        r = subprocess.run(["git", *args], cwd=cwd or self.repo, env=self.env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.strip()

    def commitar(self, copia, nome, texto, papel):
        arquivo = copia / nome
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        arquivo.write_text(texto, encoding="utf-8")
        self.git("add", nome, cwd=copia)
        self.git("-c", f"user.name={papel}", "-c", f"user.email={papel}@t", "commit", "-q", "-m", f"parecer de {papel}", cwd=copia)

    def revisor(self, tipo, veredito="aprovado", publica=True, mais=""):
        """A cópia do revisor com o commit do parecer e, com `publica`, o status do `publicar` no head do PR."""
        copia = self.tmp / f"copia-{tipo}"
        self.git("clone", "-q", str(self.repo), str(copia))
        texto = tfp.parecer(self.sha, veredito, tipo)
        self.commitar(copia, f"{PASTA[tipo]}/v9.md", texto + mais, tipo)
        if publica:
            self.publicar_status(tipo, texto, veredito)
        self.copias[tipo] = copia
        return copia

    def publicar_status(self, tipo, texto, veredito="aprovado", sha=None):
        n = len(self.statuses) + 1
        s = self.publicado(id_=600 + n, texto=texto, veredito=veredito, contexto=CONTEXTO[tipo], sha=sha,
                           state="success" if veredito == "aprovado" else "failure")
        self.statuses.append(s | {"id": n, "created_at": f"2026-12-24T10:00:{n:02d}Z"})

    def os_tres(self):
        for tipo in PASTA:
            self.revisor(tipo)

    def rodar(self, agregado="todos os exigidos", login="dono", copias=None, pedido=tfp.PEDIDO, cwd=None, **ambiente):
        agregados = [] if agregado is None else [{"context": "pareceres", "state": "success", "creator": {"login": login},
                                                  "description": agregado, "id": 90, "created_at": "2026-12-24T11:00:00Z"}]
        por_commit = {self.sha: [self.statuses[::-1] + agregados]} | getattr(self, "outros", {})
        self.estado(por_commit=por_commit)
        return subprocess.run([sys.executable, "-I", str(COMANDO), pedido, *map(str, copias or self.copias.values())],
                              cwd=cwd or self.repo, env=sem_manutencao({**self.env, **ambiente}), capture_output=True, text=True,
                              timeout=60)

    def envios(self):
        log = self.tmp / "envios.log"
        return len(log.read_text(encoding="utf-8").splitlines()) if log.exists() else 0

    def recusa(self, r, motivo):
        """Recusou com o motivo, sem enviar e com a branch no head de antes."""
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn(motivo, r.stderr)
        self.assertEqual(self.envios(), 0)
        self.assertEqual(self.git("rev-parse", "HEAD"), self.sha)
        self.assertEqual(self.git("rev-parse", tfp.BRANCH, cwd=self.nu), self.sha)

    def test_junta_os_tres_num_envio_so(self):
        self.os_tres()
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.envios(), 1)
        novo = self.git("rev-parse", "HEAD")
        self.assertEqual(self.git("rev-parse", tfp.BRANCH, cwd=self.nu), novo)
        commits = self.git("rev-list", "--reverse", f"{self.sha}..HEAD").split()
        self.assertEqual(len(commits), 3)
        for tipo, c in zip(PASTA, commits):  # cada commit segue do papel que o escreveu, só com o documento dele
            with self.subTest(tipo=tipo):
                self.assertEqual(self.git("log", "-1", "--format=%an %s", c), f"{tipo} parecer de {tipo}")
                self.assertEqual(self.git("diff-tree", "-r", "--no-commit-id", "--name-only", c), f"{PASTA[tipo]}/v9.md")
                self.assertIn(f"{CONTEXTO[tipo]} commit={c}", r.stdout)
        self.assertIn(f"fim=ok pr=7 pareceres=3 envios=1 head={novo}", r.stdout)

    def test_reprovado_tambem_sobe(self):
        self.revisor("review"), self.revisor("qa", "reprovado"), self.revisor("revisao-seguranca")
        r = self.rodar("faltam: parecer-qa")
        self.assertEqual((r.returncode, self.envios()), (0, 1), r.stderr)

    def test_imprime_a_linha_de_parecer_conferido_de_cada_papel(self):
        """v052 E900.1297: a linha sai pronta para o `## Histórico`, com o commit junto (não o da cópia), e o `forge-check` a lê."""
        self.revisor("review"), self.revisor("qa", "reprovado"), self.revisor("revisao-seguranca")
        r = self.rodar("faltam: parecer-qa")
        linhas = [linha for linha in r.stdout.splitlines() if linha.startswith("- ")]
        commits = self.git("rev-list", "--reverse", f"{self.sha}..HEAD").split()
        self.assertEqual((len(linhas), len(commits)), (3, 3), r.stdout + r.stderr)
        for linha, tipo, c in zip(linhas, PASTA, commits):
            with self.subTest(tipo=tipo):
                veredito = "reprovado" if tipo == "qa" else "aprovado"
                self.assertRegex(linha, rf"^- \d{{4}}-\d\d-\d\d \d\d:\d\d: PR 7 parecer conferido {c} "
                                        rf"\({tipo}, {PASTA[tipo]}/v9\.md, {veredito} sobre {self.sha}\); enviado$")
                self.assertEqual(tfp.fc().PARECER_CONFERIDO.match(linha)[1], c)

    def test_parecer_sozinho_sai_pelo_mesmo_comando(self):
        self.revisor("qa")
        r = self.rodar()
        self.assertEqual((r.returncode, self.envios()), (0, 1), r.stderr)
        self.assertEqual(r.stdout.count(" parecer conferido "), 1)

    def test_recusa_a_falta_de_um_exigido_nao_publicado(self):
        self.revisor("review"), self.revisor("qa")
        self.recusa(self.rodar("faltam: parecer-seguranca"), "falta o commit de: parecer-seguranca")

    def test_recusa_a_falta_da_copia_de_um_publicado(self):
        self.os_tres()
        del self.copias["qa"]
        self.recusa(self.rodar(), "falta o commit de: parecer-qa")

    def test_recusa_sem_a_lista_dos_exigidos(self):
        self.os_tres()
        for agregado, login in ((None, "dono"), ("recalculando depois de parecer-qa", "dono"), ("todos os exigidos", "outra")):
            with self.subTest(agregado=agregado, login=login):
                self.recusa(self.rodar(agregado, login), "não diz quais pareceres")

    def test_recusa_parecer_sem_autoria_publicada(self):
        self.revisor("review"), self.revisor("qa", publica=False), self.revisor("revisao-seguranca")
        self.recusa(self.rodar(), "parecer-qa: sem publicação")

    def test_recusa_texto_diferente_do_publicado(self):
        self.revisor("review"), self.revisor("qa", mais="\nAdendo.\n"), self.revisor("revisao-seguranca")
        self.recusa(self.rodar(), "parecer-qa: sem publicação")

    def codigo_novo(self, nome):
        """Outro commit de código no PR, com o arquivo `nome`; devolve o head de antes."""
        velho = self.sha
        (self.repo / nome).write_text("código\n", encoding="utf-8")
        self.git("add", nome)
        self.git("commit", "-q", "-m", "código novo")
        self.git("push", "-q", "origin", tfp.BRANCH)
        (self.tmp / "envios.log").unlink()  # o envio do código não é do comando
        self.sha = self.git("rev-parse", "HEAD")
        self.estado(prs=[self.estado()["prs"][0] | {"headRefOid": self.sha}],
                    pr_view=self.estado()["pr_view"] | {"commits": [{"oid": velho}, {"oid": self.sha}]})
        return velho

    def qa_do_commit_velho(self):
        """O QA publicou no commit anterior do PR; o código mudou depois. Devolve o texto dele, que é daquele commit."""
        velho = self.codigo_novo("versionado.py")
        texto = tfp.parecer(velho, tipo="qa")
        self.publicar_status("qa", texto, sha=velho)
        self.outros = {velho: [[self.statuses[0]]]}
        self.revisor("review"), self.revisor("revisao-seguranca")
        del self.statuses[0]
        return texto

    def test_recusa_parecer_de_outro_commit_de_codigo(self):
        texto, copia = self.qa_do_commit_velho(), self.tmp / "copia-qa"
        self.git("clone", "-q", str(self.repo), str(copia))
        self.commitar(copia, "docs/qa/v9.md", texto, "qa")
        self.copias["qa"] = copia
        self.recusa(self.rodar(), "parecer-qa: sem publicação")

    def test_parecer_de_outro_commit_so_falta_se_o_head_o_exige(self):
        self.qa_do_commit_velho()
        self.recusa(self.rodar("faltam: parecer-qa"), "falta o commit de: parecer-qa")
        r = self.rodar()
        self.assertEqual((r.returncode, self.envios()), (0, 1), r.stderr)

    def seguranca_da_rodada_anterior(self, mudou, commitado=None):
        """A segurança publicou e enviou no commit anterior; o conserto mudou o arquivo `mudou`; só review e QA revalidam no head novo.
        `commitado`: o texto do documento na branch, se não for o publicado."""
        origem = self.sha
        texto = tfp.parecer(origem, tipo="revisao-seguranca")
        self.publicar_status("revisao-seguranca", texto, sha=origem)
        self.outros = {origem: [[self.statuses[0]]]}
        self.commitar(self.repo, "docs/security/v9.md", commitado or texto, "revisao-seguranca")
        (self.repo / mudou).parent.mkdir(exist_ok=True)
        enviado = self.git("rev-parse", "HEAD")
        self.codigo_novo(mudou)
        self.estado(pr_view=self.estado()["pr_view"] | {"commits": [{"oid": c} for c in (origem, enviado, self.sha)]})
        self.revisor("review"), self.revisor("qa")
        del self.statuses[0]
        return texto

    def test_parecer_herdado_que_segue_valendo_nao_falta(self):
        """v052 E900.1322: o conserto só de teste deixa a segurança em `revalida: não`; os outros dois saem num envio só."""
        self.seguranca_da_rodada_anterior("tests/test_app.py")
        r = self.rodar("faltam: parecer-seguranca")
        self.assertEqual((r.returncode, self.envios()), (0, 1), r.stderr)
        self.assertIn("pareceres=2 envios=1", r.stdout)
        self.assertNotIn("parecer-seguranca", r.stdout)

    def test_parecer_herdado_com_o_dominio_mudado_falta(self):
        texto = self.seguranca_da_rodada_anterior("bin/app.py")
        self.recusa(self.rodar("faltam: parecer-seguranca"), "falta o commit de: parecer-seguranca")
        # o `commit:` trocado só na árvore, sem commit, não o faz valer
        doc = self.repo / "docs" / "security" / "v9.md"
        doc.write_text(re.sub(r"(?m)^commit: .*$", f"commit: {self.sha}", texto), encoding="utf-8")
        self.recusa(self.rodar("faltam: parecer-seguranca"), "falta o commit de: parecer-seguranca")

    def test_parecer_herdado_diferente_do_publicado_falta(self):
        self.seguranca_da_rodada_anterior("tests/test_app.py", commitado=tfp.parecer(self.sha, tipo="revisao-seguranca") + "\nAdendo.\n")
        self.recusa(self.rodar("faltam: parecer-seguranca"), "falta o commit de: parecer-seguranca")

    def test_git_herdado_de_um_hook_nao_troca_a_raiz(self):
        self.os_tres()
        r = self.rodar(GIT_DIR=str(self.nu))
        self.assertEqual((r.returncode, self.envios()), (0, 1), r.stderr)

    def test_recusa_commit_que_toca_outro_arquivo(self):
        for tipo, nome in (("review", "bin/x.py"), ("qa", "docs/reviews/v9.md")):
            with self.subTest(nome=nome):
                copia = self.revisor(tipo)
                (copia / nome).parent.mkdir(parents=True, exist_ok=True)
                (copia / nome).write_text("x\n", encoding="utf-8")
                self.git("add", nome, cwd=copia)
                self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--amend", "--no-edit", cwd=copia)
                self.recusa(self.rodar(copias=[copia]), "só o documento do papel")

    def test_recusa_arquivo_unico_que_nao_e_parecer(self):
        for i, (nome, modo) in enumerate((("bin/x.py", 0o644), ("docs/qa/sub/v9.md", 0o644), ("docs/reviews/_modelo.md", 0o644), ("docs/qa/v9.md", 0o755))):
            with self.subTest(nome=nome):
                copia = self.tmp / f"copia-{i}"
                self.git("clone", "-q", str(self.repo), str(copia))
                (copia / nome).parent.mkdir(parents=True, exist_ok=True)
                (copia / nome).touch(modo)
                self.commitar(copia, nome, "x\n", "qa")
                # o pedido casa com o nome: quem recusa é a pasta, o predicado ou o modo, não o nome do documento
                self.recusa(self.rodar(copias=[copia], pedido=Path(nome).stem), "só o documento do papel")

    def test_recusa_copia_com_mais_de_um_commit_ou_nenhum(self):
        copia = self.revisor("review")
        self.commitar(copia, "docs/reviews/v9.md", "outro\n", "review")
        self.recusa(self.rodar(), "um commit só sobre o head do PR")
        limpa = self.tmp / "limpa"
        self.git("clone", "-q", str(self.repo), str(limpa))
        self.recusa(self.rodar(copias=[limpa]), "um commit só sobre o head do PR")

    def test_recusa_copia_que_nao_se_le(self):
        self.recusa(self.rodar(copias=[self.tmp / "nada"]), "não li o commit")

    def test_recusa_branch_protegida(self):
        self.git("switch", "-q", "develop")
        self.estado(prs=[self.estado()["prs"][0] | {"headRefName": "develop"}])
        self.revisor("review")
        self.recusa(self.rodar(), "branch protegida")

    def test_juncao_que_falha_volta_ao_head(self):
        """Um arquivo solto no caminho de um parecer para a junção no 1.º commit ou no meio: nada sobe e a branch volta ao head."""
        self.os_tres()
        for tipo in ("review", "qa"):
            with self.subTest(tipo=tipo):
                solto = self.repo / PASTA[tipo] / "v9.md"
                solto.parent.mkdir(parents=True, exist_ok=True)
                solto.write_text("solto\n", encoding="utf-8")
                self.recusa(self.rodar(), "git cherry-pick falhou")
                self.assertEqual(solto.read_text(encoding="utf-8"), "solto\n")
                self.assertFalse((self.repo / ".git" / "sequencer").exists())
                solto.unlink()

    def test_recusa_a_raiz_com_mudanca_no_indice(self):
        """Arquivo novo, mudado ou só anunciado (`add -N`) no índice: recusa antes de juntar, com o arquivo e o índice intactos (S1)."""
        self.codigo_novo("versionado.py")
        self.os_tres()
        for nome, opcoes in (("novo.py", ()), ("versionado.py", ()), ("anunciado.py", ("-N",))):
            with self.subTest(nome=nome):
                arquivo = self.repo / nome
                arquivo.write_text("trabalho\n", encoding="utf-8")
                self.git("add", *opcoes, nome)
                antes = self.git("status", "--porcelain")
                self.recusa(self.rodar(), "mudança no índice")
                self.assertEqual(arquivo.read_text(encoding="utf-8"), "trabalho\n")
                self.assertEqual(self.git("status", "--porcelain"), antes)
                self.git("reset", "-q", "HEAD", "--", nome)  # o próximo caso parte do índice limpo

    def test_mudanca_fora_do_indice_nao_se_perde(self):
        """Arquivo versionado mudado e arquivo solto, sem `git add`: ficam na junção que para no meio e na que envia."""
        self.codigo_novo("versionado.py")
        self.os_tres()
        mudado, novo = self.repo / "versionado.py", self.repo / "novo.py"
        barra = self.repo / PASTA["qa"] / "v9.md"
        barra.parent.mkdir(parents=True, exist_ok=True)
        for arquivo in (mudado, novo, barra):
            arquivo.write_text("trabalho\n", encoding="utf-8")
        self.recusa(self.rodar(), "git cherry-pick falhou")
        self.assertEqual([a.read_text(encoding="utf-8") for a in (mudado, novo, barra)], ["trabalho\n"] * 3)
        barra.unlink()
        r = self.rodar()
        self.assertEqual((r.returncode, self.envios()), (0, 1), r.stderr)
        self.assertEqual([a.read_text(encoding="utf-8") for a in (mudado, novo)], ["trabalho\n"] * 2)

    def operacao_parada(self, *comandos):
        """Na raiz, dois commits vazios num ramo de lado e, de volta à branch do PR, os `comandos` (o que para uma operação)."""
        self.git("switch", "-q", "-c", "lado")
        for nome in ("um", "dois"):
            self.git("commit", "-q", "--allow-empty", "-m", nome)
        self.git("switch", "-q", tfp.BRANCH)
        for comando in comandos:
            subprocess.run(["git", *comando], cwd=self.repo, env=self.env, capture_output=True)
        self.assertEqual(self.git("rev-parse", "HEAD"), self.sha)
        self.assertEqual(self.git("status", "--porcelain", "--untracked-files=no"), "")

    def marcas(self):
        return [m for m in MARCAS if (self.repo / ".git" / m).exists()]

    def test_cherry_pick_parado_segue_la(self):
        self.os_tres()
        self.operacao_parada(("cherry-pick", "lado~1"))
        self.assertEqual(self.marcas(), ["CHERRY_PICK_HEAD"])
        self.recusa(self.rodar(), "operação do git em curso na raiz (CHERRY_PICK_HEAD): ")
        self.assertEqual(self.marcas(), ["CHERRY_PICK_HEAD"])

    def test_sequencia_parada_entre_dois_commits_segue_la(self):
        self.os_tres()
        self.operacao_parada(("cherry-pick", "lado~1", "lado"), ("reset", "-q"))
        self.assertEqual(self.marcas(), ["sequencer"])
        self.recusa(self.rodar(), "operação do git em curso na raiz (sequencer): ")
        self.assertEqual(self.marcas(), ["sequencer"])

    def test_rebase_parado_com_o_head_solto_diz_qual(self):
        self.codigo_novo("versionado.py")
        self.os_tres()
        subprocess.run(["git", "rebase", "--force-rebase", "--exec", "false", "HEAD~1"], cwd=self.repo, env=self.env,
                       capture_output=True)
        r = self.rodar()
        self.assertEqual((r.returncode, self.envios()), (1, 0), r.stdout + r.stderr)
        self.assertIn(self.saida("rebase-merge", REBASE), r.stderr)  # o rebase que o git deixa tem `head-name`
        self.assertEqual(self.marcas(), ["rebase-merge"])

    def saida(self, marcas, texto, raiz=None):
        """O trecho da recusa: as `marcas` achadas e o `texto` da primeira, com o comando que leva a `raiz`."""
        git = f"git -C {shlex.quote(str((raiz or self.repo).resolve()))}"
        return f"operação do git em curso na raiz ({marcas}): {texto.format(git=git)}; nada foi enviado"

    def sem_abort_sugerido(self, r):
        self.assertNotRegex(r.stderr, r"`git [^`]*--abort")

    def sugerido(self, r):
        comandos = re.findall(r"`(git -C [^`]+)`", r.stderr)
        self.assertEqual(len(comandos), 1, r.stderr)
        return shlex.split(comandos[0])

    def test_recusa_cada_marca_de_operacao(self):
        self.os_tres()
        for marca in MARCAS:
            with self.subTest(marca=marca):
                alvo = self.repo / ".git" / marca
                alvo.write_text(f"{self.sha}\n", encoding="utf-8") if marca.endswith("_HEAD") else alvo.mkdir()
                r = self.rodar()
                self.recusa(r, self.saida(marca, SAIDAS[marca]))
                self.sem_abort_sugerido(r)
                self.assertEqual(self.marcas(), [marca])
                alvo.unlink() if alvo.is_file() else alvo.rmdir()
        r = self.rodar()
        self.assertEqual((r.returncode, self.envios()), (0, 1), r.stderr)

    def test_rebase_apply_com_applying_e_aplicacao_de_patches(self):
        self.os_tres()
        pasta = self.repo / ".git" / "rebase-apply"
        pasta.mkdir()
        (pasta / "applying").touch()
        r = self.rodar()
        self.recusa(r, self.saida("rebase-apply", PATCHES))
        self.sem_abort_sugerido(r)
        pasta.rename(self.repo / ".git" / "rebase-merge")  # o `applying` só vale dentro de `rebase-apply`
        self.recusa(self.rodar(), self.saida("rebase-merge", SAIDAS["rebase-merge"]))

    def test_com_varias_marcas_so_a_primeira_tem_saida(self):
        self.os_tres()
        (self.repo / ".git" / "CHERRY_PICK_HEAD").write_text(f"{self.sha}\n", encoding="utf-8")
        (self.repo / ".git" / "rebase-merge").mkdir()
        r = self.rodar()
        self.recusa(r, self.saida("CHERRY_PICK_HEAD, rebase-merge", SAIDAS["CHERRY_PICK_HEAD"]))
        self.sugerido(r)  # um comando só
        self.assertNotIn(" rebase --", r.stderr)

    def test_rebase_com_head_name_segue_com_continue(self):
        self.os_tres()
        for marca in ("rebase-merge", "rebase-apply"):
            with self.subTest(marca=marca):
                pasta = self.repo / ".git" / marca
                pasta.mkdir()
                (pasta / "head-name").write_text(f"refs/heads/{tfp.BRANCH}\n", encoding="utf-8")
                r = self.rodar(copias=[*self.copias.values(), "--raiz", self.repo], cwd=self.tmp)
                self.recusa(r, self.saida(marca, REBASE))
                shutil.rmtree(pasta)

    def test_o_comando_sugerido_encerra_o_rebase_sem_head_name(self):
        """A raiz se lê de outra pasta: o `head-name` é procurado nela. O `--continue` o git recusa nesse estado."""
        self.os_tres()
        solto = self.repo / "solto.py"
        solto.write_text("trabalho\n", encoding="utf-8")
        for marca in ("rebase-merge", "rebase-apply"):
            with self.subTest(marca=marca):
                (self.repo / ".git" / marca).mkdir()
                antes = self.git("status", "--porcelain")
                r = self.rodar(copias=[*self.copias.values(), "--raiz", self.repo], cwd=self.tmp)
                self.recusa(r, self.saida(marca, SEM_HEAD))
                comando = self.sugerido(r)
                self.assertEqual(comando[-2:], ["rebase", "--quit"])
                seguir = subprocess.run([*comando[:-1], "--continue"], cwd=self.tmp, env=self.env, capture_output=True, timeout=30)
                self.assertNotEqual(seguir.returncode, 0)
                self.assertEqual(self.marcas(), [marca])
                subprocess.run(comando, cwd=self.tmp, env=self.env, check=True, capture_output=True, timeout=30)
                self.assertEqual(self.marcas(), [])
                self.assertEqual(self.git("status", "--porcelain"), antes)
                self.assertEqual(solto.read_text(encoding="utf-8"), "trabalho\n")

    def test_o_comando_sugerido_tira_a_sequencia_vazia(self):
        self.os_tres()
        (self.repo / ".git" / "sequencer").mkdir()
        r = self.rodar()
        self.recusa(r, self.saida("sequencer", SAIDAS["sequencer"]))
        subprocess.run(self.sugerido(r), cwd=self.tmp, env=self.env, check=True, capture_output=True, timeout=30)
        self.assertEqual(self.marcas(), [])

    def test_o_comando_sugerido_age_na_raiz_com_espaco_lida_de_outra_pasta(self):
        self.os_tres()
        self.operacao_parada(("cherry-pick", "lado~1"))
        raiz = self.tmp / "raiz com espaço"
        shutil.copytree(self.repo, raiz)
        r = self.rodar(copias=[*self.copias.values(), "--raiz", raiz.name], cwd=self.tmp)
        self.recusa(r, self.saida("CHERRY_PICK_HEAD", SAIDAS["CHERRY_PICK_HEAD"], raiz))
        subprocess.run(self.sugerido(r), cwd=self.bin, env=self.env, check=True, capture_output=True, timeout=30)
        self.assertFalse((raiz / ".git" / "CHERRY_PICK_HEAD").exists())
        self.assertEqual(self.marcas(), ["CHERRY_PICK_HEAD"])  # a operação da outra cópia segue lá

    def test_operacao_comecada_durante_a_conferencia_nao_e_abortada(self):
        """A pessoa começa a operação depois da 1.ª conferência (aqui, na chamada do `gh`): a de antes da junção a recusa."""
        self.os_tres()
        gh, marca = self.bin / "gh", self.repo / ".git" / "CHERRY_PICK_HEAD"
        gh.rename(self.bin / "gh.falso")
        gh.write_text(f"#!/bin/sh\necho {self.sha} > '{marca}'\nexec '{self.bin}/gh.falso' \"$@\"\n", encoding="utf-8")
        gh.chmod(0o755)
        self.recusa(self.rodar(), "operação do git em curso na raiz (CHERRY_PICK_HEAD): ")
        self.assertEqual(self.marcas(), ["CHERRY_PICK_HEAD"])

    def test_as_marcas_se_leem_na_raiz_dada_de_outra_pasta(self):
        self.os_tres()
        self.operacao_parada(("cherry-pick", "lado~1"))
        r = self.rodar(copias=[*self.copias.values(), "--raiz", self.repo], cwd=self.tmp)
        self.recusa(r, "operação do git em curso na raiz (CHERRY_PICK_HEAD): ")

    def test_recusa_a_raiz_em_que_as_operacoes_nao_se_leem(self):
        self.os_tres()
        fora = self.tmp / "sem-git"
        fora.mkdir()
        self.recusa(self.rodar(copias=[*self.copias.values(), "--raiz", fora]), "não li se a raiz tem operação do git em curso")

    def test_recusa_duas_copias_do_mesmo_parecer(self):
        self.os_tres()
        outra = self.tmp / "outra-qa"
        self.git("clone", "-q", str(self.copias["qa"]), str(outra))
        self.recusa(self.rodar(copias=[*self.copias.values(), outra]), "mais de uma cópia com o mesmo tipo de parecer")

    def test_nome_do_documento_e_o_do_pedido_ou_o_da_branch(self):
        for i, (nome, aceito) in enumerate((("outro", False), ("v9-publicar", True))):
            with self.subTest(nome=nome):
                self.statuses.clear()
                copia, texto = self.tmp / f"copia-{i}", tfp.parecer(self.sha, "aprovado", "review")
                self.git("clone", "-q", str(self.repo), str(copia))
                self.commitar(copia, f"docs/reviews/{nome}.md", texto, "review")
                self.publicar_status("review", texto)
                r = self.rodar(copias=[copia])
                if aceito:
                    self.assertEqual((r.returncode, self.envios()), (0, 1), r.stderr)
                else:
                    self.recusa(r, "só o documento do papel")

    def test_envia_so_a_branch(self):
        """A etiqueta da raiz e a configuração que a levaria junto não mudam o envio: no destino só a branch anda."""
        self.git("config", "push.followTags", "true")
        self.git("tag", "-a", "-m", "local", "etiqueta")
        self.os_tres()
        gancho = self.repo / ".git" / "hooks" / "pre-push"
        gancho.write_text(f"#!/bin/sh\ncat >> '{self.tmp}/envios.log'\n", encoding="utf-8")
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stderr)
        ref = f"refs/heads/{tfp.BRANCH}"
        self.assertEqual((self.tmp / "envios.log").read_text(encoding="utf-8").splitlines(),
                         [f"{ref} {self.git('rev-parse', 'HEAD')} {ref} {self.sha}"])
        self.assertEqual(self.git("tag", "--list", cwd=self.nu), "")

    def test_envio_recusado_diz_o_que_falta(self):
        self.os_tres()
        gancho = self.repo / ".git" / "hooks" / "pre-push"
        gancho.write_text("#!/bin/sh\necho barrado >&2\nexit 1\n", encoding="utf-8")
        r = self.rodar()
        self.assertEqual(r.returncode, 1)
        self.assertIn("barrado", r.stderr)
        ref = f"refs/heads/{tfp.BRANCH}"
        self.assertIn(f"juntados aqui, falta só o envio: git push --no-tags --no-follow-tags -- origin {ref}:{ref}\n", r.stderr)
        self.assertEqual(self.git("rev-parse", tfp.BRANCH, cwd=self.nu), self.sha)


class Receita(unittest.TestCase):
    def test_receita_do_revisor_traz_o_envio_unico(self):
        texto = (tfp.RAIZ / "skills" / "briefs-e-conferencia" / "envio-de-parecer.md").read_text(encoding="utf-8")
        self.assertIn("forge-enviar-pareceres <pedido>", texto)
        self.assertIn("o sha do commit na cópia do revisor não serve para o `parecer conferido`", texto)
        self.assertIn("Parecer sozinho na rodada sai pelo mesmo comando", texto)

    def test_a_volta_do_autor_e_um_push_so(self):
        texto = (tfp.RAIZ / "skills" / "briefs-e-conferencia" / "autor-ate-o-merge.md").read_text(encoding="utf-8")
        self.assertIn("o conserto dos três portões, o do CI vermelho e o do conflito, e faz um `git push` só, no fim", texto)


if __name__ == "__main__":
    unittest.main()
