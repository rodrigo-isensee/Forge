"""E1.3679 (v049): abrir a sessão, salvar, desfazer e voltar de versão usam o git só no que o uso normal pede;
o filtro do projeto e os ganchos do commit e do envio, de uso normal, seguem valendo.

Os comandos inteiros rodam em repositórios de brinquedo, com a montagem do `Base` (tests/test_salvar_desfazer.py). A isca só cria
um arquivo-marca; `arma_*` prova antes que ela dispara no git comum, para a ausência da marca valer."""
import contextlib
import importlib.machinery
import importlib.util
import io
import os
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_salvar_desfazer  # noqa: E402  (o módulo, não a classe: importada aqui, os testes dela rodariam de novo)

RAIZ = Path(__file__).resolve().parent.parent


class Iscas(test_salvar_desfazer.Base):
    def setUp(self):
        super().setUp()
        self.marcas = self.tmp / "marcas"
        self.marcas.mkdir()
        self.git("switch", "-q", "-c", "trabalho/x")

    def isca(self, nome, corpo="cat"):
        arq = self.tmp / f"isca-{nome}"
        arq.write_text(f"#!/bin/sh\ntouch '{self.marcas}/{nome}'\n{corpo}\n", encoding="utf-8")
        arq.chmod(0o755)
        return str(arq)

    def rodaram(self):
        return sorted(m.name for m in self.marcas.iterdir())

    def limpa(self):
        for marca in self.marcas.iterdir():
            marca.unlink()

    def gancho(self, repo, nome):
        pasta = Path(self.git("rev-parse", "--absolute-git-dir", cwd=repo)) / "hooks"
        pasta.mkdir(exist_ok=True)
        (pasta / nome).write_bytes(Path(self.isca(f"{repo.name}-{nome}", "exit 0")).read_bytes())
        (pasta / nome).chmod(0o755)

    def aninha(self, dono, caminho="sub"):
        """Repositório em `caminho`, já no commit de `dono`, ainda sem isca."""
        pasta = dono / caminho
        pasta.mkdir(parents=True)
        self.git("init", "-q", cwd=pasta)
        (pasta / "f").write_text("a\n", encoding="utf-8")
        self.git("add", "f", cwd=pasta)
        self.git("commit", "-q", "-m", "n", cwd=pasta)
        self.git("add", caminho, cwd=dono)
        self.git("commit", "-q", "-m", "s", cwd=dono)
        return pasta

    def suja(self, pasta):
        (pasta / "f").write_text("b\n", encoding="utf-8")
        os.utime(pasta / "f", (1, 1))

    def arma_filtro(self, pasta):
        """Filtro, e não monitor: a isca tem de acusar o aninhado aberto por qualquer comando."""
        info = Path(self.git("rev-parse", "--absolute-git-dir", cwd=pasta)) / "info"
        info.mkdir(exist_ok=True)
        (info / "attributes").write_text("* filter=n\n", encoding="utf-8")
        for passo in ("clean", "smudge"):
            self.git("config", f"filter.n.{passo}", self.isca("aninhado"), cwd=pasta)

    def arma_aninhado(self, dono, pasta):
        self.arma_filtro(pasta)
        self.suja(pasta)
        self.git("status", "--porcelain", cwd=dono)
        self.assertEqual(self.rodaram(), ["aninhado"], "a isca não dispara no git comum: o teste não provaria nada")
        self.limpa()

    def arma_propria(self, repo):
        """Isca no monitor e na conferência de assinatura, com o último commit de assinatura de mentira."""
        cab, _, msg = self.git("cat-file", "commit", "HEAD", cwd=repo).partition("\n\n")
        novo = f"{cab}\ngpgsig -----BEGIN PGP SIGNATURE-----\n \n x\n -----END PGP SIGNATURE-----\n\n{msg}\n"
        (self.tmp / "commit").write_text(novo, encoding="utf-8")
        self.git("reset", "-q", "--soft", self.git("hash-object", "-t", "commit", "-w", str(self.tmp / "commit"), cwd=repo), cwd=repo)
        self.git("config", "core.fsmonitor", self.isca("monitor", "exit 1"), cwd=repo)
        self.git("config", "gpg.program", self.isca("assinatura", "exit 1"), cwd=repo)
        self.git("config", "log.showSignature", "true", cwd=repo)
        self.git("status", "--porcelain", cwd=repo)
        self.git("log", "-1", "--format=%s", cwd=repo)
        self.assertEqual(self.rodaram(), ["assinatura", "monitor"], "a isca não dispara no git comum")
        self.limpa()

    def arma_envio(self, pasta):
        """O aninhado com commit por enviar e gancho de envio, e a cópia configurada para descer a ele."""
        remoto = self.tmp / "sub.git"
        self.git("clone", "-q", "--bare", str(pasta), str(remoto), cwd=self.tmp)
        test_salvar_desfazer.remoto_sem_manutencao(remoto)
        self.git("remote", "add", "origin", str(remoto), cwd=pasta)
        self.git("fetch", "-q", "origin", cwd=pasta)
        self.git("switch", "-q", "-c", "trabalho/x", cwd=pasta)  # o envio que desce usa o mesmo nome de branch
        self.git("commit", "-q", "--allow-empty", "-m", "n2", cwd=pasta)
        self.gancho(pasta, "pre-push")
        self.git("config", "submodule.recurse", "true")

    def arma_comparador(self):
        """Programa de comparação na config, que o git comum roda ao comparar o preparado com o último registro."""
        self.git("config", "diff.external", self.isca("comparador", "exit 1"))
        self.git("config", "diff.trustExitCode", "true")
        self.escrever("isca.txt", "x\n")
        self.git("add", "isca.txt")
        subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=self.proj, env=self.env, timeout=30)
        self.assertEqual(self.rodaram(), ["comparador"], "a isca não dispara no git comum")
        self.git("rm", "-q", "-f", "isca.txt")
        self.limpa()

    def ok(self, r, *rodaram):
        self.assertEqual(r.returncode, 0, self.saida(r))
        self.assertEqual(self.rodaram(), sorted(rodaram))


