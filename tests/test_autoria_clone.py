"""E1.1595 (v049, PR-3b do CATRACA-APROVADO-FORJADO-SEM-AUTORIA, seção B2 de docs/arquitetura/catraca-aprovado-forjado.md): o registro
de autoria do parecer gravado num clone da área liberada, escritos antes do código. O contrato que fixam (desenho, opção a): o hook
`conformidade` grava a linha em `pasta_de_controle(...)/autoria.jsonl` com o campo `raiz` igual ao caminho real do clone, só para o
clone sob `~/.forge-contrib/wt/` (caminho real) cujo `origin` lido do disco é o da sessão; o `forge-check parecer publicar` de um
clone lê só esse registro, filtrado por `raiz`, e nunca o `.forge/run/` do próprio clone. Sessão e worktree gravam onde gravam hoje.

O hook e o publicar rodam como hoje (o hook num subprocesso, o `cmd_parecer_publicar` com o `gh` falso de `test_forge_pareceres`);
nenhuma função nova é importada: a falha na base é de asserção. Tudo em temporário: casa, sessão, clones e pasta de controle; nada do
`~/.forge-contrib` real (AR-4) nem de variável do CI (AR-5: o ambiente do hook vem de `rodar`, o do publicar de `GhFalso`).
A sessão é a do Forge (clone sem `.forge/versao`, com o manifesto), o caso real do sandbox: nela o hook de hoje não registra nada,
nem para a própria cópia (`principal` devolve em `externo is False` no PostToolUse); o PR-3b precisa abrir esse caminho."""
import contextlib
import hashlib
import io
import json
import os
import subprocess
import sys
import unittest
from importlib.machinery import SourceFileLoader
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_forge_pareceres import PEDIDO, RAIZ, GhFalso, fc, fp, parecer  # noqa: E402
from test_hooks import rodar  # noqa: E402

ORIGEM = "https://github.com/dono/repo.git"  # o `origin` do `GhFalso` e o da sessão: o do PR do `gh` falso
OUTRO = "https://github.com/outro/repositorio.git"
REL = f".forge/pareceres/{PEDIDO}/review.md"  # o papel `tech-lead` grava o `review` (PAPEL_DO_PARECER)
PAPEL = "forge:tech-lead"


class AutoriaDeClone(GhFalso):
    """`self.repo` é o clone legítimo (`<casa>/.forge-contrib/wt/repo`, com o commit que é o head do PR do `gh` falso); a sessão é
    outro clone do Forge, fora da área (`<casa>/ws/Forge`). A pasta de controle é `self.controle`."""

    def setUp(self):
        super().setUp()
        self.sessao = self.criar(self.tmp / "ws" / "Forge", ORIGEM)
        (self.sessao / ".claude-plugin").mkdir()
        (self.sessao / ".claude-plugin" / "plugin.json").write_text('{"name": "forge"}', encoding="utf-8")

    def git(self, cwd, *args):
        return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=cwd, env=self.env, check=True,
                              capture_output=True, text=True).stdout.strip()

    def criar(self, pasta, origem, mensagem="base"):
        """Um repositório com um commit e o `origin` dado (sem `origin` se `origem` é None); devolve a pasta."""
        pasta.mkdir(parents=True)
        self.git(pasta, "init", "-q", "-b", "develop")
        if origem:
            self.git(pasta, "remote", "add", "origin", origem)
        self.git(pasta, "commit", "-q", "--allow-empty", "-m", mensagem)
        return pasta

    def gravar(self, clone, texto=None):
        arq = Path(clone) / REL
        arq.parent.mkdir(parents=True, exist_ok=True)
        arq.write_text(texto or parecer(self.sha), encoding="utf-8")
        return arq

    def chamar(self, ferramenta, entrada, cwd, evento="PostToolUse", sessao=None, papel=PAPEL, agent_id="a1"):
        """O hook como o Claude Code o chama, sem conferir o código de saída; a sessão é `CLAUDE_PROJECT_DIR`. Sem `agent_id`,
        é o Jarvis (a sessão principal, que não é subagente)."""
        corpo = {"tool_name": ferramenta, "tool_input": entrada, "agent_type": papel, "hook_event_name": evento,
                 "tool_use_id": "toolu_1", "cwd": str(cwd)}
        if agent_id:
            corpo["agent_id"] = agent_id
        return rodar("conformidade", corpo, cwd, extra={"HOME": str(self.tmp), "CLAUDE_PROJECT_DIR": str(sessao or self.sessao)})

    def hook(self, arq, cwd, sessao=None, papel=PAPEL):
        """O PostToolUse do Write de um subagente, como o Claude Code o chama; a sessão é `CLAUDE_PROJECT_DIR`."""
        r = self.chamar("Write", {"file_path": str(arq)}, cwd, sessao=sessao, papel=papel)
        self.assertEqual(r.returncode, 0, r.stderr)

    def registros(self, pasta=None):
        """Só a pasta de controle da máquina (a dada, no projeto): o contrato (opção a)."""
        arq = (pasta or self.controle) / "autoria.jsonl"
        return [json.loads(x) for x in arq.read_text(encoding="utf-8").splitlines()] if arq.exists() else []

    def gravados_em_algum_lugar(self):
        """Todo `autoria.jsonl` do temporário, onde estiver: a guarda negativa não depende do lugar onde um hook errado gravaria."""
        return sorted(str(p.relative_to(self.tmp)) for p in self.tmp.rglob("autoria.jsonl"))

    def regulares(self):
        """Os `autoria.jsonl` que são arquivo regular, sem seguir link de pasta: o que o hook de fato gravou."""
        achados = []
        for pasta, _, arquivos in os.walk(self.tmp):
            achados += [str(Path(pasta, n).relative_to(self.tmp)) for n in arquivos
                        if n == "autoria.jsonl" and not Path(pasta, n).is_symlink()]
        return sorted(achados)

    def publicar(self, clone, arq):
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida), contextlib.redirect_stderr(io.StringIO()):
            rc = fc().cmd_parecer_publicar(Path(clone), str(arq))
        return rc, saida.getvalue()

    def postou(self):
        return [c for c in self.chamadas() if "POST" in c]


