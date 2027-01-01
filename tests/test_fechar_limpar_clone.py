"""LIMPAR-CLONE-NAO-LISTADO (v0478 E132.6): o --limpar do forge-fechar apaga o clone sem trabalho cujo HEAD é ancestral do head mesclado
(E128.2) e o que tem commit fora das refs remotas velhas dele, mas que as pontas lidas agora da origin alcançam (a tag local de um commit da
main, com a origin/main do clone velha); a leitura da origin é desta cópia, só por leitura. O campo `clone=` sai sempre (`nenhum` sem clone).

Reaproveita o ambiente de `test_forge_fechar.LimparClones` (HOME temporário, git e gh falsos de `test_fechar.Fechar`).
"""
import os
import pty
import re
import select
import shutil
import signal
import subprocess
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_forge_fechar as ff  # noqa: E402  (o módulo, não a classe: a classe seria coletada de novo aqui)

# ls-remote das pontas que falha (rede fora): o commit fora das refs do clone não se prova na origem
LS_REMOTE_FALHA = '''#!/usr/bin/env bash
if [ "$#" = 3 ] && [ "$1 $2 $3" = "ls-remote origin refs/*" ]; then echo "HTTP 502" >&2; exit 1; fi
exec "$GIT_DE_BAIXO" "$@"
'''

# O git falso de `test_fechar` só anota chamadas e injeta falhas que este módulo não usa (as dele vêm por `embrulhar` e `git_que_falha`), e
# cobrava um bash a cada chamada do git. O mesmo caminho do PATH passa a ser link para o git de verdade.
def com_o_git_direto(montar):
    def setUp(teste):
        montar(teste)
        falso = teste.tmp / "bin" / "git"
        falso.unlink()
        falso.symlink_to(teste.env["REAL_GIT_FALSO"])

    return setUp