class Salvar(Iscas):
    def test_conteudo_mudado_no_aninhado_nao_impede_o_resto(self):
        pasta = self.aninha(self.proj)
        self.arma_aninhado(self.proj, pasta)
        self.escrever("README.md", "dois\n")
        self.escrever("novo é.txt", "n\n")
        self.ok(self.forge("salvar", "m"))
        nomes = self.git("show", "-z", "--name-only", "--format=", "HEAD").strip("\0").split("\0")
        self.assertEqual(nomes, ["README.md", "novo é.txt"])
        self.assertEqual((pasta / "f").read_text(encoding="utf-8"), "b\n")

    def test_so_conteudo_do_aninhado_nao_e_mudanca_do_projeto(self):
        self.arma_aninhado(self.proj, self.aninha(self.proj))
        self.git("push", "-q", "origin", "trabalho/x")
        r = self.forge("salvar", "m")
        self.ok(r)
        self.assertIn("Não há nada novo para salvar", r.stdout)
        self.assertIn("A pasta sub é um repositório à parte: não a conferi", r.stdout)

    def test_aninhado_nao_conferido_e_dito_ao_salvar_e_ao_enviar(self):
        pasta, aviso = self.aninha(self.proj), "A pasta sub é um repositório à parte: não a conferi"
        self.arma_aninhado(self.proj, pasta)
        r = self.forge("salvar")
        self.ok(r)
        self.assertIn("enviei ao GitHub o que já estava salvo", r.stdout)
        self.assertEqual(r.stdout.count(aviso), 1)
        self.git("switch", "-q", "develop")
        self.git("merge", "-q", "trabalho/x")
        self.limpa()
        self.escrever("README.md", "dois\n")
        r = self.forge("salvar", "m")  # em branch protegida, que troca de branch antes de gravar
        self.ok(r)
        self.assertIn("Enviado ao GitHub, na branch trabalho/2", r.stdout)
        self.assertEqual(r.stdout.count(aviso), 1)
        pasta.rename(self.tmp / "fora")
        self.assertNotIn(aviso, self.forge("salvar", "m").stdout)

    def test_troca_de_commit_do_aninhado_segue_salva(self):
        pasta = self.aninha(self.proj, "a b/[s]ub")
        self.git("commit", "-q", "--allow-empty", "-m", "n2", cwd=pasta)
        self.arma_aninhado(self.proj, pasta)
        self.git("config", "diff.ignoreSubmodules", "all")  # a config da cópia não esconde a troca
        self.ok(self.forge("salvar", "m"))
        self.assertEqual(self.git("rev-parse", "HEAD:a b/[s]ub"), self.git("rev-parse", "HEAD", cwd=pasta))

    def test_aninhado_quebrado_ou_apagado_segue_como_antes(self):
        """Sem `.git` não há o que abrir: a pasta apagada sai do commit. Com `.git` que não aponta nada, o resto é salvo."""
        apagado, quebrado = self.aninha(self.proj, "apagado"), self.aninha(self.proj, "quebrado")
        for pasta in (apagado, quebrado):
            pasta.rename(self.tmp / pasta.name)
        quebrado.mkdir()
        (quebrado / ".git").write_text("gitdir: /nenhuma\n", encoding="utf-8")
        self.escrever("README.md", "dois\n")
        self.ok(self.forge("salvar", "m"))
        self.assertEqual(self.git("show", "--name-status", "--format=", "HEAD").split(), ["M", "README.md", "D", "apagado"])

    def prepara_e_desfaz(self):
        self.escrever("README.md", "dois\n")
        self.git("add", "README.md")
        self.escrever("README.md", "um\n")
        self.limpa()

    def test_mudanca_preparada_e_desfeita_nao_e_novidade(self):
        """Não sobra o que gravar: envia o que já estava salvo ou diz que não há nada novo, sem criar branch nem registro."""
        self.arma_aninhado(self.proj, self.aninha(self.proj))
        self.prepara_e_desfaz()
        topo = self.git("rev-parse", "HEAD")
        r = self.forge("salvar", "m")
        self.ok(r)
        self.assertIn("enviei ao GitHub o que já estava salvo", r.stdout)
        self.assertEqual((self.git("rev-parse", "HEAD"), self.topo_remoto("trabalho/x")), (topo, topo))
        self.git("switch", "-q", "develop")
        self.git("merge", "-q", "trabalho/x")
        self.prepara_e_desfaz()
        r = self.forge("salvar", "m")
        self.ok(r)
        self.assertIn("Não há nada novo para salvar", r.stdout)
        self.assertEqual((self.git("rev-parse", "HEAD"), self.ramo()), (topo, "develop"))

    def test_comparador_da_config_nao_roda(self):
        self.arma_comparador()
        self.escrever("README.md", "dois\n")
        self.ok(self.forge("salvar", "m"))
        self.assertEqual(self.git("show", "HEAD:README.md"), "dois")

    def test_config_da_copia_so_no_uso_normal(self):
        """O monitor não roda; o filtro do projeto e os ganchos do commit e do envio, sim."""
        self.arma_propria(self.proj)
        self.git("config", "filter.z.clean", self.isca("filtro", "tr a-z A-Z"))
        self.escrever(".gitattributes", "*.txt filter=z\n")
        self.escrever("a.txt", "abc\n")
        for nome in ("pre-commit", "pre-push"):
            self.gancho(self.proj, nome)
        self.ok(self.forge("salvar", "m"), "filtro", "proj-pre-commit", "proj-pre-push")
        self.assertEqual(self.git("-c", "core.fsmonitor=false", "show", "--no-show-signature", "HEAD:a.txt"), "ABC")

    def test_envio_do_registro_novo_nao_desce_ao_aninhado(self):
        self.arma_envio(self.aninha(self.proj))
        self.ok(self.forge("salvar", "m"))
        self.assertEqual(self.topo_remoto("trabalho/x"), self.git("rev-parse", "HEAD"))

    def test_envio_nao_desce_ao_aninhado(self):
        """O outro caminho: nada novo na pasta, só o registro por enviar."""
        pasta = self.aninha(self.proj)
        self.arma_envio(pasta)
        self.git("commit", "-q", "-am", "s2")
        self.ok(self.forge("salvar"))
        self.assertEqual(self.topo_remoto("trabalho/x"), self.git("rev-parse", "HEAD"))
        self.git("commit", "-q", "--allow-empty", "-m", "n3", cwd=pasta)
        self.git("commit", "-q", "-am", "s3")
        self.git("push", "-q", "origin", "trabalho/x")
        self.assertEqual(self.rodaram(), ["sub-pre-push"], "a isca não dispara no git comum")


