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
import pwd
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from apoio_carregar import carregar  # noqa: E402
from test_forge_pareceres import PEDIDO, RAIZ, GhFalso, fc, fp, parecer  # noqa: E402
from test_hooks import rodar  # noqa: E402
from ambiente_git import sem_manutencao  # noqa: E402

ORIGEM = "https://github.com/dono/repo.git"  # o `origin` do `GhFalso` e o da sessão: o do PR do `gh` falso
OUTRO = "https://github.com/outro/repositorio.git"
REL = f".forge/pareceres/{PEDIDO}/review.md"  # o papel `tech-lead` grava o `review` (PAPEL_DO_PARECER)
PAPEL = "forge:tech-lead"


class AutoriaDeClone(GhFalso):
    """`self.repo` é o clone legítimo (`<casa>/.forge-contrib/wt/repo`, com o commit que é o head do PR do `gh` falso); a sessão é
    outro clone do Forge, fora da área (`<casa>/ws/Forge`). A pasta de controle é `self.controle`."""

    def setUp(self):
        super().setUp()
        self.env = sem_manutencao(self.env)  # o `git` deste módulo roda por `self.env` (test_ambiente_git.LeituraEstatica)
        # A casa do usuário (pwd), de onde o `forge-check` tira a área e a pasta de controle (A2), é o temporário do teste; o hook, em
        # subprocesso, segue a de `HOME` (o ambiente do Claude Code). Sem isto o pwd real da máquina decidiria a área nos testes.
        self.casa_do_dono(self.tmp)
        # A âncora do Forge do `publicar` (`origin_do_forge`) é o `repository` do manifesto do plugin que roda (o deste repositório);
        # aqui ela é o `ORIGEM` do `gh` falso, e `self.ancora` a troca (None: o manifesto sem `repository`, a âncora ilegível).
        self.ancora = ORIGEM
        manifesto, ler = (RAIZ / "bin" / "forge-check").resolve().parent.parent / ".claude-plugin" / "plugin.json", Path.read_text
        ancorado = mock.patch.object(Path, "read_text", lambda caminho, *a, **k: json.dumps({"name": "forge", "repository": self.ancora})
                                     if caminho == manifesto else ler(caminho, *a, **k))
        ancorado.start()
        self.addCleanup(ancorado.stop)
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
        return rodar("conformidade", corpo, cwd, extra={"HOME": str(self.tmp), "CLAUDE_PROJECT_DIR": str(sessao or self.sessao),
                                                        "FORGE_MAQUINA": str(self.maquina)})

    def hook(self, arq, cwd, sessao=None, papel=PAPEL):
        """O PostToolUse do Write de um subagente, como o Claude Code o chama; a sessão é `CLAUDE_PROJECT_DIR`."""
        r = self.chamar("Write", {"file_path": str(arq)}, cwd, sessao=sessao, papel=papel)
        self.assertEqual(r.returncode, 0, r.stderr)

    def registros(self, pasta=None):
        """Só a pasta de controle da máquina (a dada, no projeto): o contrato (opção a)."""
        arq = (pasta or self.controle) / "autoria.jsonl"
        return [json.loads(x) for x in arq.read_text(encoding="utf-8").splitlines()] if arq.exists() else []

    def gravados_em_algum_lugar(self):
        """Todo registro de autoria do temporário, onde estiver (o da máquina também): a guarda negativa não depende do lugar onde um
        hook errado gravaria."""
        return sorted(str(p.relative_to(self.tmp)) for p in (*self.tmp.rglob("autoria.jsonl"), *self.maquina.glob("autoria/*.jsonl")))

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

    def clone_de(self, destino, forge=True):
        """Um clone de `self.repo` (o head do PR do `gh` falso) em `destino`, com o `origin` da sessão; `forge`: com o manifesto do
        Forge (não rastreado, para o head seguir o do PR) e sem `.forge/versao`."""
        self.git(self.tmp, "clone", "-q", str(self.repo), str(destino))
        self.git(destino, "remote", "set-url", "origin", ORIGEM)
        if forge:
            (destino / ".claude-plugin").mkdir()
            (destino / ".claude-plugin" / "plugin.json").write_text('{"name": "forge"}', encoding="utf-8")
        return destino

    def linha(self, texto, raiz=None):
        """A linha de autoria que o hook gravaria para o `texto` do `review` do `tech-lead` (com a `raiz` do clone, se dada)."""
        reg = {"caminho": REL, "sha256": hashlib.sha256(texto.strip().encode()).hexdigest(), "agente": PAPEL,
               "papel": "tech-lead", "quando": "2026-12-12T10:00:00"}
        return json.dumps(reg | ({"raiz": str(raiz)} if raiz else {})) + "\n"

    def registro_em(self, pasta, conteudo):
        """`<pasta>/autoria.jsonl` com `conteudo`, e o `.gitignore` `*` que a pasta `run/` real traz; as mesmas linhas vão para o
        registro da máquina com a base dessa pasta: a recusa de cada teste vem da guarda dele, não da falta do registro."""
        pasta.mkdir(parents=True, exist_ok=True)
        (pasta / ".gitignore").write_text("*\n", encoding="utf-8")
        (pasta / "autoria.jsonl").write_text(conteudo, encoding="utf-8")
        for linha in conteudo.splitlines():
            self.registrar(pasta.parent.parent, json.loads(linha))
        return pasta / "autoria.jsonl"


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

    def test_autoria_sessao_e_clone_sem_origin_nao_grava(self):
        """M3 (E1.1637): a sessão do Forge sem `origin` e o clone da área também sem: `None == None` não vale como o mesmo repositório,
        e nada é registrado. Controle: o clone com o `origin` da sessão normal (L2) registra. Quebra se o `bool(meu)` sair de
        `clone_liberado` (dois `origin` ausentes passariam a casar)."""
        sessao = self.criar(self.tmp / "ws2" / "Forge", None)
        (sessao / ".claude-plugin").mkdir()
        (sessao / ".claude-plugin" / "plugin.json").write_text('{"name": "forge"}', encoding="utf-8")
        sem = self.criar(self.tmp / ".forge-contrib" / "wt" / "sem-origin-qa", None)
        self.hook(self.gravar(sem), cwd=sem, sessao=sessao)
        self.assertEqual(self.gravados_em_algum_lugar(), [])
        self.hook(self.gravar(self.repo), cwd=self.repo)
        self.assertEqual(len(self.registros()), 1, "controle: com a sessão que tem `origin`, o clone legítimo registra")

    def test_autoria_clone_sem_pasta_de_controle_nao_grava(self):
        """AR-2 do B2: o clone legítimo, mas sem a pasta de controle da máquina: o hook não a cria nem grava um `autoria.jsonl` em
        outro lugar; o registro da pasta da máquina não depende dela (v052 E900.1694)."""
        subprocess.run(["rm", "-rf", str(self.controle.parent)], check=True)
        self.hook(self.gravar(self.repo), cwd=self.repo)
        self.assertFalse(self.controle.parent.exists(), "o hook não cria a pasta de controle")
        self.assertEqual(self.regulares(), [])
        self.assertEqual(len(self.gravados_em_algum_lugar()), 1, "só o registro da máquina")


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
        self.assertIn(f"o commit {sha[:7]} não é o head do PR (", saida)  # a recusa do `pr_aberto` com ancestral (PR 1412)
        self.assertIn(f"({self.sha[:7]}): o head não está nesta cópia e a busca não o trouxe", saida)  # E1.4308: o clone não o tem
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

    def test_publicar_pasta_de_controle_por_link_com_registro_forjado_recusa(self):
        """M19 (E1.1637; o C7 pelo outro lado): `run`, `.forge` ou `autoria.jsonl` da pasta de controle por link para um registro
        FORJADO (a linha certa para o texto, com a `raiz` do clone, no alvo do link): o `publicar` recusa por autoria. Controle: o
        mesmo registro, em arquivo regular, publica (sem ele, um `publicar` que sempre recusa passaria). Quebra se o `is_symlink`
        da leitura (`autorias_do_publicar`) sair: o link seria seguido e o registro do alvo valeria."""
        texto = parecer(self.sha)
        arq = self.gravar(self.repo, texto)
        forjada = self.linha(texto, self.repo.resolve())
        forge = self.tmp / ".forge-contrib" / ".forge"
        subprocess.run(["rm", "-rf", str(forge)], check=True)
        self.registro_em(self.controle, forjada)
        rc, saida = self.publicar(self.repo, arq)
        self.assertEqual(rc, 0, f"controle: {saida}")
        for nome in ("run por link", "forge por link", "autoria.jsonl por link"):
            with self.subTest(link=nome):
                antes = self.postou()
                subprocess.run(["rm", "-rf", str(forge)], check=True)
                if nome == "run por link":
                    self.registro_em(self.tmp / "alvo-a" / "run", forjada)
                    forge.mkdir()
                    (forge / "run").symlink_to(self.tmp / "alvo-a" / "run")
                elif nome == "forge por link":
                    self.registro_em(self.tmp / "alvo-b" / "run", forjada)
                    forge.symlink_to(self.tmp / "alvo-b")
                else:
                    (forge / "run").mkdir(parents=True)
                    (self.tmp / "alvo.jsonl").write_text(forjada, encoding="utf-8")
                    (forge / "run" / "autoria.jsonl").symlink_to(self.tmp / "alvo.jsonl")
                rc, saida = self.publicar(self.repo, arq)
                self.assertEqual(rc, 1, saida)
                self.assertIn("autoria:", saida)
                self.assertEqual(self.postou(), antes, "nada publicado")

    def test_copia_legitima_com_a_area_montada_segue_livre(self):
        """M20 (E1.1637): com a pasta `.forge-contrib` montada, `cp`, `cp -r` e `mv` do subagente para destino que não é a pasta de
        controle nem um ancestral dela (outro lugar do temporário, a própria cópia) saem com 0 no PreToolUse. Controle: o `cp -r` para
        o pai da pasta de controle segue recusado (C6). Quebra se `registro_sob` recusar todo destino quando a área existe."""
        propria = self.criar(self.area() / "repo-tech-lead", ORIGEM)
        (self.tmp / "dest").mkdir()
        for comando in (f"cp f {self.tmp}/dest/", f"cp -r {self.tmp}/dest {propria}/", f"mv f {self.tmp}/dest/",
                        f"cp f {self.area()}/"):
            with self.subTest(comando=comando):
                r = self.chamar("Bash", {"command": comando}, propria, evento="PreToolUse")
                self.assertEqual(r.returncode, 0, r.stderr)
        r = self.chamar("Bash", {"command": f"cp -r {self.tmp}/dest {self.controle.parent}/"}, propria, evento="PreToolUse")
        self.assertEqual(r.returncode, 2, r.stderr)

    def test_mv_para_a_pasta_de_controle_barrado_so_no_destino(self):
        """M31 e M32 (E1.1637): o `mv` cujo ÚLTIMO argumento é a pasta de controle ou um ancestral dela é recusado (M9.2; o destino
        recebe a pasta como o `cp -r`); a origem do `mv`, e o último argumento de `touch` ou `rm`, que não recebem pasta, não passam a
        ser tratados assim e seguem como hoje (rc 0 na pasta de um ancestral que o hook já deixava livre). Quebra se a condição
        `prog == "mv"` sair (M31: `touch <ancestral>` recusa) ou se valer para qualquer argumento (M32: a origem recusa)."""
        ancestral = self.tmp / ".forge-contrib"  # um ancestral da pasta de controle que nenhuma outra regra do hook recusa
        for destino in (self.controle, self.controle.parent, ancestral):
            with self.subTest(mv_destino=str(destino.relative_to(self.tmp))):
                r = self.chamar("Bash", {"command": f"mv {self.tmp}/d {destino}"}, self.repo, evento="PreToolUse")
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertRegex(r.stderr, "M9.2|R-CONFORMIDADE")
        livres = (f"touch {ancestral}", f"mv {ancestral} {self.tmp}/novo", f"mv {self.controle.parent} {self.tmp}/novo")
        for comando in livres:
            with self.subTest(livre=comando.replace(str(self.tmp), "T")):
                r = self.chamar("Bash", {"command": comando}, self.repo, evento="PreToolUse")
                self.assertEqual(r.returncode, 0, r.stderr)

    def test_publicar_clone_papel_errado_recusa(self):
        """C8: o registro é verdadeiro (o `qa-engineer` gravou o texto, como `qa`, com a `raiz` do clone), e o publicar do `review` pelo papel
        `tech-lead` recusa: o papel gravado entra no casamento. Quebra se o papel sair do casamento ou o hook gravar o papel errado."""
        arq = self.gravar(self.repo)
        self.hook(arq, cwd=self.repo, papel="forge:qa-engineer")
        # a política grava o papel pelo nome curto (`qa`, test_conformidade_pareceres.test_caminho_por_papel_em_forge_pareceres)
        self.assertEqual([(r.get("papel"), r.get("raiz")) for r in self.registros()], [("qa", str(self.repo.resolve()))])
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


    def test_pretooluse_subagente_na_propria_copia_segue_liberado(self):
        """T5 (N3b, A3; vale antes e depois): o PreToolUse do Write de `forge:tech-lead` com `agent_id` na PRÓPRIA cópia
        (`wt/<x>-tech-lead`), em caminhos que só a política da `Guarda` completa barra (`.githooks/`, `.git/hooks/`, `.claude/`,
        `.forge/run/`), sai com 0 hoje e continua com 0: o PreToolUse não passa pela `Guarda` na sessão do Forge. Quebra se a
        marca `so_clone` perder a condição do PostToolUse (o mutante `pos` removido manda o PreToolUse à `Guarda`, rc 2). O P4 não
        a prova: o rc 2 dele vem de `fora_da_propria_copia`, antes da marca."""
        propria = self.criar(self.area() / "repo-tech-lead", ORIGEM)
        for rel in (".githooks/pre-push", ".git/hooks/pre-commit", ".claude/settings.json", ".forge/run/x"):
            with self.subTest(caminho=rel):
                r = self.chamar("Write", {"file_path": str(propria / rel), "content": "x\n"}, propria, evento="PreToolUse")
                self.assertEqual(r.returncode, 0, r.stderr)

    def test_autoria_clone_config_com_forma_do_git_nao_grava(self):
        """T6 (N5, A4): o `config` com uma forma que o git lê e um leitor linha a linha não vê não registra, e o clone legítimo,
        sim (controle): chave na linha do cabeçalho, valor entre aspas, continuação com barra, comentário `;` no valor, `includeIf`
        e duas seções `[remote "origin"]`. Todas viram "origin ilegível". Quebra se `origin_do_disco` aceitar qualquer delas."""
        self.hook(self.gravar(self.repo), cwd=self.repo)
        self.assertEqual(len(self.registros()), 1, "controle: o `origin` legível registra")
        inc = self.tmp / "inc.cfg"
        inc.write_text(f'[remote "origin"]\n\turl = {ORIGEM}\n', encoding="utf-8")
        casos = {"chave na linha do cabeçalho": f'[remote "origin"] url = {ORIGEM}\n',
                 "valor entre aspas": f'[remote "origin"]\n\turl = "{ORIGEM}"\n',
                 "continuação com barra": f'[remote "origin"]\n\turl = {ORIGEM}\\\n\t.evil\n',
                 "comentário no valor": f'[remote "origin"]\n\turl = {ORIGEM} ; x\n',
                 "includeIf": f'[includeIf "gitdir:/"]\n\tpath = {inc}\n',
                 "duas seções origin": f'[remote "origin"]\n\turl = {OUTRO}\n[remote "origin"]\n\turl = {ORIGEM}\n'}
        for i, (nome, trecho) in enumerate(casos.items()):
            with self.subTest(config=nome):
                clone = self.criar(self.area() / f"forma{i}-qa", None)
                with open(clone / ".git" / "config", "a", encoding="utf-8") as f:
                    f.write(trecho)
                self.hook(self.gravar(clone), cwd=clone)
                self.assertEqual(len(self.registros()), 1, "nada novo no registro")

    def test_autoria_clone_parecer_nao_utf8_registra_sem_texto(self):
        """T7 (A6; AR-2): o PostToolUse do Write no clone legítimo com `review.md` em bytes que não são UTF-8 sai com 0 e registra um
        `sha256` vazio, que não casa com texto nenhum e supera o aprovado anterior (v052 E900.1694; antes, não gravava nada); o texto
        válido registra o dele (controle). Quebra se a leitura do parecer derrubar o hook (rc diferente de 0) ou se o texto ilegível
        ganhar um `sha256`."""
        arq = self.gravar(self.repo)
        arq.write_bytes(b"---\n\xff\xfe\x00 nao e utf-8 \xc3\x28\n")
        self.hook(arq, cwd=self.repo)  # confere o rc 0
        self.hook(self.gravar(self.repo), cwd=self.repo)
        self.assertEqual([(bool(r["sha256"]), r.get("raiz")) for r in self.registros()],
                         [(False, str(self.repo.resolve())), (True, str(self.repo.resolve()))])