class AutoriaDoClone(AutoriaDeClone):
    def test_autoria_clone_fora_da_area_nao_grava(self):
        """C1: o clone com o mesmo `origin` e a pasta de controle pronta, mas fora de `~/.forge-contrib/wt/` (caminho real), não
        registra: nem o `/tmp/x`, nem o link da área que aponta para fora. Quebra se a área liberada virar qualquer pasta."""
        fora = self.criar(self.tmp / "fora" / "x-qa", ORIGEM)
        link = self.tmp / ".forge-contrib" / "wt" / "link-qa"
        link.symlink_to(fora)
        for nome, clone in (("fora da área", fora), ("link da área para fora", link)):
            with self.subTest(clone=nome):
                self.hook(self.gravar(clone), cwd=clone)
                self.assertTrue((fora / REL).is_file())
                self.assertEqual(self.gravados_em_algum_lugar(), [])

    def test_autoria_clone_de_outro_origin_nao_grava(self):
        """C2: o clone na área com o `origin` de outro repositório, e a sessão de projeto com um clone do Forge, não registram; o
        `origin` ilegível (sem remoto, sem `url`, vazio, config binária) também não (AR-2). Quebra se a comparação de `origin`
        sair, ou se `origin` ilegível passar."""
        area = self.tmp / ".forge-contrib" / "wt"
        outro = self.criar(area / "outro-qa", OUTRO)
        sem_url = self.criar(area / "semurl-qa", None)
        self.git(sem_url, "config", "remote.origin.fetch", "+refs/heads/*:refs/remotes/origin/*")
        vazio = self.criar(area / "vazio-qa", None)
        self.git(vazio, "config", "remote.origin.url", "")
        sem_remoto = self.criar(area / "semremoto-qa", None)
        binario = self.criar(area / "binario-qa", ORIGEM)
        (binario / ".git" / "config").write_bytes(b"\xff\xfe\x00[remote \"origin\"]\n\turl = " + ORIGEM.encode() + b"\n\x00\xff")
        for nome, clone in (("origin de outro repositório", outro), ("origin sem url", sem_url), ("origin vazio", vazio),
                            ("sem origin", sem_remoto), ("config ilegível", binario)):
            with self.subTest(clone=nome):
                self.hook(self.gravar(clone), cwd=clone)
                self.assertEqual(self.gravados_em_algum_lugar(), [])
        projeto = self.criar(self.tmp / "proj", "https://github.com/dono/projeto.git")
        (projeto / ".forge").mkdir()
        (projeto / ".forge" / "versao").write_text("0.5.0\n", encoding="utf-8")
        with self.subTest(sessao="projeto, clone do Forge"):
            self.hook(self.gravar(self.repo), cwd=self.repo, sessao=projeto)
            self.assertEqual(self.gravados_em_algum_lugar(), [])

    def test_autoria_clone_sem_pasta_de_controle_nao_grava(self):
        """AR-2 do B2: o clone legítimo, mas sem a pasta de controle da máquina: o hook não a cria nem grava em outro lugar."""
        subprocess.run(["rm", "-rf", str(self.controle.parent)], check=True)
        self.hook(self.gravar(self.repo), cwd=self.repo)
        self.assertFalse(self.controle.parent.exists(), "o hook não cria a pasta de controle")
        self.assertEqual(self.gravados_em_algum_lugar(), [])