class Desfazer(Iscas):
    def test_guarda_e_recupera_sem_abrir_o_aninhado(self):
        pasta = self.aninha(self.proj)
        self.arma_aninhado(self.proj, pasta)
        self.escrever("README.md", "dois\n")
        self.escrever("novo.txt", "n\n")
        r = self.forge("desfazer", entrada="sim\n")
        self.ok(r)
        self.assertNotIn(" sub", r.stderr)
        self.assertEqual((self.proj / "README.md").read_text(encoding="utf-8"), "um\n")
        self.assertFalse((self.proj / "novo.txt").exists())
        self.assertEqual((pasta / "f").read_text(encoding="utf-8"), "b\n")
        self.ok(self.forge("desfazer", "--recuperar", entrada="sim\n"))
        self.assertEqual((self.proj / "README.md").read_text(encoding="utf-8"), "dois\n")
        self.assertTrue((self.proj / "novo.txt").exists())

    def test_aninhado_apagado_volta_como_antes(self):
        """Sem `.git` não há o que abrir: a pasta apagada entra no que é guardado, como antes."""
        pasta = self.aninha(self.proj)
        pasta.rename(self.tmp / "fora")
        self.escrever("README.md", "dois\n")
        self.ok(self.forge("desfazer", entrada="sim\n"))
        self.assertTrue(pasta.is_dir())

    def test_ultimo_registro_vazio_nao_e_desfeito(self):
        pasta = self.aninha(self.proj)
        self.git("commit", "-q", "--allow-empty", "-m", "vazio")
        self.arma_aninhado(self.proj, pasta)
        topo = self.git("rev-parse", "HEAD")
        r = self.forge("desfazer", entrada="sim\n")
        self.assertEqual((r.returncode, self.rodaram()), (1, []), self.saida(r))
        self.assertIn("não mudou nenhum arquivo; não há o que desfazer", r.stderr)
        self.assertEqual(self.git("rev-parse", "HEAD"), topo)

    def test_guarda_sem_nada_a_gravar_nao_abre_o_aninhado(self):
        """O que é guardado de lado também vira commit: com a mudança preparada e desfeita e só com a troca de commit do aninhado."""
        pasta = self.aninha(self.proj)
        self.arma_aninhado(self.proj, pasta)
        self.escrever("README.md", "dois\n")
        self.git("add", "README.md")
        self.escrever("README.md", "um\n")
        self.limpa()
        r = self.forge("desfazer", entrada="sim\n")
        self.assertEqual(self.rodaram(), [], self.saida(r))
        self.assertEqual(self.git("status", "--porcelain", "--ignore-submodules=dirty"), "")
        self.assertEqual(self.git("show", "stash@{0}^2:README.md"), "dois")  # a versão preparada ficou guardada
        self.git("commit", "-q", "--allow-empty", "-m", "n2", cwd=pasta)
        self.limpa()
        self.ok(self.forge("desfazer", entrada="sim\n"))

    def test_ultimo_registro_desfeito_sem_programa_da_config(self):
        self.escrever("README.md", "dois\n")
        self.git("commit", "-q", "-am", "muda o texto")
        self.arma_propria(self.proj)
        r = self.forge("desfazer", entrada="sim\n")
        self.ok(r)
        self.assertIn('O último registro foi: "muda o texto"', r.stderr)
        self.assertEqual((self.proj / "README.md").read_text(encoding="utf-8"), "um\n")

    def test_ultimo_registro_desfeito_sem_abrir_o_aninhado(self):
        pasta = self.aninha(self.proj)
        self.escrever("README.md", "dois\n")
        self.git("commit", "-q", "-am", "muda o texto")
        self.arma_aninhado(self.proj, pasta)
        self.ok(self.forge("desfazer", entrada="sim\n"))
        self.assertEqual((self.proj / "README.md").read_text(encoding="utf-8"), "um\n")

    def test_envio_nao_desce_ao_aninhado(self):
        pasta = self.aninha(self.proj)
        self.arma_envio(pasta)
        self.git("commit", "-q", "-am", "s2")
        self.git("commit", "-q", "--allow-empty", "-m", "n3", cwd=pasta)
        self.git("commit", "-q", "-am", "s3")
        self.git("push", "-q", "--no-recurse-submodules", "origin", "trabalho/x")
        self.ok(self.forge("desfazer", entrada="sim\n"))
        self.assertEqual(self.topo_remoto("trabalho/x"), self.git("rev-parse", "HEAD"))