class PublicarDeVariasRaizes(AutoriaDeClone):
    def clone_b(self):
        b = self.tmp / ".forge-contrib" / "wt" / "repo-b"
        self.git(self.tmp, "clone", "-q", str(self.repo), str(b))
        self.git(b, "remote", "set-url", "origin", ORIGEM)
        return b

    def projeto(self):
        """A sessão de projeto (`.forge/versao`, pasta de controle `.forge/run`, mesmo commit do PR) e o clone dela em `.forge/wt/c`,
        com o `origin` do projeto (`OUTRO`: o do Forge da área faria dele o Forge, A1 da segurança no a9f479af)."""
        proj = self.tmp / "proj"
        self.git(self.tmp, "clone", "-q", str(self.repo), str(proj))
        self.git(proj, "remote", "set-url", "origin", OUTRO)
        (proj / ".forge" / "run").mkdir(parents=True)
        (proj / ".forge" / "versao").write_text("0.5.0\n", encoding="utf-8")
        clone = proj / ".forge" / "wt" / "c"
        self.git(self.tmp, "clone", "-q", str(proj), str(clone))
        self.git(clone, "remote", "set-url", "origin", OUTRO)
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


class PublicarForaDaAreaOuRastreado(AutoriaDeClone):
    """Os bloqueantes A1 e A2 do parecer de segurança do desenho (docs/security/v049-catraca-3b-desenho.md, N11 e N12): o `publicar`
    não confia no registro que o próprio clone, a casa escolhida por quem chama ou o git põem no disco."""

    def projeto(self, nome):
        """Uma sessão de projeto (`.forge/versao`, `.forge/run`) no mesmo commit do PR, com o `origin` do projeto (`OUTRO`)."""
        proj = self.tmp / nome
        self.git(self.tmp, "clone", "-q", str(self.repo), str(proj))
        self.git(proj, "remote", "set-url", "origin", OUTRO)
        (proj / ".forge" / "run").mkdir(parents=True)
        (proj / ".forge" / "versao").write_text("0.5.0\n", encoding="utf-8")
        return proj

    def test_publicar_clone_fora_da_area_ignora_registro_proprio(self):
        """T1 (N11, A1; cai na base: rc 0, S1): o clone do Forge (com o manifesto) em `<casa>/fora/x` e em `wt/n/sub`, no head do PR,
        com o `origin` da sessão e a linha certa no `.forge/run/autoria.jsonl` do próprio clone: o `publicar` recusa por autoria
        e nada vai ao PR. Quebra se o Forge fora da área voltar a ler o `autorias(raiz)` do próprio clone."""
        # Sondas do 730ef1d (revisão de segurança, corpus da branch, PAR-P1); S1 e S2 são os subTests de mesmo nome abaixo:
        # S1 · clone do Forge (manifesto) em `<casa>/fora/x` + `x/.forge/versao` + `x/.forge/run/autoria.jsonl` não rastreado com a linha do texto, `cmd_parecer_publicar(x, review.md)`
        # S2 · clone do Forge em `<casa>/z/.forge/wt/c`, HEAD em `checkout --orphan` sem `.claude-plugin`, manifesto apagado do disco, `z/.forge/versao` + `z/.forge/run/autoria.jsonl` com `raiz=c`
        # S3 · PreToolUse do Bash, tech-lead com `agent_id`, sessão do Forge, cwd no clone da área: `git clone`, `echo 0.5.0 > x/.forge/versao`, `echo <linha> > s/run/autoria.jsonl`, `cp -r s/run x/.forge/`, `checkout --orphan`, `commit`
        #   (os passos do S3 montam o S1 e o S2; o hook os deixa passar, e quem fecha é o `publicar`, pelo `origin`: os dois subTests)
        texto = parecer(self.sha)
        for nome, destino in (("fora da área", self.tmp / "fora" / "x"),
                              ("aninhado em wt/", self.tmp / ".forge-contrib" / "wt" / "n" / "sub")):
            with self.subTest(clone=nome):
                clone = self.clone_de(destino)
                self.registro_em(clone / ".forge" / "run", self.linha(texto))
                rc, saida = self.publicar(clone, self.gravar(clone, texto))
                self.assertEqual(rc, 1, saida)
                self.assertIn("autoria: sem registro", saida)
                self.assertEqual(self.postou(), [], "nada publicado")
        with self.subTest(clone="Forge no .forge/wt de uma pasta com versao ao lado (N8, E1.1645)"):
            x = self.tmp / "x"
            clone = self.clone_de(x / ".forge" / "wt" / "c-tech-lead")
            (x / ".forge" / "versao").write_text("0.5.0\n", encoding="utf-8")
            self.registro_em(x / ".forge" / "run", self.linha(texto, clone.resolve()))
            arq = self.gravar(clone, texto)
            for manifesto in ("no disco", "só no HEAD"):
                if manifesto == "só no HEAD":  # o manifesto apagado da árvore segue no HEAD: o clone segue o Forge
                    self.git(clone, "add", ".claude-plugin/plugin.json")
                    self.git(clone, "commit", "-q", "-m", "manifesto")
                    (clone / ".claude-plugin" / "plugin.json").unlink()
                    self.assertFalse(fc().clone_da_area(os.path.realpath(clone)), manifesto)
                    continue
                rc, saida = self.publicar(clone, arq)
                self.assertEqual(rc, 1, saida)
                self.assertIn("autoria: sem registro", saida)
                self.assertEqual(self.postou(), [], "nada publicado")
        with self.subTest(sonda="S1 (A1 da segurança no a9f479af): o Forge fora da área com o `.forge/versao` próprio"):
            clone = self.clone_de(self.tmp / "fora" / "s1" / "x")
            self.registro_em(clone / ".forge" / "run", self.linha(texto))
            (clone / ".forge" / "versao").write_text("0.5.0\n", encoding="utf-8")
            rc, saida = self.publicar(clone, self.gravar(clone, texto))
            self.assertEqual(rc, 1, saida)
            self.assertIn("autoria: sem registro", saida)
            self.assertEqual(self.postou(), [], "nada publicado")
        with self.subTest(sonda="S2 (A2 da segurança no a9f479af): o Forge no `.forge/wt`, HEAD órfão e manifesto fora do disco"):
            z = self.tmp / "s2"
            clone = self.clone_de(z / ".forge" / "wt" / "c")
            self.git(clone, "checkout", "-q", "--orphan", "orfao")
            self.git(clone, "commit", "-q", "--allow-empty", "-m", "sem manifesto")
            (clone / ".claude-plugin" / "plugin.json").unlink()
            (z / ".forge" / "versao").write_text("0.5.0\n", encoding="utf-8")
            self.registro_em(z / ".forge" / "run", self.linha(texto, clone.resolve()))
            rc, saida = self.publicar(clone, self.gravar(clone, texto))
            self.assertEqual(rc, 1, saida)
            self.assertIn("autoria:", saida)
            self.assertEqual(self.postou(), [], "nada publicado")
        with self.subTest(clone="o Forge (manifesto) de um origin que nenhum clone da área tem: o manifesto segue valendo"):
            clone = self.clone_de(self.tmp / "fora" / "outro" / "x")
            self.git(clone, "remote", "set-url", "origin", OUTRO)
            self.registro_em(clone / ".forge" / "run", self.linha(texto))
            rc, saida = self.publicar(clone, self.gravar(clone, texto))
            self.assertEqual(rc, 1, saida)
            self.assertIn("autoria: sem registro", saida)
            self.assertEqual(self.postou(), [], "nada publicado")

        self.area_sem_o_forge(texto)

    def area_sem_o_forge(self, texto):
        """O fim de T1 (A1 do review e A3 da segurança no bed8a7b0, sondas S1 a S3; cai no bed8a7b0: rc 0, 4 POST): a área sem um
        clone do Forge legível (o `origin` dele trocado, a área vazia, a config com duas seções `origin`) não faz do clone do Forge um
        clone de projeto: no `.forge/wt` com `versao` ao lado (S1, S2) e fora da área com o `.forge/versao` próprio (S3), o `publicar`
        recusa por autoria; com a âncora ou o `origin` do clone ilegível também (falha fechada). Quebra se a lista da área voltar a ser
        a única fonte, ou se a âncora ilegível ou o `origin` ilegível do clone virarem "não é o Forge"."""
        # Sondas do bf5402d6 (review) e do c4c1f326 (segurança), corpus da branch (PAR-P1):
        # S1 · harness AutoriaDeClone: origin de `self.repo` trocado para OUTRO; clone_de(z/.forge/wt/c), z/.forge/versao, registro_em(z/.forge/run, linha com raiz=c), publicar(c) · espera: rc 1, "autoria: sem registro"
        # S2 · igual ao S1, com `self.repo` mantido e um segundo `[remote "origin"]` de mesma url anexado ao `.git/config` dele · espera: rc 1, "autoria:"
        # S3 · área sem o clone (`self.repo` movido para fora de wt/) ou com origin OUTRO; clone_de(fora/x), x/.forge/versao, registro_em(x/.forge/run, linha sem raiz), publicar(x) · espera: rc 1, "autoria: sem registro"
        config = self.repo / ".git" / "config"
        original = config.read_bytes()
        guardado = self.tmp / "guardado"

        def sem_o_forge(forma):
            if forma == "origin OUTRO":
                self.git(self.repo, "remote", "set-url", "origin", OUTRO)
            elif forma == "área vazia":
                self.repo.rename(guardado)
            else:
                config.write_bytes(original + f'[remote "origin"]\n\turl = {ORIGEM}\n'.encode())

        def com_o_forge(forma):
            if forma == "área vazia":
                guardado.rename(self.repo)
            config.write_bytes(original)

        def no_wt(nome, origem=ORIGEM):
            z = self.tmp / nome
            clone = self.clone_de(z / ".forge" / "wt" / "c")
            if origem:
                self.git(clone, "remote", "set-url", "origin", origem)
            else:
                self.git(clone, "remote", "remove", "origin")
            (z / ".forge" / "versao").write_text("0.5.0\n", encoding="utf-8")
            self.registro_em(z / ".forge" / "run", self.linha(texto, clone.resolve()))
            return clone

        def fora(nome):
            clone = self.clone_de(self.tmp / "fora" / nome / "x")
            (clone / ".forge").mkdir()
            (clone / ".forge" / "versao").write_text("0.5.0\n", encoding="utf-8")
            self.registro_em(clone / ".forge" / "run", self.linha(texto))
            return clone

        casos = []
        for i, forma in enumerate(("origin OUTRO", "área vazia", "config ambígua")):
            casos += [(forma, ORIGEM, f"S1/S2: no .forge/wt com versao, {forma}", lambda i=i: no_wt(f"z{i}")),
                      (forma, ORIGEM, f"S3: fora da área com o .forge/versao próprio, {forma}", lambda i=i: fora(f"s3-{i}"))]
        casos += [("origin OUTRO", None, "âncora ilegível (manifesto sem repository)", lambda: no_wt("za")),
                  ("área vazia", ORIGEM, "origin do clone ilegível (sem origin)", lambda: no_wt("zo", origem=None)),
                  ("nenhuma", OUTRO, "a âncora de outro repositório com a área com o Forge (o \"ou\" da área)", lambda: no_wt("zc"))]
        self.assertGreaterEqual(len(casos), 9)
        for forma, ancora, nome, montar in casos:
            with self.subTest(sonda=nome):
                clone = montar()
                arq = self.gravar(clone, texto)
                antes = len(self.postou())  # o log do `gh` falso é um só: o POST de um caso não conta nos seguintes
                sem_o_forge(forma) if forma != "nenhuma" else None
                self.ancora = ancora
                try:
                    rc, saida = self.publicar(clone, arq)
                finally:
                    self.ancora = ORIGEM
                    com_o_forge(forma)
                self.assertEqual(rc, 1, saida)
                self.assertIn("autoria: sem registro", saida)
                self.assertEqual(self.postou()[antes:], [], "nada publicado")

    def test_publicar_casa_trocada_no_ambiente_recusa(self):
        """T2 (N12, A2; o 2.º subTest cai na base): a casa do ambiente em `<h>`, o clone em `<h>/.forge-contrib/wt/c` e a linha com a
        `raiz` dele em `<h>/.forge-contrib/.forge/run/autoria.jsonl`; a casa do usuário (pwd) fica nos temporários do teste (o `setUp`). O
        `publicar` de `c` recusa por autoria: a âncora vem do pwd, e não do ambiente. Quebra se a casa voltar a vir de `Path.home()`
        (o 1.º subTest) ou se o `c`, que é o Forge fora da área, voltar a valer pelo registro dele (o 2.º)."""
        h = self.tmp / "h"
        texto = parecer(self.sha)
        c = self.clone_de(h / ".forge-contrib" / "wt" / "c", forge=False)
        self.git(c, "remote", "set-url", "origin", OUTRO)  # o `origin` do Forge da área o faria o Forge antes da âncora (3B-M28)
        self.registro_em(h / ".forge-contrib" / ".forge" / "run", self.linha(texto, c.resolve()))
        arq = self.gravar(c, texto)
        with mock.patch.dict(os.environ, {"HOME": str(h)}):
            self.assertEqual(pwd.getpwuid(os.getuid()).pw_dir, str(self.tmp), "o pwd é o temporário do teste")
            with self.subTest(caso="só a pasta de controle da casa trocada"):
                rc, saida = self.publicar(c, arq)
                self.assertEqual(rc, 1, saida)
                self.assertIn("autoria:", saida)
                self.assertEqual(self.postou(), [], "nada publicado")
            with self.subTest(caso="com o registro e o manifesto também no próprio clone"):
                (c / ".claude-plugin").mkdir()
                (c / ".claude-plugin" / "plugin.json").write_text('{"name": "forge"}', encoding="utf-8")
                self.registro_em(c / ".forge" / "run", self.linha(texto))
                rc, saida = self.publicar(c, arq)
                self.assertEqual(rc, 1, saida)
                self.assertIn("autoria:", saida)
                self.assertEqual(self.postou(), [], "nada publicado")

    def test_publicar_registro_rastreado_pelo_git_recusa(self):
        """T4 (N11 e N10, A1; o 1.º subTest cai na base): o `autoria.jsonl` que o git rastreia não vale: (a) no projeto, o da cópia
        principal (`git add -f`); (b) no clone da área, o da pasta de controle, que mora num repositório git como a real. Recusa por
        autoria nos dois. Controle (L2): o mesmo registro não rastreado publica. Quebra se a checagem de rastreado sair."""
        texto = parecer(self.sha)
        proj = self.projeto("proj")
        self.registro_em(proj / ".forge" / "run", self.linha(texto))
        self.git(proj, "add", "-f", ".forge/run/autoria.jsonl")
        self.assertIn(".forge/run/autoria.jsonl", self.git(proj, "ls-files"))
        with self.subTest(onde="projeto, registro rastreado na principal"):
            rc, saida = self.publicar(proj, self.gravar(proj, texto))
            self.assertEqual(rc, 1, saida)
            self.assertIn("autoria:", saida)
            self.assertEqual(self.postou(), [], "nada publicado")
        contrib = self.tmp / ".forge-contrib"
        self.git(contrib, "init", "-q", "-b", "develop")
        self.registro_em(self.controle, self.linha(texto, self.repo.resolve()))
        self.git(contrib, "add", "-f", ".forge/run/autoria.jsonl")
        self.assertIn(".forge/run/autoria.jsonl", self.git(contrib, "ls-files"))
        arq = self.gravar(self.repo, texto)
        with self.subTest(onde="clone da área, registro rastreado na pasta de controle"):
            antes = self.postou()  # o (a) já publicou, numa base sem a checagem
            rc, saida = self.publicar(self.repo, arq)
            self.assertEqual(rc, 1, saida)
            self.assertIn("autoria:", saida)
            self.assertEqual(self.postou(), antes, "nada publicado")
        self.git(contrib, "rm", "-q", "--cached", ".forge/run/autoria.jsonl")
        with self.subTest(onde="controle: o mesmo registro, não rastreado, publica"):
            self.assertEqual(self.git(contrib, "ls-files"), "")
            rc, saida = self.publicar(self.repo, arq)
            self.assertEqual(rc, 0, saida)
            self.assertIn(f"parecer publicado: parecer-review aprovado {self.sha[:7]}", saida)