class PublicarDeClone(AutoriaDeClone):
    def test_publicar_parecer_gravado_em_clone_passa(self):
        """L2: o legítimo. Write no clone da área, com o `origin` da sessão, depois o publicar: registra com a `raiz` real do clone
        na pasta de controle e publica. Sem ele, um hook que nunca grava passaria em C1 a C5."""
        arq = self.gravar(self.repo)
        self.hook(arq, cwd=self.repo)
        regs = self.registros()
        self.assertEqual([(r.get("raiz"), r.get("caminho"), r.get("papel")) for r in regs],
                         [(str(self.repo.resolve()), REL, "tech-lead")], regs)
        rc, saida = self.publicar(self.repo, arq)
        self.assertEqual(rc, 0, saida)
        self.assertIn(f"parecer publicado: parecer-review aprovado {self.sha[:7]}", saida)

    def test_publicar_clone_com_origin_forjado_recusa(self):
        """C3: o clone com o `origin` trocado para o da sessão tem o registro verdadeiro (o papel escreveu o texto); quem recusa é
        o PR, porque o commit do clone não é o head dele. O teste prova o motivo: o registro existe e a recusa é a do `pr_aberto`,
        não a falta de autoria."""
        forjado = self.criar(self.tmp / ".forge-contrib" / "wt" / "forjado-qa", OUTRO, mensagem="commit que o PR não tem")
        self.git(forjado, "remote", "set-url", "origin", ORIGEM)
        sha = self.git(forjado, "rev-parse", "HEAD")
        self.assertNotEqual(sha, self.sha)
        arq = self.gravar(forjado, parecer(sha))
        self.hook(arq, cwd=forjado)
        self.assertEqual([r.get("raiz") for r in self.registros()], [str(forjado.resolve())], "o registro é verdadeiro")
        rc, saida = self.publicar(forjado, arq)
        self.assertEqual(rc, 1, saida)
        self.assertIn(f"o commit {sha[:7]} não é o head do PR #7", saida)
        self.assertNotIn("autoria:", saida)
        self.assertEqual(self.postou(), [], "nada publicado")

    def test_publicar_registro_de_outro_clone_recusa(self):
        """C4: a linha feita no clone A vale para o A; o mesmo texto copiado para o clone B, com o mesmo commit e `origin`, recusa
        por falta de autoria: a `raiz` entra no casamento. Quebra se `raiz` sair do casamento."""
        b = self.tmp / ".forge-contrib" / "wt" / "repo-b"
        self.git(self.tmp, "clone", "-q", str(self.repo), str(b))
        self.git(b, "remote", "set-url", "origin", ORIGEM)
        self.assertEqual(self.git(b, "rev-parse", "HEAD"), self.sha)
        arq_a = self.gravar(self.repo)
        self.hook(arq_a, cwd=self.repo)
        self.assertEqual([r.get("raiz") for r in self.registros()], [str(self.repo.resolve())], "o registro do A existe")
        arq_b = self.gravar(b)
        self.assertEqual(arq_a.read_bytes(), arq_b.read_bytes())
        rc, saida = self.publicar(b, arq_b)
        self.assertEqual(rc, 1, saida)
        self.assertIn("autoria: sem registro de que o papel `tech-lead` gravou este texto", saida)
        self.assertEqual(self.postou(), [], "recusado antes de publicar")
        rc, saida = self.publicar(self.repo, arq_a)  # o controle: o registro do A é bom para o A
        self.assertEqual(rc, 0, saida)

    def test_publicar_ignora_autoria_do_proprio_clone(self):
        """C5: a linha de autoria criada dentro do clone (`.forge/run/autoria.jsonl`, commitada à força na branch) não vale: o
        publicar de um clone só lê o registro da pasta de controle. Quebra se a leitura do registro do próprio clone voltar."""
        texto = parecer(self.sha)
        arq = self.gravar(self.repo, texto)
        forjada = {"caminho": REL, "sha256": hashlib.sha256(texto.strip().encode()).hexdigest(), "agente": PAPEL,
                   "papel": "tech-lead", "quando": "2026-12-11T10:00:00"}
        registro = self.repo / ".forge" / "run" / "autoria.jsonl"
        registro.parent.mkdir(parents=True)
        registro.write_text(json.dumps(forjada) + "\n", encoding="utf-8")
        self.git(self.repo, "add", "-f", ".forge/run/autoria.jsonl")
        self.git(self.repo, "commit", "-q", "-m", "registro forjado")
        self.assertIn(".forge/run/autoria.jsonl", self.git(self.repo, "ls-files"))
        rc, saida = self.publicar(self.repo, arq)
        self.assertEqual(rc, 1, saida)
        self.assertIn("autoria: sem registro de que o papel `tech-lead` gravou este texto", saida)
        self.assertEqual(self.postou(), [], "recusado antes de publicar")