class LimparCloneNaoListado(unittest.TestCase):
    L = ff.LimparClones
    setUp = com_o_git_direto(L.setUp)
    tearDown, git, fechar, resumo, clone, mesclado, limpar, fica = L.tearDown, L.git, L.fechar, L.resumo, L.clone, L.mesclado, L.limpar, L.fica

    def avancar_a_branch(self):  # outro commit na melhoria/x, enviado de outra cópia: o clone fica no head antigo
        self.git("switch", "-q", "melhoria/x")
        self.git("commit", "-q", "--allow-empty", "-m", "feat: mais")
        self.git("push", "-q", "origin", "melhoria/x")
        self.git("switch", "-q", "develop")

    def tag_com_ref_velha(self, d):  # E128.2: a tag local de um commit que a origin tem, numa branch que a ref remota do clone não cobre
        self.git("switch", "-q", "--detach", cwd=d)
        self.git("commit", "-q", "--allow-empty", "-m", "release", cwd=d)
        self.git("tag", "v9", cwd=d)
        self.git("push", "-q", "origin", "HEAD:refs/heads/outra", cwd=d)
        self.git("update-ref", "-d", "refs/remotes/origin/outra", cwd=d)
        self.git("switch", "-q", "melhoria/x", cwd=d)

    def test_head_ancestral_do_mesclado_e_apagado(self):
        d = self.clone()
        self.avancar_a_branch()
        r = self.limpar()
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(self.resumo(r), ["limpeza: remota=ok worktree=ok branch=ok clone=ok"])
        self.assertFalse(d.exists())

    def test_head_mesclado_que_esta_copia_nao_le_e_buscado_e_o_clone_ancestral_sai(self):
        # o head mesclado veio de outra cópia e a branch já saiu da origin: só a busca dos mesclados o traz para o merge-base
        d = self.clone()
        outra = self.tmp / "outra"
        self.git("clone", "-q", str(self.remoto), str(outra), cwd=self.tmp)
        self.git("switch", "-q", "melhoria/x", cwd=outra)
        self.git("commit", "-q", "--allow-empty", "-m", "feat: de outra cópia", cwd=outra)
        self.git("push", "-q", "origin", "melhoria/x", cwd=outra)
        mesclado = self.git("rev-parse", "HEAD", cwd=outra)
        self.git("push", "-q", "origin", "--delete", "melhoria/x", cwd=outra)
        self.git("branch", "-q", "-D", "melhoria/x")  # a local, no head antigo, ficaria pendente: o teste é do clone
        objetos = self.git("cat-file", "--batch-all-objects", "--batch-check=%(objectname)").split()
        self.assertNotIn(mesclado, objetos)  # esta cópia não o lê antes do fechamento
        (self.estado / "lista_extra").write_text(f"234 MERGED develop {mesclado}\n")
        r = self.fechar("p1", "--ref", "melhoria/x", "--limpar")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertTrue(self.resumo(r)[0].endswith(" clone=ok"), r.stdout)
        self.assertFalse(d.exists())

    def test_commit_que_a_origin_tem_com_ref_velha_no_clone_e_apagado(self):
        d = self.clone()
        self.tag_com_ref_velha(d)
        r = self.limpar()
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(self.resumo(r), ["limpeza: remota=ok worktree=ok branch=ok clone=ok"])
        self.assertFalse(d.exists())
        self.assertEqual(self.git("for-each-ref", "refs/remotes/origin/outra", "refs/tags"), "")  # a busca não criou ref nesta cópia

    def test_leitura_da_origin_que_falha_deixa_o_clone(self):
        d = self.clone()
        self.tag_com_ref_velha(d)
        embrulho = self.tmp / "bin2"
        embrulho.mkdir()
        (embrulho / "git").write_text(LS_REMOTE_FALHA, encoding="utf-8")
        (embrulho / "git").chmod(0o755)
        self.env.update(GIT_DE_BAIXO=str(self.tmp / "bin" / "git"), PATH=f"{embrulho}{os.pathsep}{self.env['PATH']}")
        self.fica(d, self.limpar())

    # FECHAR-LIMPAR-URL-GIT (v0478 E166.1): o origin do clone casa com o desta cópia sem o `.git` e sem a barra finais; o de outro origin
    # fica pendente, com aviso e leitura, nunca em silêncio.
    def com_origins(self, aqui, dela):  # o remoto do ambiente é `remoto.git`; `base` é ele sem o `.git`
        base = str(self.remoto)[:-len(".git")]
        d = self.clone()
        self.git("remote", "set-url", "origin", base + aqui)
        self.git("remote", "set-url", "origin", base + dela, cwd=d)
        r = self.limpar()
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(self.resumo(r), ["limpeza: remota=ok worktree=ok branch=ok clone=ok"])
        self.assertFalse(d.exists())

    def test_clone_sem_ponto_git_e_da_mesma_origin(self):
        self.com_origins(".git", "")

    def test_clone_com_barra_final_e_da_mesma_origin(self):
        self.com_origins(".git", ".git/")

    def test_copia_com_ponto_git_e_barra_casa_com_o_clone_sem_os_dois(self):
        self.com_origins(".git/", "")

    def test_clone_de_outro_origin_fica_pendente_e_avisa(self):
        d = self.clone()
        self.git("remote", "set-url", "origin", str(self.tmp / "outro.git"), cwd=d)
        r = self.limpar()
        self.assertEqual(r.returncode, 3, r.stderr + r.stdout)
        self.assertTrue(d.is_dir())
        self.assertTrue(self.resumo(r)[0].endswith(" clone=pendente"), r.stdout)
        self.assertIn(f"o clone {d} está na branch melhoria/x, mas o origin dele não é o desta cópia", r.stderr)
        self.assertIn(f"{PREFIXO}{d} remote -v\n", r.stdout)
        self.assertNotIn("rm -rf", r.stdout)
        self.assertNotIn("outro.git", r.stdout + r.stderr)  # a URL não sai na tela

    # LIMPAR-CLONE-PARECER (v0481 E14.1): o commit da branch já mesclada, com a ref remota dela apagada no clone, vale como mesclado se é
    # ancestral do head do PR MERGED; trabalho de verdade continua pendente (a tag local: test_forge_fechar.LimparClones).
    def parecer_mesclado(self, d, depois=False):  # o parecer do clone vai à origin, o autor avança, a branch sai da origin e do clone
        self.git("commit", "-q", "--allow-empty", "-m", "docs: parecer", cwd=d)
        self.git("push", "-q", "origin", "melhoria/x", cwd=d)
        self.git("fetch", "-q", "origin", "melhoria/x")
        self.git("switch", "-q", "melhoria/x")
        self.git("merge", "-q", "--ff-only", "origin/melhoria/x")
        self.git("commit", "-q", "--allow-empty", "-m", "fix: volta do autor")
        self.git("push", "-q", "origin", "melhoria/x")
        self.git("switch", "-q", "develop")
        self.git("push", "-q", "origin", "--delete", "melhoria/x")
        self.git("update-ref", "-d", "refs/remotes/origin/melhoria/x", cwd=d)
        if depois:
            self.git("commit", "-q", "--allow-empty", "-m", "trabalho do clone", cwd=d)

    def test_parecer_ancestral_do_head_mesclado_sai_sem_a_ref_remota(self):
        d = self.clone()
        self.parecer_mesclado(d)
        r = self.limpar()
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertTrue(self.resumo(r)[0].endswith(" clone=ok"), r.stdout)
        self.assertFalse(d.exists())

    def test_commit_do_clone_depois_do_head_mesclado_fica(self):
        d = self.clone()
        self.parecer_mesclado(d, depois=True)
        self.fica(d, self.limpar())

    def test_sem_clone_o_campo_sai_nenhum(self):
        r = self.limpar()
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(self.resumo(r), ["limpeza: remota=ok worktree=ok branch=ok clone=nenhum"])

    # FECHAR-LIMPAR-APAGA-IGNORADO (v049 E1.3464): o arquivo ignorado segura o clone, salvo o bytecode do Python, a pasta de estado dos hooks e
    # o conteúdo igual ao de um arquivo versionado no HEAD já enviado. O exclude é o do clone (`.git/info/exclude`).
    PARECER = ".forge/pareceres/p1/review.md"

    def com_ignorado(self, *arquivos, publicado=None):  # publicado: o docs/reviews/p1.md no commit enviado e mesclado da melhoria/x
        d = self.clone()
        if publicado is not None:
            (d / "docs" / "reviews").mkdir(parents=True)
            (d / "docs" / "reviews" / "p1.md").write_bytes(publicado)
            self.git("add", "docs/reviews/p1.md", cwd=d)
            self.git("commit", "-q", "-m", "docs: parecer", cwd=d)
            self.git("push", "-q", "origin", "melhoria/x", cwd=d)
            self.git("fetch", "-q", "origin", "melhoria/x:melhoria/x")
        with (d / ".git" / "info" / "exclude").open("a", encoding="utf-8") as f:
            f.write("/.forge\n*.pyc\n__pycache__/\n.env\n/ign*\n")
        for nome, conteudo in arquivos:
            (d / nome).parent.mkdir(parents=True, exist_ok=True)
            (d / nome).write_bytes(conteudo)
        self.assertEqual(self.git("status", "--porcelain", cwd=d), "")  # tudo o que entrou é ignorado: só o --ignored o vê
        return d

    def sai(self, d):
        r = self.limpar()
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(self.resumo(r), ["limpeza: remota=ok worktree=ok branch=ok clone=ok"])
        self.assertFalse(d.exists())

    def test_parecer_ignorado_sem_igual_enviado_fica(self):  # o /.forge inteiro é ignorado: o log do run/ não esconde o parecer
        d = self.com_ignorado((".forge/run/testes.log", b"x\n"), (self.PARECER, b"aprovado\n"))
        r = self.limpar()
        self.fica(d, r)
        self.assertIn("arquivo ignorado", r.stderr)
        self.assertIn("status --short --branch --ignored", r.stdout)

    def test_parecer_diferente_do_enviado_em_um_byte_fica(self):
        d = self.com_ignorado((self.PARECER, b"aprovado.\n"), publicado=b"aprovado\n")
        self.fica(d, self.limpar())

    def test_parecer_igual_ao_enviado_sai(self):
        self.sai(self.com_ignorado((self.PARECER, b"aprovado\n"), publicado=b"aprovado\n"))

    def test_igual_a_um_commit_so_local_fica(self):
        d = self.com_ignorado((self.PARECER, b"aprovado\n"))
        (d / "p1.md").write_bytes(b"aprovado\n")
        self.git("add", "p1.md", cwd=d)
        self.git("commit", "-q", "-m", "docs: parecer local", cwd=d)
        self.fica(d, self.limpar())

    def test_igual_a_um_commit_local_ja_desfeito_fica(self):  # o blob existe no clone, mas nenhum commit enviado o tem
        d = self.com_ignorado((self.PARECER, b"aprovado\n"))
        (d / "p1.md").write_bytes(b"aprovado\n")
        self.git("add", "p1.md", cwd=d)
        self.git("commit", "-q", "-m", "docs: parecer local", cwd=d)
        self.git("reset", "-q", "--hard", "HEAD~1", cwd=d)
        self.fica(d, self.limpar())

    def test_bytecode_e_log_dos_hooks_saem(self):
        self.sai(self.com_ignorado(("bin/__pycache__/a.cpython-312.pyc", b"\0"), ("__pycache__/com espaço.pyc", b"\0"),
                                   (".forge/run/testes.log", b"x\n"), (".forge/run/sub/a\nb.json", b"{}\n")))

    def test_ignorado_que_nao_se_regenera_fica(self):
        clones = []
        for nome in ("solto.pyc", "__pycache__/sub/a.pyc", "__pycache__/nota.txt", "x__pycache__/a.pyc", ".env", ".forge/running/a", "sub/.forge/run/a",
                     "ign com espaço", "ign\nquebra", "ign\n!! .forge/run/x"):
            clones.append((nome, self.clone(f"c{len(clones)}")))
            d = clones[-1][1]
            (d / ".git" / "info" / "exclude").write_text("*\n", encoding="utf-8")
            (d / nome).parent.mkdir(parents=True, exist_ok=True)
            (d / nome).write_bytes(b"trabalho\n")
        r = self.limpar()
        for nome, d in clones:
            with self.subTest(nome=nome):
                self.fica(d, r)

    def test_bytecode_de_nome_que_nao_e_utf8_fica(self):  # a mesma regra do `gerado` do forge-copia: o Python não o gera
        d = self.com_ignorado()
        (d / "__pycache__").mkdir()
        with open(os.fsencode(d / "__pycache__") + b"/a\xff.pyc", "wb") as f:
            f.write(b"\0")
        self.env["LC_ALL"] = "C"  # no locale C o `[^/]` do bash casa o byte solto: quem recusa é o iconv
        self.fica(d, self.limpar())

    def test_bytecode_que_o_git_nao_ignora_fica(self):  # a isenção é só do ignorado (`!! `), como no `gerado`
        d = self.clone()
        (d / "bin" / "__pycache__").mkdir(parents=True)
        (d / "bin" / "__pycache__" / "a.pyc").write_bytes(b"\0")
        self.fica(d, self.limpar())

    def test_link_ignorado_para_conteudo_enviado_fica(self):  # o hash seguiria o link: o que some é o link
        d = self.com_ignorado(publicado=b"aprovado\n")
        (d / "ign-link").symlink_to("docs/reviews/p1.md")
        self.fica(d, self.limpar())

    def test_repositorio_ignorado_na_pasta_dos_hooks_fica(self):  # o status não desce nele: `!! .forge/run/repo/`
        d = self.com_ignorado()
        self.git("init", "-q", str(d / ".forge" / "run" / "repo"))
        self.git("commit", "-q", "--allow-empty", "-m", "só aqui", cwd=d / ".forge" / "run" / "repo")
        self.fica(d, self.limpar())

    def git_que_falha(self, comando):  # o git do script falha só neste comando, depois de imprimir a saída dele
        embrulho = self.tmp / "bin2"
        embrulho.mkdir()
        (embrulho / "git").write_text(f'#!/usr/bin/env bash\n"$GIT_DE_BAIXO" "$@" || exit\ncase " $* " in *" {comando} "*) exit 1 ;; esac\n',
                                      encoding="utf-8")
        (embrulho / "git").chmod(0o755)
        self.env.update(GIT_DE_BAIXO=str(self.tmp / "bin" / "git"), PATH=f"{embrulho}{os.pathsep}{self.env['PATH']}")

    def test_status_que_falha_fica(self):
        d = self.com_ignorado()
        self.git_que_falha("status")
        self.fica(d, self.limpar())

    def test_arvore_enviada_que_nao_se_le_fica(self):
        d = self.com_ignorado()
        self.git_que_falha("ls-tree")
        self.fica(d, self.limpar())

    def test_ignorado_que_nao_se_le_fica(self):
        d = self.com_ignorado((self.PARECER, b"aprovado\n"), publicado=b"aprovado\n")
        self.git_que_falha("hash-object")
        self.fica(d, self.limpar())

    def test_atributo_text_do_clone_nao_muda_a_comparacao(self):  # com a conversão de fim de linha, o local viraria o enviado
        d = self.com_ignorado((self.PARECER, b"aprovado\r\n"), publicado=b"aprovado\n")
        (d / ".git" / "info" / "attributes").write_text(".forge/** text\n", encoding="utf-8")
        self.fica(d, self.limpar())

    def test_faxina_dos_antigos_poupa_o_ignorado_e_apaga_o_enviado(self):  # o limpar_antigos usa a mesma conferência
        d, igual = self.clone("c2", "develop"), self.clone("c3", "develop")
        for c, conteudo in ((d, b"so aqui\n"), (igual, (igual / "a").read_bytes())):
            self.git("switch", "-q", "-c", "melhoria/y", cwd=c)
            (c / ".git" / "info" / "exclude").write_text("/.forge\n", encoding="utf-8")
            (c / self.PARECER).parent.mkdir(parents=True)
            (c / self.PARECER).write_bytes(conteudo)
            ff.envelhecer(c)
        r = self.limpar()
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertTrue((d / self.PARECER).is_file(), r.stdout)
        self.assertFalse(igual.exists(), r.stdout)

    # FECHAR-DEFEITOS-TRIADOS (v052 E900.165): a entrada `assume-unchanged` ou `skip-worktree` não aparece no `git status`; a marca segura o clone,
    # com o arquivo editado, apagado ou igual. A marca entra antes da mudança, e o status vazio prova que só o índice a denuncia.
    MARCAS = (("--assume-unchanged",), ("--skip-worktree",), ("--assume-unchanged", "--skip-worktree"))

    def marcado(self, d, marcas, conteudo=b"so aqui\n"):  # conteudo None: apaga o arquivo; b"": o deixa como está
        for marca in marcas:
            self.git("update-index", marca, "a", cwd=d)
        if conteudo is None:
            (d / "a").unlink()
        elif conteudo:
            (d / "a").write_bytes(conteudo)
        self.assertEqual(self.git("status", "--porcelain", cwd=d), "")

    # FECHAR-AVISO-DO-CLONE-MARCADO (v052 E900.250): o clone que ficou por marca (ou índice ilegível) é conferido pelo ls-files, com a pasta.
    def fica_marcado(self, d, r):
        self.assertEqual(r.returncode, 3, r.stderr + r.stdout)
        self.assertTrue(d.is_dir())
        self.assertTrue(self.resumo(r)[0].endswith(" clone=pendente"), r.stdout)
        pasta = str(d).replace(" ", "\\ ")  # como o printf %q escreve o espaço
        self.assertIn(f"# confira a marca no índice, que o git status não mostra; só apague depois de decidir\n{PREFIXO}{pasta} ls-files -v\n", r.stdout)
        self.assertNotIn(f"-C {pasta} status", r.stdout)
        self.assertIn(f"que o git status não mostra) ou o índice não se lê; confira com {PREFIXO}{pasta} ls-files -v\n", r.stderr)
        self.assertNotIn("rm -rf", r.stdout)

    def test_comando_pendente_da_pasta_com_espaco_mostra_a_marca(self):
        d = self.clone("c com espaço")
        self.marcado(d, ("--assume-unchanged",))
        r = self.limpar()
        self.fica_marcado(d, r)
        comando = next(linha for linha in r.stdout.splitlines() if linha.endswith(" ls-files -v"))
        saida = subprocess.run(["bash", "-c", comando], cwd=self.tmp, env=self.env, capture_output=True, text=True, check=True, timeout=60)
        self.assertIn("h a", saida.stdout.splitlines())

    def test_mudanca_comum_depois_do_clone_marcado_segue_com_o_status(self):  # o motivo de um clone não passa ao seguinte
        marcado, mudado = self.clone("c1"), self.clone("c2")
        self.marcado(marcado, ("--skip-worktree",))
        (mudado / "a").write_bytes(b"so aqui\n")
        r = self.limpar()
        self.fica_marcado(marcado, r)
        self.fica(mudado, r)
        self.assertNotIn(f"-C {mudado} ls-files", r.stdout + r.stderr)

    def test_marca_no_indice_fica(self):
        casos = [(marcas, self.clone(f"c{i}")) for i, marcas in enumerate(self.MARCAS)]
        for marcas, d in casos:
            self.marcado(d, marcas)
        r = self.limpar()
        for marcas, d in casos:
            with self.subTest(marcas=marcas):
                self.fica_marcado(d, r)
        self.assertIn("marca no índice", r.stderr)

    def test_marca_com_o_arquivo_apagado_ou_sem_mudanca_fica(self):
        apagado, igual = self.clone("c1"), self.clone("c2")
        self.marcado(apagado, ("--assume-unchanged",), None)
        self.marcado(igual, ("--assume-unchanged",), b"")
        r = self.limpar()
        self.fica_marcado(apagado, r)
        self.fica_marcado(igual, r)

    def test_marca_em_indice_dividido_fica(self):
        d = self.clone()
        self.git("update-index", "--split-index", cwd=d)
        self.marcado(d, ("--assume-unchanged",))
        self.fica_marcado(d, self.limpar())

    def test_arquivo_editado_fora_do_recorte_do_sparse_checkout_fica(self):
        d = self.clone()
        self.git("sparse-checkout", "set", "--no-cone", "/nada", cwd=d)
        self.git("config", "sparse.expectFilesOutsideOfPatterns", "true", cwd=d)
        self.marcado(d, ())
        self.fica_marcado(d, self.limpar())

    def test_nome_com_quebra_de_linha_sem_marca_sai(self):  # sem o -z, os pedaços do nome passariam por marca
        d = self.clone()
        (d / "x\nh y\nS z").write_bytes(b"x\n")
        self.git("add", "-A", cwd=d)
        self.git("commit", "-q", "-m", "feat: nome", cwd=d)
        self.git("push", "-q", "origin", "melhoria/x", cwd=d)
        self.git("fetch", "-q", "origin", "melhoria/x:melhoria/x")
        self.sai(d)

    def test_indice_que_nao_se_le_fica(self):
        d = self.clone()
        self.git_que_falha("ls-files -v -z")
        self.fica_marcado(d, self.limpar())

    def test_faxina_dos_antigos_poupa_a_marca_no_indice(self):
        casos = [(marcas, self.clone(f"c{i}", "develop")) for i, marcas in enumerate((*self.MARCAS, ()))]
        for marcas, d in casos:
            self.git("switch", "-q", "-c", "melhoria/y", cwd=d)
            if marcas:
                self.marcado(d, marcas)
            ff.envelhecer(d)
        r = self.limpar()
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        for marcas, d in casos:
            with self.subTest(marcas=marcas):
                self.assertEqual(d.is_dir(), bool(marcas), r.stdout)

    # LIMPAR-GIT-PONTOS-CEGOS (v052 E900.651, E900.672): o conteúdo que só o reflog do clone guarda, e nenhum commit do servidor, e a pasta de
    # trabalho em outro lugar seguram o clone; o motivo sai na tela, com a leitura que o mostra.
    NO_REFLOG = "rev-list --oneline --reflog --not --remotes"
    MOTIVO = "guarda só no reflog conteúdo que não está no servidor, ou o reflog não se lê"

    def commit(self, d, mensagem, **arquivos):  # None apaga o arquivo
        for nome, conteudo in arquivos.items():
            if conteudo is None:
                (d / nome).unlink()
            else:
                (d / nome).write_text(conteudo, encoding="utf-8")
        self.git("add", "-A", "--", *arquivos, cwd=d)
        self.git("commit", "-q", "-m", mensagem, cwd=d)

    def so_no_reflog(self, d):  # o commit desfeito: nenhuma ref nem o status o mostram
        self.commit(d, "trabalho desfeito", trabalho="so aqui\n")
        sha = self.git("rev-parse", "HEAD", cwd=d)
        self.git("reset", "-q", "--hard", "HEAD~1", cwd=d)
        self.assertEqual(self.git("rev-list", "--all", "--not", "--remotes", cwd=d), "")
        return sha

    def pasta_em_outro_lugar(self, d, nome="fora"):  # o git olha a outra pasta, igual ao HEAD; o arquivo novo do clone não aparece no status
        fora = self.tmp / nome
        fora.mkdir()
        self.git("--work-tree", str(fora), "checkout", "-q", "-f", "HEAD", "--", ".", cwd=d)
        self.git("config", "core.worktree", str(fora), cwd=d)
        (d / "novo").write_text("so aqui\n", encoding="utf-8")
        self.assertEqual(self.git("status", "--porcelain", cwd=d), "")

    def fica_por(self, d, r, comando, motivo):
        self.assertEqual(r.returncode, 3, r.stderr + r.stdout)
        self.assertTrue(d.is_dir())
        self.assertTrue(self.resumo(r)[0].endswith(" clone=pendente"), r.stdout)
        self.assertIn(f"# confira o que segura o clone; só apague depois de decidir\n{comando}\n", r.stdout)
        self.assertIn(f"aviso: o clone {d} {motivo}", r.stderr)
        self.assertNotIn("rm -rf", r.stdout)

    def fica_com(self, d, r, leitura, motivo):
        self.fica_por(d, r, f"{PREFIXO}{d} {leitura}", motivo)

    def fica_pelo_arquivo(self, d, r, arquivo):  # o aviso nomeia o arquivo do `.git`, e a leitura sugerida mostra algo
        nome = str(arquivo).replace(" ", "\\ ")
        self.fica_por(d, r, f"ls -ld -- {nome}", "tem no .git o que o git não lê inteiro (link sem alvo, arquivo sem leitura ou reflog "
                                                 f"estragado): {nome}; confira com ls -ld -- {nome}\n")
        leitura = subprocess.run(["bash", "-c", f"ls -ld -- {nome}"], capture_output=True, text=True, timeout=30)
        self.assertIn(str(arquivo), leitura.stdout, leitura.stderr)

    def test_commit_so_no_reflog_fica(self):
        d = self.clone()
        sha = self.so_no_reflog(d)
        self.fica_com(d, self.limpar(), self.NO_REFLOG, self.MOTIVO)
        self.assertEqual(self.git("cat-file", "-t", sha, cwd=d), "commit")

    def test_reflog_de_commit_que_a_origin_tem_sai(self):  # desfeito aqui, mas enviado em outra branch, que a ref remota do clone não cobre
        d = self.clone()
        sha = self.so_no_reflog(d)
        self.git("push", "-q", "origin", f"{sha}:refs/heads/outra", cwd=d)
        self.git("update-ref", "-d", "refs/remotes/origin/outra", cwd=d)
        self.sai(d)

    def test_reflog_de_commit_que_so_o_head_mesclado_alcanca_sai(self):  # a branch saiu da origin; o clone voltou dois commits
        d = self.clone()
        self.commit(d, "docs: relato", relato="1\n")
        self.parecer_mesclado(d)
        self.git("reset", "-q", "--hard", "HEAD~2", cwd=d)
        self.assertNotEqual(self.git("rev-list", "--reflog", "--not", "--remotes", cwd=d), "")
        self.sai(d)

    # E900.672: o commit refeito antes do envio. O servidor tem `novo` e `vazio`, em dois commits; cada clone fez a versão dele e a largou por essa.
    def refeito(self, *versoes):
        clones = [self.clone(f"c{i}") for i in range(len(versoes))]
        self.git("switch", "-q", "melhoria/x")
        self.commit(self.proj, "feat: novo", novo="1\n2\n")
        self.commit(self.proj, "feat: vazio", vazio="")
        self.git("push", "-q", "origin", "melhoria/x")
        self.git("switch", "-q", "develop")
        for d, versao in zip(clones, versoes):
            versao(d)
            self.git("fetch", "-q", "origin", cwd=d)
            self.git("switch", "-q", "-C", "melhoria/x", "origin/melhoria/x", cwd=d)
            self.assertEqual(self.git("rev-list", "--all", "--not", "--remotes", cwd=d), "")
            self.assertNotEqual(self.git("rev-list", "--reflog", "--not", "--remotes", cwd=d), "")
        return clones

    def test_refeito_com_o_mesmo_conteudo_sai(self):  # outra mensagem e um commit no lugar de dois; e o commit vazio
        clones = self.refeito(lambda d: self.commit(d, "rascunho", novo="1\n2\n", vazio=""),
                              lambda d: self.git("commit", "-q", "--allow-empty", "-m", "nada", cwd=d))
        r = self.limpar()
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual([d.exists() for d in clones], [False, False], r.stderr)

    def test_refeito_que_deixou_conteudo_fora_do_servidor_fica(self):
        def executavel(d):
            (d / "novo").write_text("1\n2\n", encoding="utf-8")
            (d / "novo").chmod(0o755)
            self.commit(d, "rascunho", novo="1\n2\n")

        def so_na_raiz(d):  # commit sem pai
            self.git("switch", "-q", "--orphan", "solta", cwd=d)
            self.commit(d, "rascunho", trabalho="so aqui\n")
            self.git("switch", "-q", "--detach", cwd=d)
            self.git("branch", "-q", "-D", "solta", cwd=d)

        def so_no_merge(d):  # o arquivo entrou no próprio merge, sem commit que o traga
            self.git("switch", "-q", "--detach", "HEAD~1", cwd=d)
            self.git("merge", "-q", "--no-ff", "--no-commit", "melhoria/x", cwd=d)
            self.commit(d, "merge", trabalho="so aqui\n")

        casos = {
            "um arquivo a menos no servidor": lambda d: self.commit(d, "rascunho", novo="1\n2\n", trabalho="so aqui\n"),
            "uma linha a menos no servidor": lambda d: self.commit(d, "rascunho", novo="1\n2\n3\n"),
            "o mesmo conteúdo em outro caminho": lambda d: self.commit(d, "rascunho", outro="1\n2\n"),
            "arquivo vazio que o servidor não tem": lambda d: self.commit(d, "rascunho", outro=""),
            "arquivo apagado só aqui": lambda d: self.commit(d, "rascunho", a=None),
            "modo do arquivo": executavel, "commit sem pai": so_na_raiz, "arquivo que só o merge traz": so_no_merge,
        }
        clones = self.refeito(*casos.values())
        r = self.limpar()
        for caso, d in zip(casos, clones):
            with self.subTest(caso=caso):
                self.fica_com(d, r, self.NO_REFLOG, self.MOTIVO)

    def test_objeto_que_esta_copia_tem_e_o_servidor_nao_fica(self):  # existir no repositório daqui não é estar no servidor
        d = self.clone()
        sha = self.so_no_reflog(d)
        self.git("config", "uploadpack.allowAnySHA1InWant", "true", cwd=d)
        self.git("fetch", "-q", str(d), sha)
        self.assertEqual(self.git("cat-file", "-t", sha), "commit")
        self.fica_com(d, self.limpar(), self.NO_REFLOG, self.MOTIVO)

    def test_o_servidor_e_lido_uma_vez_para_todos_os_clones(self):
        clones = self.refeito(*[lambda d: self.commit(d, "rascunho", novo="1\n2\n")] * 2)
        self.embrulhar("git", 'case "$1" in diff-tree) echo lido >> "$ESTADO/servidor" ;; esac')
        r = self.limpar()
        self.assertEqual([d.exists() for d in clones], [False, False], r.stderr)
        self.assertEqual((self.estado / "servidor").read_text(), "lido\n")

    def test_sem_commit_so_no_reflog_o_servidor_nao_e_lido(self):
        d = self.clone()
        self.embrulhar("git", 'case "$1" in diff-tree) echo lido >> "$ESTADO/servidor" ;; esac')
        self.sai(d)
        self.assertFalse((self.estado / "servidor").exists())

    def test_conteudo_so_na_tag_arquivo_nao_prende_o_clone(self):  # a tag arquivo/* é da origin, apagada lá
        d = self.clone()
        self.commit(d, "arquivado", trabalho="arquivado\n")
        self.git("tag", "arquivo/t", cwd=d)
        self.git("reset", "-q", "--hard", "HEAD~1", cwd=d)
        self.sai(d)

    def embrulhar(self, programa, antes):  # o programa do PATH, precedido destas linhas de bash
        embrulho = self.tmp / "bin2"
        embrulho.mkdir()
        (embrulho / programa).write_text(f'#!/usr/bin/env bash\n{antes}\nPATH="${{PATH#*:}}" exec {programa} "$@"\n', encoding="utf-8")
        (embrulho / programa).chmod(0o755)
        self.env["PATH"] = f"{embrulho}{os.pathsep}{self.env['PATH']}"

    def test_varredura_do_git_que_falha_fica(self):
        d = self.clone()
        self.embrulhar("find", 'case " $* " in *" ! -readable "*) exit 1 ;; esac')
        self.fica_pelo_arquivo(d, self.limpar(), d / ".git")

    def test_varredura_do_reflog_que_falha_fica(self):
        d = self.clone()
        self.embrulhar("find", 'case "$1" in */.git/logs/) exit 1 ;; esac')
        self.fica_pelo_arquivo(d, self.limpar(), d / ".git" / "logs")

    def test_reflog_que_o_grep_nao_confere_fica(self):
        d = self.clone()
        shutil.rmtree(d / ".git" / "logs" / "refs")
        self.embrulhar("grep", 'case "$1" in -qavE) exit 2 ;; esac')
        self.fica_pelo_arquivo(d, self.limpar(), d / ".git" / "logs" / "HEAD")

    # O awk que compara o reflog com o servidor é o único com `($0 in v)`.
    def com_a_comparacao(self, antes):
        self.embrulhar("awk", f'case "$1" in *"(\\$0 in v)"*) {antes} ;; esac')

    def test_comparacao_com_o_servidor_que_falha_fica(self):
        d, = self.refeito(lambda d: self.commit(d, "rascunho", novo="1\n2\n"))
        self.com_a_comparacao("exit 1")
        self.fica_com(d, self.limpar(), self.NO_REFLOG, self.MOTIVO)

    def test_servidor_que_chega_vazio_a_comparacao_fica(self):
        d = self.clone()
        self.so_no_reflog(d)
        self.com_a_comparacao('set -- "$1" /dev/null "${@:3}"')
        self.fica_com(d, self.limpar(), self.NO_REFLOG, self.MOTIVO)

    def test_reflog_que_chega_vazio_a_comparacao_fica(self):
        d = self.clone()
        self.so_no_reflog(d)
        self.com_a_comparacao("exec < /dev/null")
        self.fica_com(d, self.limpar(), self.NO_REFLOG, self.MOTIVO)

    # A tela que recusa escrita, com o SIGPIPE ignorado: o aviso do 1.º clone derruba quem grava o log e o do 2.º, o do teste, falha no `echo`.
    def fica_sem_o_aviso(self, preparar):
        clones = [self.clone("c1"), self.clone("c2")]
        self.so_no_reflog(clones[0])
        preparar(clones[1])
        self.mesclado()
        with open("/dev/full", "w") as cheia:
            r = subprocess.run(["bash", str(ff.fechar_base.SCRIPT), "p1", "--ref", "melhoria/x", "--limpar"], cwd=self.proj, env=self.env,
                               stdout=subprocess.PIPE, stderr=cheia, text=True, timeout=60,
                               preexec_fn=lambda: signal.signal(signal.SIGPIPE, signal.SIG_IGN), restore_signals=False)
        self.assertEqual([d.is_dir() for d in clones], [True, True], r.stdout)

    def test_aviso_do_reflog_que_nao_se_escreve_nao_solta_o_clone(self):
        self.fica_sem_o_aviso(self.so_no_reflog)

    def test_aviso_da_pasta_que_nao_se_escreve_nao_solta_o_clone(self):
        self.fica_sem_o_aviso(self.pasta_em_outro_lugar)

    def test_aviso_do_arquivo_que_nao_se_escreve_nao_solta_o_clone(self):
        self.fica_sem_o_aviso(lambda d: self.estragar_reflog(d, lambda linha, sha: linha.replace(sha, "z" * 40)))

    def test_aviso_da_marca_que_nao_se_escreve_nao_solta_o_clone(self):
        self.fica_sem_o_aviso(lambda d: self.git("update-index", "--assume-unchanged", "a", cwd=d))

    # E900.718: o git pula calado a linha do reflog que não entende; só o HEAD guarda aqui o commit desfeito, na última linha.
    def estragar_reflog(self, d, estrago):
        sha = self.so_no_reflog(d)
        (d / ".git" / "logs" / "refs" / "heads" / "melhoria" / "x").unlink()
        reflog = d / ".git" / "logs" / "HEAD"
        *antes, linha, _ = reflog.read_text(encoding="utf-8").splitlines(keepends=True)
        self.assertIn(sha, linha)
        reflog.write_text("".join(antes) + estrago(linha, sha), encoding="utf-8")
        self.assertEqual(self.git("rev-list", "--reflog", "--not", "--remotes", cwd=d), "")
        return reflog

    def test_reflog_com_linha_estragada_fica(self):
        casos = {
            "sha que não é hexadecimal": lambda linha, sha: linha.replace(sha, "z" * 40),
            "sha cortado": lambda linha, sha: linha.replace(sha, sha[:39]),
            "autor sem o fim": lambda linha, sha: linha.replace(">", ""),
            "data zerada": lambda linha, sha: re.sub(r"> \d+ ", "> 0 ", linha),
            "última linha sem quebra": lambda linha, sha: linha.rstrip("\n"),
            "sha do tamanho de outro formato": lambda linha, sha: linha.replace(sha, sha + "0" * 24),
            "byte nulo no autor": lambda linha, sha: linha.replace(" <", "\0 <", 1),
        }
        clones = [self.clone(f"c{i}") for i in range(len(casos))]
        reflogs = [self.estragar_reflog(d, estrago) for d, estrago in zip(clones, casos.values())]
        r = self.limpar()
        for caso, d, reflog in zip(casos, clones, reflogs):
            with self.subTest(caso=caso):
                self.fica_pelo_arquivo(d, r, reflog)

    # E900.733: zeros da 1.ª marca à última; o que sobra parece uma linha boa, sem o commit desfeito.
    def zerar_reflog(self, d, inicio, fim):
        sha = self.so_no_reflog(d).encode()
        (d / ".git" / "logs" / "refs" / "heads" / "melhoria" / "x").unlink()
        reflog = d / ".git" / "logs" / "HEAD"
        texto = reflog.read_bytes()
        i, f = texto.index(inicio) + len(inicio), texto.rindex(fim)
        self.assertIn(sha, texto[i:f])
        self.assertNotIn(sha, texto[:i] + texto[f:])
        reflog.write_bytes(texto[:i] + b"\0" * (f - i) + texto[f:])
        self.assertEqual(self.git("rev-list", "--reflog", "--not", "--remotes", cwd=d), "")
        return reflog

    def test_reflog_com_bloco_de_zeros_fica(self):
        casos = {"do autor ao autor": (b" <", b"> "), "da mensagem à mensagem": (b"\t", b"\n")}
        clones = [self.clone(f"c{i}") for i in range(len(casos))]
        reflogs = [self.zerar_reflog(d, *marcas) for d, marcas in zip(clones, casos.values())]
        r = self.limpar()
        for caso, d, reflog in zip(casos, clones, reflogs):
            with self.subTest(caso=caso):
                self.fica_pelo_arquivo(d, r, reflog)

    def test_clone_de_repositorio_sha256_sem_nada_unico_sai(self):
        base = ff.fechar_base
        sem_manutencao = base.sem_manutencao
        with mock.patch.object(base, "sem_manutencao", lambda env: {**sem_manutencao(env), "GIT_DEFAULT_HASH": "sha256"}):
            self.setUp()  # o mesmo ambiente, refeito em sha256
        d = self.clone()
        self.assertEqual(self.git("rev-parse", "--show-object-format", cwd=d), "sha256")
        r = self.limpar()
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertFalse(d.exists())

    def test_reflog_que_cita_commit_ausente_fica(self):  # a linha tem forma boa: o git só avisa, com código 0
        d = self.clone()
        self.estragar_reflog(d, lambda linha, sha: linha.replace(sha, "1" * 40))
        self.fica_com(d, self.limpar(), self.NO_REFLOG, self.MOTIVO)

    def test_reflog_vazio_ou_ausente_nao_prende_o_clone(self):
        vazio, ausente = self.clone("c1"), self.clone("c2")
        (vazio / ".git" / "logs" / "HEAD").write_text("")
        shutil.rmtree(ausente / ".git" / "logs")
        r = self.limpar()
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual([vazio.exists(), ausente.exists()], [False, False], r.stderr)

    def test_link_sem_alvo_no_git_e_nomeado(self):
        d = self.clone()
        link = d / ".git" / "hooks" / "um gancho"
        link.parent.mkdir(exist_ok=True)
        link.symlink_to(self.tmp / "nao-existe")
        self.fica_pelo_arquivo(d, self.limpar(), link)

    def test_reflog_que_o_git_nao_le_fica(self):
        d = self.clone()
        self.git_que_falha("rev-list --reflog")
        self.fica_com(d, self.limpar(), self.NO_REFLOG, self.MOTIVO)

    def test_reflog_que_nao_abre_fica(self):  # o git o pula com código 0 e sem aviso
        d = self.clone()
        self.so_no_reflog(d)
        (d / ".git" / "logs" / "HEAD").unlink()
        (d / ".git" / "logs" / "HEAD").symlink_to(self.tmp / "nao-existe")
        (d / ".git" / "logs" / "refs" / "heads" / "melhoria" / "x").unlink()
        self.assertEqual(self.git("rev-list", "--reflog", "--not", "--remotes", cwd=d), "")
        self.fica_pelo_arquivo(d, self.limpar(), d / ".git" / "logs" / "HEAD")

    def test_pasta_de_trabalho_em_outro_lugar_fica(self):
        d = self.clone()
        self.pasta_em_outro_lugar(d)
        self.fica_com(d, self.limpar(), "rev-parse --show-toplevel", "tem a pasta de trabalho em outro lugar")
        self.assertTrue((d / "novo").is_file())

    def test_pasta_de_trabalho_que_o_git_nao_diz_fica(self):
        d = self.clone()
        self.git_que_falha("rev-parse --show-toplevel")
        self.fica_com(d, self.limpar(), "rev-parse --show-toplevel", "tem a pasta de trabalho em outro lugar, ou o git não a diz")

    def test_o_motivo_de_um_clone_nao_passa_ao_seguinte(self):
        desfeito, mudado = self.clone("c1"), self.clone("c2")
        self.so_no_reflog(desfeito)
        (mudado / "a").write_bytes(b"so aqui\n")
        r = self.limpar()
        self.fica_com(desfeito, r, self.NO_REFLOG, self.MOTIVO)
        self.fica(mudado, r)

    def test_faxina_dos_antigos_poupa_o_reflog_e_a_pasta_em_outro_lugar(self):  # o clone antigo sem nada disso segue saindo
        desfeito, fora, comum = (self.clone(nome, "develop") for nome in ("c1", "c2", "c3"))
        for d in (desfeito, fora, comum):
            self.git("switch", "-q", "-c", "melhoria/y", cwd=d)
        self.so_no_reflog(desfeito)
        self.pasta_em_outro_lugar(fora)
        for d in (desfeito, fora, comum):
            ff.envelhecer(d)
        r = self.limpar()
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual([d.is_dir() for d in (desfeito, fora, comum)], [True, True, False], r.stderr + r.stdout)