class VoltarVersao(Iscas):
    META = {"branch_antes": "trabalho/x", "branch_upgrade": "forge/upgrade", "plugin_antes": "1.0.0", "plugin_depois": "1.1.0"}

    def setUp(self):
        super().setUp()
        carga = importlib.machinery.SourceFileLoader("forge_voltar_versao", str(RAIZ / "bin/forge-voltar-versao"))
        self.vv = importlib.util.module_from_spec(importlib.util.spec_from_loader(carga.name, carga))
        with mock.patch.object(sys, "dont_write_bytecode", True):
            carga.exec_module(self.vv)
        (self.proj / ".forge").mkdir()
        self.escrever(".forge/versao", "1.1.0\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "atualiza")
        self.git("branch", "-f", "develop")
        self.ponto = self.tmp / "ponto"
        (self.ponto / "forge").mkdir(parents=True)
        (self.ponto / "forge/versao").write_text("1.0.0\n", encoding="utf-8")

    def chama(self, funcao, *args):
        saida = io.StringIO()
        with mock.patch.dict(os.environ, self.env, clear=True), contextlib.redirect_stdout(saida), contextlib.redirect_stderr(saida):
            return funcao(*args), saida.getvalue()

    def monta_branches_diferentes(self):
        """A develop tem o aninhado e a branch atual está um commit à frente: a troca de branch tem o que comparar."""
        pasta = self.aninha(self.proj, ".forge/sub")
        self.git("branch", "-f", "develop")
        self.escrever("README.md", "dois\n")
        self.git("commit", "-q", "-am", "adiante")
        self.arma_aninhado(self.proj, pasta)
        self.git("config", "core.fsmonitor", self.isca("monitor", "exit 1"))

    def test_volta_registrada_sem_abrir_aninhado_nem_monitor(self):
        self.monta_branches_diferentes()
        rc, saida = self.chama(self.vv.voltar_projeto, self.proj, self.ponto, self.META)
        self.assertEqual((rc, self.rodaram()), (0, []), saida)
        self.assertEqual(self.git("show", "forge/voltar-1.1.0:.forge/versao"), "1.0.0")

    def test_volta_registrada_sem_comparador_da_config(self):
        self.arma_comparador()
        rc, saida = self.chama(self.vv.voltar_projeto, self.proj, self.ponto, self.META)
        self.assertEqual((rc, self.rodaram()), (0, []), saida)
        self.assertEqual(self.git("show", "forge/voltar-1.1.0:.forge/versao"), "1.0.0")

    def test_volta_lista_so_os_arquivos_que_a_atualizacao_criou(self):
        self.escrever(".forge/novo", "n\n")
        self.git("add", ".forge/novo")
        self.git("commit", "-q", "-m", "arquivo da atualização")
        self.git("branch", "-f", "develop")
        rc, saida = self.chama(self.vv.voltar_projeto, self.proj, self.ponto, self.META)
        self.assertEqual((rc, [linha for linha in saida.splitlines() if linha.startswith("  - ")]), (0, ["  - .forge/novo"]), saida)

    def test_volta_sem_nada_a_registrar_nao_abre_aninhado(self):
        """Os arquivos já são os de antes: cria a branch, não há o que gravar e volta para a de onde saiu."""
        self.monta_branches_diferentes()
        (self.ponto / "forge/versao").write_text("1.1.0\n", encoding="utf-8")
        self.git("config", "--unset", "core.fsmonitor")
        rc, saida = self.chama(self.vv.voltar_projeto, self.proj, self.ponto, self.META)
        self.assertEqual((rc, self.rodaram(), self.ramo()), (0, [], "trabalho/x"), saida)
        self.assertIn("só o plugin voltou", saida)

    def test_volta_sem_nada_a_registrar_com_aninhado_em_outro_commit(self):
        """O aninhado muda de commit entre as branches: isso não é mudança a registrar na volta."""
        pasta = self.aninha(self.proj)
        self.git("branch", "-f", "develop")
        self.git("commit", "-q", "--allow-empty", "-m", "n2", cwd=pasta)
        self.git("commit", "-q", "-am", "s2")
        (self.ponto / "forge/versao").write_text("1.1.0\n", encoding="utf-8")
        self.arma_aninhado(self.proj, pasta)
        rc, saida = self.chama(self.vv.voltar_projeto, self.proj, self.ponto, self.META)
        self.assertEqual((rc, self.rodaram(), self.ramo()), (0, [], "trabalho/x"), saida)
        self.assertIn("só o plugin voltou", saida)
        self.assertFalse(self.vv.existe_branch(self.proj, "forge/voltar-1.1.0"))

    def test_volta_da_atualizacao_por_mesclar_nao_abre_aninhado(self):
        pasta = self.aninha(self.proj)
        self.git("switch", "-q", "-c", "forge/upgrade")
        self.escrever("README.md", "dois\n")
        self.git("commit", "-q", "-am", "atualização")
        self.arma_aninhado(self.proj, pasta)
        rc, saida = self.chama(self.vv.voltar_projeto, self.proj, self.ponto, self.META)
        self.assertEqual((rc, self.rodaram(), self.ramo()), (0, [], "trabalho/x"), saida)

    def test_troca_de_branch_nao_desce_ao_aninhado(self):
        pasta = self.aninha(self.proj)
        self.escrever(".gitmodules", '[submodule "sub"]\n\tpath = sub\n\turl = ./sub\n')
        self.git("add", ".gitmodules")
        self.git("commit", "-q", "-m", "m")
        self.git("switch", "-q", "-c", "forge/upgrade")
        self.suja(pasta)
        self.git("commit", "-q", "-am", "n2", cwd=pasta)
        self.git("commit", "-q", "-am", "s2")
        self.git("config", "submodule.sub.active", "true")
        self.git("config", "submodule.recurse", "true")
        self.arma_filtro(pasta)
        self.git("switch", "-q", "trabalho/x")
        self.assertEqual(self.rodaram(), ["aninhado"], "a isca não dispara no git comum que desce")
        self.git("switch", "-q", "forge/upgrade")
        os.utime(pasta / "f", (2, 2))  # mesmo conteúdo, outra data: quem abrir o aninhado relê o arquivo
        self.limpa()
        self.git("-c", "submodule.recurse=false", "status", "--porcelain")
        self.assertEqual(self.rodaram(), ["aninhado"], "a isca não dispara no git comum que só abre")
        os.utime(pasta / "f", (3, 3))
        self.limpa()
        rc, saida = self.chama(self.vv.voltar_projeto, self.proj, self.ponto, self.META)
        self.assertEqual((rc, self.rodaram(), self.ramo()), (0, [], "trabalho/x"), saida)

    def test_conferencia_de_mudancas_nao_abre_o_aninhado(self):
        self.arma_aninhado(self.proj, self.aninha(self.proj))
        fv = self.vv.fv
        with mock.patch.multiple(fv, recusar_dentro_do_claude=lambda _: None, tem_terminal=lambda: True, confirmar=lambda _: False,
                                 ultimo_ponto=lambda _: (self.ponto, self.META)), \
                mock.patch.object(sys, "argv", ["x"]), mock.patch.object(self.vv.Path, "cwd", lambda: self.proj):
            rc, saida = self.chama(self.vv.main)
        self.assertEqual((rc, self.rodaram()), (0, []), saida)
        self.assertIn("Vou voltar o Forge da versão 1.1.0 para a 1.0.0", saida)


class Sessao(Iscas):
    """`scripts/jarvis-forge` com o git de verdade: ~/Forge e a cópia vigente são clones do mesmo remoto de brinquedo."""

    def setUp(self):
        super().setUp()
        self.git("clone", "-q", "--branch", "develop", str(self.remoto), str(self.home / "Forge"), cwd=self.tmp)
        self.vigente = self.home / ".local/share/forge/vigente"
        self.git("switch", "-q", "develop")
        for nome in ("claude", "tmux"):
            (self.tmp / "bin" / nome).write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
            (self.tmp / "bin" / nome).chmod(0o755)
        self.env = {k: v for k, v in self.env.items() if not k.startswith(("XDG_", "TMUX", "FORGE_"))}
        self.env.update(FORGE_BASE="0", FORGE_LIMPEZA="0")

    def monta(self, aninhado):
        """A vigente no 1.º commit da develop e o remoto um commit à frente, com troca de commit no aninhado."""
        pasta = self.aninha(self.proj) if aninhado else None
        if aninhado:
            self.escrever(".gitmodules", f'[submodule "sub"]\n\tpath = sub\n\turl = {pasta}\n')
            self.git("add", ".gitmodules")
            self.git("commit", "-q", "-m", "m")
        self.git("push", "-q", "origin", "develop")
        self.git("clone", "-q", "--branch", "develop", str(self.remoto), str(self.vigente), cwd=self.tmp)
        if aninhado:
            self.git("-c", "protocol.file.allow=always", "submodule", "update", "-q", "--init", cwd=self.vigente)
            self.git("commit", "-q", "--allow-empty", "-m", "n2", cwd=pasta)
        self.escrever("README.md", "dois\n")
        self.git("commit", "-q", "-am", "novidade")
        self.git("push", "-q", "origin", "develop")

    def roda(self, *args):
        return subprocess.run(["bash", str(RAIZ / "scripts/jarvis-forge"), *args], env=self.env, cwd=self.home / "Forge",
                              capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=90)

    def em_dia(self):
        return self.git("rev-parse", "HEAD", cwd=self.vigente) == self.topo_remoto("develop")

    def atualiza_sem_isca(self, *args):
        r = self.roda(*args)
        self.assertEqual(self.rodaram(), [], self.saida(r))
        self.assertTrue(self.em_dia(), self.saida(r))

    def monta_com_aninhado(self):
        self.monta(aninhado=True)
        self.git("config", "submodule.recurse", "true", cwd=self.vigente)
        self.git("config", "protocol.file.allow", "always", cwd=self.vigente)
        self.arma_aninhado(self.vigente, self.vigente / "sub")

    def monta_com_ganchos(self):
        self.monta(aninhado=False)
        for nome in ("post-index-change", "post-merge", "reference-transaction"):
            self.gancho(self.vigente, nome)

    def test_atualizar_nao_abre_aninhado(self):
        self.monta_com_aninhado()
        self.atualiza_sem_isca("--atualizar-vigente")
        self.assertEqual((self.vigente / "sub/f").read_text(encoding="utf-8"), "b\n")

    def test_abertura_nao_abre_aninhado(self):
        self.monta_com_aninhado()
        self.atualiza_sem_isca("--sem-tmux")
        self.assertEqual((self.vigente / "sub/f").read_text(encoding="utf-8"), "b\n")

    def test_atualizar_nao_roda_gancho(self):
        self.monta_com_ganchos()
        self.atualiza_sem_isca("--atualizar-vigente")

    def test_abertura_nao_roda_gancho(self):
        self.monta_com_ganchos()
        self.atualiza_sem_isca("--sem-tmux")

    def test_aviso_com_a_sessao_aberta_nao_roda_programa(self):
        """Com o tmux aberto a cópia não é trocada: só busca e avisa."""
        self.monta_com_aninhado()
        self.git("config", "fetch.recurseSubmodules", "true", cwd=self.vigente)
        self.git("config", "core.fsmonitor", self.isca("monitor", "exit 1"), cwd=self.vigente)
        (self.tmp / "bin/tmux").write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        r = self.roda()
        self.assertEqual(self.rodaram(), [], self.saida(r))
        self.assertIn("a origin/develop já tem novidades", r.stderr)
        self.assertFalse(self.em_dia())

    def test_vigente_com_comando_na_config_nao_e_atualizada(self):
        self.monta(aninhado=False)
        self.arma_propria(self.vigente)
        self.git("config", "filter.z.clean", self.isca("filtro"), cwd=self.vigente)
        r = self.roda("--atualizar-vigente")
        self.assertEqual((r.returncode, self.rodaram()), (1, []), self.saida(r))
        self.assertIn("tem config local com comando; não atualizei", r.stderr)
        r = self.roda("--sem-tmux")  # avisa com a data da cópia, lida do último commit, e segue
        self.assertEqual(self.rodaram(), [], self.saida(r))
        self.assertIn("config local com comando; não atualizei, sigo com a cópia atual", r.stderr)
        self.assertRegex(r.stderr, r"ATRASADO desde \d{4}-\d\d-\d\d:")
        self.assertFalse(self.em_dia())

    def test_recusa_da_vigente_diz_como_sair(self):
        """Quem copia os comandos da mensagem, nas duas entradas, volta a atualizar."""
        for args in ("--atualizar-vigente",), ("--sem-tmux",):
            with self.subTest(args=args):
                if not self.vigente.exists():
                    self.monta(aninhado=False)
                self.git("reset", "-q", "--hard", "HEAD~1" if self.em_dia() else "HEAD", cwd=self.vigente)
                self.git("config", "core.fsmonitor", self.isca("monitor", "exit 1"), cwd=self.vigente)
                self.git("config", "filter.a b.clean", self.isca("filtro"), cwd=self.vigente)
                self.limpa()
                r = self.roda(*args)
                self.assertEqual(self.rodaram(), [], self.saida(r))
                self.assertFalse(self.em_dia())
                comandos = [li.split("tire-a: ")[1] for li in r.stderr.splitlines() if "tire-a: " in li]
                self.assertEqual(len(comandos), 2, r.stderr)
                for comando in comandos:
                    subprocess.run(["bash", "-c", comando], env=self.env, check=True, timeout=30)
                self.atualiza_sem_isca("--atualizar-vigente")


if __name__ == "__main__":
    unittest.main()