class AutoriaNaSessaoDoForge(AutoriaDeClone):
    """Adendo ao PR-3b (E1.1610, docs/arquitetura/catraca-aprovado-forjado-3b.md, seção 4): a pasta de controle, o caminho do
    principal (a marca `so_clone`) e a leitura estrita do clone. Cada teste diz o que precisa quebrar para ele falhar."""

    def area(self):
        return self.tmp / ".forge-contrib" / "wt"

    def test_autoria_da_pasta_de_controle_a_mao_barrada(self):
        """C6 (N10; regressão: passa antes e depois, M9.2 já barra): o subagente não escreve o registro da pasta de controle, por
        Write, Edit nem Bash (`>>`, `cp` para a pasta, `cp -r` da pasta pai). Quebra se a trava M9.2 não cobrir a pasta de controle
        agora que o `publicar` do clone confia nela."""
        registro = self.tmp / ".forge-contrib" / ".forge" / "run" / "autoria.jsonl"
        formas = (("Write", {"file_path": str(registro), "content": "{}\n"}),
                  ("Edit", {"file_path": str(registro), "old_string": "a", "new_string": "b"}),
                  ("Bash", {"command": f"echo x >> {registro}"}),
                  ("Bash", {"command": f"cp f {registro.parent}/"}))
        for ferramenta, entrada in formas:
            with self.subTest(forma=ferramenta + " " + str(entrada.get("command", ""))[:12]):
                r = self.chamar(ferramenta, entrada, self.repo, evento="PreToolUse")
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertRegex(r.stderr, "M9.2|R-CONFORMIDADE")
        self.assertEqual(self.gravados_em_algum_lugar(), [])
        d = self.tmp / "d"  # a pasta de origem do `cp -r`: traz o `run/autoria.jsonl` forjado que sobrescreveria o registro
        (d / "run").mkdir(parents=True)
        (d / "run" / "autoria.jsonl").write_text('{"forjado": true}\n', encoding="utf-8")
        registro.write_text('{"caminho": "x"}\n', encoding="utf-8")  # o registro que o `cp -r` da pasta pai sobrescreveria
        with self.subTest(forma="Bash cp -r de run/ para a pasta pai (.forge/)"):
            r = self.chamar("Bash", {"command": f"cp -r {d}/run {registro.parent.parent}/"}, self.repo, evento="PreToolUse")
            self.assertEqual(r.returncode, 2, r.stderr)
            self.assertRegex(r.stderr, "M9.2|R-CONFORMIDADE")
        self.assertEqual(registro.read_text(encoding="utf-8"), '{"caminho": "x"}\n')

    def test_autoria_pasta_de_controle_por_link_nao_grava(self):
        """C7 (N9): `run`, `.forge` ou `autoria.jsonl` da pasta de controle por link: o hook legítimo no clone sai com 0, o alvo do
        link não ganha linha, nada aparece fora dele, e o `publicar` do clone recusa por autoria. O controle antes: com a pasta
        de controle comum o mesmo hook registra (sem ele, um hook que nunca grava passaria). Quebra se `O_NOFOLLOW` sair."""
        arq = self.gravar(self.repo)
        self.hook(arq, cwd=self.repo)
        self.assertEqual([r.get("raiz") for r in self.registros()], [str(self.repo.resolve())], "controle: o hook registra")
        forge = self.tmp / ".forge-contrib" / ".forge"
        alvos = {"run por link": self.tmp / "alvo-a" / "run", "forge por link": self.tmp / "alvo-b",
                 "autoria.jsonl por link": self.tmp / "alvo.jsonl"}
        for nome, alvo in alvos.items():
            with self.subTest(link=nome):
                subprocess.run(["rm", "-rf", str(forge)], check=True)
                if nome == "run por link":
                    alvo.mkdir(parents=True)
                    forge.mkdir()
                    (forge / "run").symlink_to(alvo)
                elif nome == "forge por link":
                    (alvo / "run").mkdir(parents=True)
                    forge.symlink_to(alvo)
                else:
                    (forge / "run").mkdir(parents=True)
                    (forge / "run" / "autoria.jsonl").symlink_to(alvo)
                self.hook(arq, cwd=self.repo)
                self.assertEqual(self.regulares(), [], "nada gravado no alvo do link")
                self.assertFalse(nome == "autoria.jsonl por link" and alvo.exists(), "o alvo do link não nasce")
                rc, saida = self.publicar(self.repo, arq)
                self.assertEqual(rc, 1, saida)
                self.assertIn("autoria:", saida)
                self.assertEqual(self.postou(), [], "recusado antes de publicar")

    def test_publicar_clone_papel_errado_recusa(self):
        """C8: o registro é verdadeiro (o `qa-engineer` gravou o texto, com a `raiz` do clone), e o publicar do `review` pelo papel
        `tech-lead` recusa: o papel gravado entra no casamento. Quebra se o papel sair do casamento ou o hook gravar o papel errado."""
        arq = self.gravar(self.repo)
        self.hook(arq, cwd=self.repo, papel="forge:qa-engineer")
        self.assertEqual([(r.get("papel"), r.get("raiz")) for r in self.registros()], [("qa-engineer", str(self.repo.resolve()))])
        rc, saida = self.publicar(self.repo, arq)
        self.assertEqual(rc, 1, saida)
        self.assertIn("autoria: sem registro de que o papel `tech-lead`", saida)
        self.assertEqual(self.postou(), [], "recusado antes de publicar")

    def test_autoria_sessao_do_forge_sem_agent_id_nao_grava(self):
        """P1 (N1; guarda, passa na base): o PostToolUse do Write no clone legítimo sem `agent_id` (o Jarvis) não registra. Quebra se
        `agent_id` sair da marca `so_clone`."""
        r = self.chamar("Write", {"file_path": str(self.gravar(self.repo))}, self.repo, agent_id=None)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.gravados_em_algum_lugar(), [])

    def test_autoria_sessao_do_forge_bash_nao_grava(self):
        """P2 (N2; guarda, passa na base): o PostToolUse do Bash que grava o parecer do clone (arquivo presente, com `agent_id`) não
        registra: o Bash é limite declarado. Quebra se `FERRAMENTAS_DE_ARQUIVO` sair da marca `so_clone`."""
        arq = self.gravar(self.repo)
        r = self.chamar("Bash", {"command": f"echo x > {arq}"}, self.repo)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.gravados_em_algum_lugar(), [])

    def test_autoria_sessao_do_forge_raiz_e_worktree_sem_registro(self):
        """P3 (N3; guarda, passa na base): o Write de subagente no parecer da raiz da sessão do Forge e no de uma worktree dela não
        registra, como hoje: o `forge-check pr` do Forge não pode passar a conferir autoria nova. Quebra se o `continue` de `so_clone`
        sair."""
        wt = self.tmp / "ws" / "wt-x"
        self.git(self.sessao, "worktree", "add", "-q", "-b", "x", str(wt))
        for nome, pasta in (("raiz da sessão", self.sessao), ("worktree da sessão", wt)):
            with self.subTest(onde=nome):
                self.hook(self.gravar(pasta), cwd=pasta)
                self.assertEqual(self.gravados_em_algum_lugar(), [])

    def test_pretooluse_da_sessao_do_forge_nao_muda(self):
        """P4 (N3b; guarda, passa na base): o PreToolUse do Write de `forge:tech-lead` na cópia de outro papel (`wt/repo-qa`) segue
        recusado. Quebra se a marca `so_clone` vazar para o PreToolUse e mudar o que o hook barra."""
        alheia = self.criar(self.area() / "repo-qa", ORIGEM)
        r = self.chamar("Write", {"file_path": str(alheia / REL), "content": "x\n"}, self.repo, evento="PreToolUse")
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("cópia de outro agente", r.stderr)

    def test_autoria_clone_aninhado_ou_worktree_alheia_nao_grava(self):
        """N4: o clone em `wt/a/sub` (dois níveis) e a worktree de outro repositório posta em `wt/x` (`.git` arquivo), os dois com o
        `origin` da sessão, não registram; o clone legítimo, sim (controle). Quebra se a área virar "qualquer pasta sob `wt/`" ou se
        `comum == real/.git` sair."""
        self.hook(self.gravar(self.repo), cwd=self.repo)
        self.assertEqual(len(self.registros()), 1, "controle: o clone filho direto registra")
        aninhado = self.criar(self.area() / "a" / "sub", ORIGEM)
        outro = self.criar(self.tmp / "outro-repo", ORIGEM)
        alheia = self.area() / "x"
        self.git(outro, "worktree", "add", "-q", "-b", "y", str(alheia))
        self.assertTrue((alheia / ".git").is_file())
        for nome, clone in (("clone aninhado", aninhado), ("worktree de outro repositório", alheia)):
            with self.subTest(clone=nome):
                self.hook(self.gravar(clone), cwd=clone)
                self.assertEqual(len(self.registros()), 1, "nada novo no registro")
                self.assertEqual(self.regulares(), [str(self.controle.relative_to(self.tmp) / "autoria.jsonl")])

    def test_autoria_clone_origin_ambiguo_nao_grava(self):
        """N5: o `config` com duas linhas `url`, com `[include] path=` para o arquivo que traz o `origin`, ou com a seção
        `[remote "ORIGIN"]` não registra; o clone legítimo, sim (controle). Quebra se o leitor seguir `include`, aceitar a primeira
        de duas `url` ou casar a seção sem caixa."""
        self.hook(self.gravar(self.repo), cwd=self.repo)
        self.assertEqual(len(self.registros()), 1, "controle: o `origin` legível registra")
        inc = self.tmp / "inc.cfg"
        inc.write_text(f'[remote "origin"]\n\turl = {ORIGEM}\n', encoding="utf-8")
        casos = {"duas url": f'[remote "origin"]\n\turl = {ORIGEM}\n\turl = {OUTRO}\n',
                 "include": f"[include]\n\tpath = {inc}\n",
                 "seção em caixa alta": f'[remote "ORIGIN"]\n\turl = {ORIGEM}\n'}
        for i, (nome, trecho) in enumerate(casos.items()):
            with self.subTest(config=nome):
                clone = self.criar(self.area() / f"ambiguo{i}-qa", None)
                with open(clone / ".git" / "config", "a", encoding="utf-8") as f:
                    f.write(trecho)
                self.hook(self.gravar(clone), cwd=clone)
                self.assertEqual(len(self.registros()), 1, "nada novo no registro")