PREFIXO = "GIT_NO_LAZY_FETCH=1 git --no-pager --no-optional-locks -c core.fsmonitor= -C "
COMANDO = re.compile(r"(?:GIT_NO_LAZY_FETCH=1 )?git [^\n]*")


class Isca:
    """FECHAR-DEFEITOS-TRIADOS (v052 E900.295): o comando impresso é colado num terminal, fora do script, e não roda o programa que a config
    do clone nomeia. A isca só grava um sinal. Casos A1, A2, A4, A5, A6 e A8 do estudo da E900.294."""

    def isca(self, nome="isca", resto="cat"):  # `cat`: o paginador e o filtro repassam a entrada; o fsmonitor não lê o terminal
        programa = self.tmp / nome
        programa.write_text(f"#!/bin/sh\necho x >> '{self.tmp / 'sinal'}'\n{resto}\n", encoding="utf-8")
        programa.chmod(0o755)
        return str(programa)

    def colar(self, comando):  # como o dono cola: bash com terminal (sem ele o paginador não roda) e sem o git falso dos testes
        env = {k: v for k, v in self.env.items() if k not in ("PAGER", "GIT_PAGER")}
        env.update(PATH=os.environ["PATH"], TERM="dumb")
        mestre, escravo = pty.openpty()
        p = subprocess.Popen(["bash", "-c", comando], cwd=self.tmp, env=env, stdin=escravo, stdout=escravo, stderr=escravo,
                             start_new_session=True)
        os.close(escravo)
        saida, fim = b"", time.monotonic() + 60
        try:
            while time.monotonic() < fim:
                if select.select([mestre], [], [], 0.1)[0]:
                    try:
                        pedaco = os.read(mestre, 4096)
                    except OSError:  # o outro lado fechou
                        break
                    if not pedaco:
                        break
                    saida += pedaco
                elif p.poll() is not None:
                    break
        finally:
            if p.poll() is None:
                os.killpg(p.pid, signal.SIGKILL)
            p.wait(timeout=10)
            os.close(mestre)
        return saida.decode("utf-8", "replace")

    def impressos(self, r):  # os comandos de conferência da saída e o do aviso
        pendentes = [linha for linha in r.stdout.splitlines() if COMANDO.fullmatch(linha)]
        return pendentes + re.findall(r"confira com (.*)$", r.stderr, re.M)

    def sem_rodar(self, r, sub):  # cada comando impresso do subcomando `sub` é colado; tem de haver ao menos um
        comandos = [c for c in self.impressos(r) if f" {sub} " in c]
        self.assertTrue(comandos, r.stdout + r.stderr)
        saidas = []
        for comando in comandos:
            (self.tmp / "sinal").unlink(missing_ok=True)
            saidas.append(self.colar(comando))
            self.assertFalse((self.tmp / "sinal").exists(), f"a isca rodou: {comando}")
        return "".join(saidas)

    def config(self, d, *pares):
        for chave, valor in pares:
            self.git("config", chave, valor, cwd=d)

    def mexer(self, arquivo):  # só a data: o status relê o conteúdo (e roda o filtro) e regrava o índice (e roda o gancho)
        os.utime(arquivo, (1_000_000_000, 1_000_000_000))

    def sujo(self, d):  # arquivo novo: a cópia fica pendente com o status
        (d / "novo").write_text("x\n")
        return d

    def com_filtro(self, d, programa):  # o filtro na config e o atributo que o liga ao arquivo `a`
        self.config(d, ("filter.isca.clean", programa))
        (d / ".git" / "info").mkdir(exist_ok=True)
        (d / ".git" / "info" / "attributes").write_text("a filter=isca\n", encoding="utf-8")
        self.mexer(d / "a")


