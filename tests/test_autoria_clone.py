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
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_forge_pareceres import PEDIDO, GhFalso, fc, parecer  # noqa: E402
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

    def hook(self, arq, cwd, sessao=None, papel=PAPEL):
        """O PostToolUse do Write de um subagente, como o Claude Code o chama; a sessão é `CLAUDE_PROJECT_DIR`."""
        entrada = {"tool_name": "Write", "tool_input": {"file_path": str(arq)}, "agent_type": papel, "agent_id": "a1",
                   "hook_event_name": "PostToolUse", "tool_use_id": "toolu_1"}
        r = rodar("conformidade", entrada, cwd, extra={"HOME": str(self.tmp), "CLAUDE_PROJECT_DIR": str(sessao or self.sessao)})
        self.assertEqual(r.returncode, 0, r.stderr)

    def registros(self):
        """Só a pasta de controle da máquina: o contrato (opção a)."""
        arq = self.controle / "autoria.jsonl"
        return [json.loads(x) for x in arq.read_text(encoding="utf-8").splitlines()] if arq.exists() else []

    def gravados_em_algum_lugar(self):
        """Todo `autoria.jsonl` do temporário, onde estiver: a guarda negativa não depende do lugar onde um hook errado gravaria."""
        return sorted(str(p.relative_to(self.tmp)) for p in self.tmp.rglob("autoria.jsonl"))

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


if __name__ == "__main__":
    unittest.main()