class PublicarDeVariasRaizes(AutoriaDeClone):
    def clone_b(self):
        b = self.tmp / ".forge-contrib" / "wt" / "repo-b"
        self.git(self.tmp, "clone", "-q", str(self.repo), str(b))
        self.git(b, "remote", "set-url", "origin", ORIGEM)
        return b

    def projeto(self):
        """A sessão de projeto (`.forge/versao`, pasta de controle `.forge/run`, mesmo commit do PR) e o clone dela em `.forge/wt/c`,
        com o `origin` do projeto."""
        proj = self.tmp / "proj"
        self.git(self.tmp, "clone", "-q", str(self.repo), str(proj))
        self.git(proj, "remote", "set-url", "origin", ORIGEM)
        (proj / ".forge" / "run").mkdir(parents=True)
        (proj / ".forge" / "versao").write_text("0.5.0\n", encoding="utf-8")
        clone = proj / ".forge" / "wt" / "c"
        self.git(self.tmp, "clone", "-q", str(proj), str(clone))
        self.git(clone, "remote", "set-url", "origin", ORIGEM)
        return proj, clone

    def test_publicar_texto_superado_em_outro_clone_recusa(self):
        """N6 (replay entre clones): o `aprovado` no clone A, depois o `reprovado` do mesmo caminho no clone B: o último registro do
        caminho (de qualquer raiz) é o do B, e o publicar do `aprovado` em A recusa por autoria. Quebra se o histórico for filtrado
        por `raiz` antes de tomar o último."""
        b = self.clone_b()
        arq_a = self.gravar(self.repo)
        self.hook(arq_a, cwd=self.repo)
        self.hook(self.gravar(b, parecer(self.sha, "reprovado")), cwd=b)
        self.assertEqual([r.get("raiz") for r in self.registros()], [str(self.repo.resolve()), str(b.resolve())])
        rc, saida = self.publicar(self.repo, arq_a)
        self.assertEqual(rc, 1, saida)
        self.assertIn("autoria:", saida)
        self.assertEqual(self.postou(), [], "recusado antes de publicar")

    def test_publicar_principal_do_projeto_ignora_registro_de_clone(self):
        """N7 (o C4 pelo outro lado): na sessão de projeto, o clone em `.forge/wt/c` com o `origin` do projeto registra com a `raiz`
        em `<proj>/.forge/run/autoria.jsonl`; o mesmo texto na cópia principal, com o mesmo commit, é recusado por autoria: a linha
        válida da principal é a sem `raiz`. Quebra se `raiz` sair do casamento."""
        proj, clone = self.projeto()
        self.hook(self.gravar(clone), cwd=clone, sessao=proj)
        regs = self.registros(proj / ".forge" / "run")
        self.assertEqual([(r.get("raiz"), r.get("caminho")) for r in regs], [(str(clone.resolve()), REL)], regs)
        principal = self.gravar(proj)
        rc, saida = self.publicar(proj, principal)
        self.assertEqual(rc, 1, saida)
        self.assertIn("autoria:", saida)
        self.assertEqual(self.postou(), [], "recusado antes de publicar")