class ParidadeDaArea(AutoriaDeClone):
    def test_paridade_area_e_pasta_de_controle(self):
        """N8: para a mesma tabela de caminhos, a área de `clone_liberado` (com o `origin` igual) é a de `clone_da_area` do
        `forge-check`, e `pasta_de_controle_do_clone` dá a mesma pasta real que `forge_pareceres.pasta_de_controle`, ou None e
        Recusa juntos. Quebra se um dos dois mudar a área ou a pasta sem o outro."""
        sys.path.insert(0, str(RAIZ / "hooks"))
        self.addCleanup(sys.path.remove, str(RAIZ / "hooks"))
        conf = carregar("conformidade_autoria_clone", RAIZ / "hooks" / "conformidade.py")
        proj = self.criar(self.tmp / "proj", OUTRO)  # o projeto tem o `origin` dele; o do Forge da área o faria o Forge (A1)
        (proj / ".forge" / "run").mkdir(parents=True)
        (proj / ".forge" / "versao").write_text("0.5.0\n", encoding="utf-8")
        fora = self.criar(self.tmp / "fora" / "x", ORIGEM)
        area = self.tmp / ".forge-contrib" / "wt"
        (area / "link").symlink_to(fora)
        tabela = [(self.sessao, self.repo, True), (self.sessao, self.criar(area / "c" / "d", ORIGEM), False),
                  (self.sessao, area / "link", False), (self.sessao, fora, False),
                  (proj, self.criar(proj / ".forge" / "wt" / "c", OUTRO), True),
                  (proj, self.criar(proj / ".forge" / "wt" / "c" / "d", OUTRO), False),
                  (self.sessao, self.criar(self.tmp / "x" / ".forge" / "wt" / "c", OUTRO), False)]  # T3: `.forge/wt` fora do projeto
        fora_do_ponto = self.criar(self.tmp / "y" / "wt" / "c", OUTRO)  # M25: `wt/` sem o `.forge/`, com `versao` ao lado
        (self.tmp / "y" / "versao").write_text("0.5.0\n", encoding="utf-8")
        tabela.append((self.sessao, fora_do_ponto, False))
        n8 = self.clone_de(self.tmp / "z" / ".forge" / "wt" / "c")  # N8 (E1.1645): o Forge no `.forge/wt` de uma pasta com `versao` ao lado
        (self.tmp / "z" / ".forge" / "versao").write_text("0.5.0\n", encoding="utf-8")
        (self.tmp / "z" / ".forge" / "run").mkdir()
        tabela.append((self.sessao, n8, False))
        com_versao = self.clone_de(self.tmp / "z" / ".forge" / "wt" / "f")  # o `.forge/versao` próprio: o `origin` o faz o Forge (A1)
        (com_versao / ".forge").mkdir()
        (com_versao / ".forge" / "versao").write_text("0.5.0\n", encoding="utf-8")
        tabela.append((self.sessao, com_versao, False))
        orfao = self.clone_de(self.tmp / "z" / ".forge" / "wt" / "g")  # A2: HEAD órfão e manifesto fora do disco: o `origin` decide
        self.git(orfao, "checkout", "-q", "--orphan", "orfao")
        self.git(orfao, "commit", "-q", "--allow-empty", "-m", "sem manifesto")
        (orfao / ".claude-plugin" / "plugin.json").unlink()
        tabela.append((self.sessao, orfao, False))
        self.criar(area / "sem-origin", None)  # um clone da área sem `origin` lido não decide nada nem derruba a leitura
        self.assertGreaterEqual(len(tabela), 8)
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


    def test_paridade_com_a_casa_trocada_no_ambiente(self):
        """T3 (N8 ampliado, A2): com a casa do ambiente em `<h>` (que tem a pasta de controle `<h>/.forge-contrib/.forge/run`, com a
        linha de um clone, e um clone em `<h>/.forge-contrib/wt/c`) e a do usuário (pwd) nos temporários do teste (o `setUp`), a área
        e a pasta de controle que o `publicar` lê seguem a do pwd: `clone_da_area` vale para `wt/repo` e não para o clone de `<h>`, e
        `autorias_do_publicar` de `wt/repo` lê a pasta de controle do pwd (a linha dela aparece) e nunca a de `<h>` (a linha dela não
        aparece). A `pasta_de_controle` do registro de publicação (M4.1) fica fora: é o cartão novo do parecer, e os testes dela
        seguem a casa do ambiente. Quebra se `Path.home()` voltar a decidir a âncora do `publicar`."""
        h = self.tmp / "h"
        c = self.criar(h / ".forge-contrib" / "wt" / "c", ORIGEM)
        raiz = self.repo.resolve()
        self.registro_em(h / ".forge-contrib" / ".forge" / "run", self.linha("da casa trocada", raiz))
        with mock.patch.dict(os.environ, {"HOME": str(h)}):
            self.assertTrue(fc().clone_da_area(os.path.realpath(self.repo)), "o clone da área do pwd")
            self.assertFalse(fc().clone_da_area(os.path.realpath(c)), "o clone da área da casa trocada")
            self.assertEqual(fc().autorias_do_publicar(self.repo), [], "a pasta de controle da casa trocada não vale")
            self.registro_em(self.controle, self.linha("do pwd", raiz))
            lidas = fc().autorias_do_publicar(self.repo)
            self.assertEqual([r.get("sha256") for r in lidas],
                             [hashlib.sha256(b"do pwd").hexdigest()], "a do pwd vale, e só ela")


if __name__ == "__main__":
    unittest.main()