class ComandoSugeridoProtegido(Isca, unittest.TestCase):
    L = ff.LimparClones
    setUp = com_o_git_direto(L.setUp)
    tearDown, git, fechar, resumo, clone, mesclado, limpar = L.tearDown, L.git, L.fechar, L.resumo, L.clone, L.mesclado, L.limpar

    def pendente(self, *pastas):
        r = self.limpar()
        self.assertEqual(r.returncode, 3, r.stderr + r.stdout)
        for d in pastas:
            self.assertTrue(d.is_dir(), r.stderr)
        return r

    def um_por_comando(self, armar):  # o mesmo ataque nos clones que saem com o status, com o ls-files (e o aviso) e com o remote
        status, marca, outro = self.sujo(self.clone("c0")), self.clone("c1"), self.clone("c2")
        self.git("update-index", "--assume-unchanged", "a", cwd=marca)
        self.git("remote", "set-url", "origin", str(self.tmp / "outro.git"), cwd=outro)
        for d in (status, marca, outro):
            armar(d)
        r = self.pendente(status, marca, outro)
        for sub in ("status", "ls-files", "remote"):
            with self.subTest(sub=sub):
                self.sem_rodar(r, sub)
        return r

    def test_todo_comando_sai_com_o_mesmo_prefixo(self):
        comandos = self.impressos(self.um_por_comando(lambda d: None))
        self.assertEqual(len(comandos), 4, comandos)  # status, ls-files, remote e o do aviso
        self.assertEqual([c for c in comandos if not c.startswith(PREFIXO)], [])

    def test_a1_fsmonitor_nao_roda(self):
        programa = self.isca(resto="exit 1")
        self.um_por_comando(lambda d: self.config(d, ("core.fsmonitor", programa)))

    def test_a1_fsmonitor_por_include_nao_roda(self):
        extra = self.tmp / "extra"
        extra.write_text(f"[core]\n\tfsmonitor = {self.isca(resto='exit 1')}\n", encoding="utf-8")
        self.um_por_comando(lambda d: self.config(d, ("include.path", str(extra))))

    def test_a2_paginador_do_subcomando_nao_roda(self):
        programa = self.isca()
        self.um_por_comando(lambda d: self.config(d, ("pager.status", programa), ("pager.ls-files", programa), ("pager.remote", programa)))

    def test_a2_paginador_ligado_com_core_pager_nao_roda(self):
        programa = self.isca()
        self.um_por_comando(lambda d: self.config(d, ("core.pager", programa), ("pager.status", "true"), ("pager.ls-files", "true"),
                                                  ("pager.remote", "true")))

    def gancho(self, pasta):
        pasta.mkdir(parents=True, exist_ok=True)
        (pasta / "post-index-change").write_text(f"#!/bin/sh\n{self.isca()} </dev/null\n", encoding="utf-8")
        (pasta / "post-index-change").chmod(0o755)

    def test_a4_gancho_do_indice_nao_roda(self):
        no_git, por_config = self.sujo(self.clone("g0")), self.sujo(self.clone("g1"))
        self.gancho(no_git / ".git" / "hooks")
        self.gancho(self.tmp / "ganchos")
        self.config(por_config, ("core.hooksPath", str(self.tmp / "ganchos")))
        for d in (no_git, por_config):
            self.mexer(d / "a")
        self.sem_rodar(self.pendente(no_git, por_config), "status")

    def test_a5_filtro_da_config_do_clone_troca_o_status_pela_leitura_da_config(self):
        direto, por_include = self.sujo(self.clone("f0")), self.sujo(self.clone("f1"))
        programa = self.isca()
        for d in (direto, por_include):
            self.com_filtro(d, programa)
        extra = self.tmp / "filtro"
        extra.write_text(f'[filter "isca"]\n\tclean = {programa}\n', encoding="utf-8")
        self.git("config", "--unset", "filter.isca.clean", cwd=por_include)
        self.config(por_include, ("include.path", str(extra)))
        r = self.pendente(direto, por_include)
        for d in (direto, por_include):
            self.assertNotIn(f"-C {d} status", r.stdout)
            self.assertIn("# o status rodaria o filtro da config desta cópia; veja o filtro antes\n"
                          f"{PREFIXO}{d} config --show-origin --name-only --get-regexp '^filter[.]'\n", r.stdout)
        self.assertEqual(self.sem_rodar(r, "config").count("filter.isca.clean"), 2)

    def test_filtro_so_da_config_global_segue_com_o_status(self):  # o filtro do usuário não é da cópia
        with (self.tmp / "gitconfig").open("a", encoding="utf-8") as f:
            f.write('[filter "meu"]\n\tclean = cat\n')
        d = self.sujo(self.clone())
        r = self.pendente(d)
        self.assertIn(f"{PREFIXO}{d} status --short --branch --ignored --ignore-submodules=dirty\n", r.stdout)
        self.assertNotIn("config --show-origin", r.stdout)

    def test_a6_filtro_do_submodulo_nao_roda(self):
        d = self.clone()
        sub = d / "sub"
        self.git("init", "-q", str(sub), cwd=d)
        (sub / "a").write_text("1\n")
        self.git("add", "a", cwd=sub)
        self.git("commit", "-q", "-m", "sub", cwd=sub)
        self.git("add", "sub", cwd=d)  # o gitlink no índice: o status entra no repositório aninhado
        self.com_filtro(sub, self.isca())
        self.sem_rodar(self.pendente(d), "status")

    def test_a8_clone_parcial_nao_busca(self):
        d = self.sujo(self.clone())
        arvore = self.git("rev-parse", "HEAD^{tree}", cwd=d)
        (d / ".git" / "objects" / arvore[:2] / arvore[2:]).unlink()
        self.config(d, ("core.repositoryformatversion", "1"), ("extensions.partialclone", "origin"), ("remote.origin.promisor", "true"),
                    ("remote.origin.uploadpack", self.isca(resto="exit 1")))
        self.sem_rodar(self.pendente(d), "status")