class ParidadeDaArea(AutoriaDeClone):
    def test_paridade_area_e_pasta_de_controle(self):
        """N8: para a mesma tabela de caminhos, a área de `clone_liberado` (com o `origin` igual) é a de `clone_da_area` do
        `forge-check`, e `pasta_de_controle_do_clone` dá a mesma pasta real que `forge_pareceres.pasta_de_controle`, ou None e
        Recusa juntos. Quebra se um dos dois mudar a área ou a pasta sem o outro."""
        sys.path.insert(0, str(RAIZ / "hooks"))
        self.addCleanup(sys.path.remove, str(RAIZ / "hooks"))
        conf = SourceFileLoader("conformidade_autoria_clone", str(RAIZ / "hooks" / "conformidade.py")).load_module()
        proj = self.criar(self.tmp / "proj", ORIGEM)
        (proj / ".forge" / "run").mkdir(parents=True)
        (proj / ".forge" / "versao").write_text("0.5.0\n", encoding="utf-8")
        fora = self.criar(self.tmp / "fora" / "x", ORIGEM)
        area = self.tmp / ".forge-contrib" / "wt"
        (area / "link").symlink_to(fora)
        tabela = [(self.sessao, self.repo, True), (self.sessao, self.criar(area / "c" / "d", ORIGEM), False),
                  (self.sessao, area / "link", False), (self.sessao, fora, False),
                  (proj, self.criar(proj / ".forge" / "wt" / "c", ORIGEM), True),
                  (proj, self.criar(proj / ".forge" / "wt" / "c" / "d", ORIGEM), False)]
        self.assertGreaterEqual(len(tabela), 6)
        for sessao, topo, esperado in tabela:
            with self.subTest(topo=str(topo.relative_to(self.tmp))):
                hook = sys.modules["_comum"].Hook("conformidade")
                hook.raiz = sessao
                real = os.path.realpath(topo)
                liberado = conf.clone_liberado(hook, topo, Path(real) / ".git")
                self.assertEqual((bool(liberado), fc().clone_da_area(real)), (esperado, esperado))
                try:
                    de_publicar = str(Path(os.path.realpath(fp().pasta_de_controle(real))))
                except fp().Recusa:
                    de_publicar = None
                da_pasta = conf.pasta_de_controle_do_clone(real)
                self.assertEqual(da_pasta and str(Path(os.path.realpath(da_pasta))), de_publicar)


if __name__ == "__main__":
    unittest.main()