class ComandoSugeridoSemMergeProtegido(Isca, unittest.TestCase):
    """O mesmo no fechamento sem merge (limpar_copias_sem_merge): a cópia que o `forge-copia limpar` recusa sai com o status sugerido."""
    S = ff.LimparSemMerge
    setUp_f, setUp = S.setUp_f, com_o_git_direto(S.setUp)
    tearDown, git, fechar, clone, limpar = S.tearDown, S.git, S.fechar, S.clone, S.limpar

    def pendente(self, d):
        r = self.limpar()
        self.assertEqual(r.returncode, 3, r.stderr + r.stdout)
        self.assertTrue(d.is_dir())
        return r

    def test_o_status_sai_protegido_e_o_paginador_e_o_fsmonitor_nao_rodam(self):
        d = self.sujo(self.clone())
        self.config(d, ("core.fsmonitor", self.isca(resto="exit 1")), ("pager.status", self.isca("pagina")))
        r = self.pendente(d)
        self.assertIn(f"{PREFIXO}{d} status --short --branch --ignored --ignore-submodules=dirty\n", r.stdout)
        self.sem_rodar(r, "status")

    def test_filtro_troca_o_status_pela_leitura_da_config(self):
        d = self.sujo(self.clone())
        self.com_filtro(d, self.isca())
        r = self.pendente(d)
        self.assertNotIn(f"-C {d} status", r.stdout)
        self.assertIn("filter.isca.clean", self.sem_rodar(r, "config"))


if __name__ == "__main__":
    unittest.main()
