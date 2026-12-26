"""LIMPAR-CLONE-NAO-LISTADO (v0478 E132.6): o --limpar do forge-fechar apaga o clone sem trabalho cujo HEAD é ancestral do head mesclado
(E128.2) e o que tem commit fora das refs remotas velhas dele, mas que as pontas lidas agora da origin alcançam (a tag local de um commit da
main, com a origin/main do clone velha); a leitura da origin é desta cópia, só por leitura. O campo `clone=` sai sempre (`nenhum` sem clone).

Reaproveita o ambiente de `test_forge_fechar.LimparClones` (HOME temporário, git e gh falsos de `test_fechar.Fechar`).
"""
import os
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_forge_fechar as ff  # noqa: E402  (o módulo, não a classe: a classe seria coletada de novo aqui)

# ls-remote das pontas que falha (rede fora): o commit fora das refs do clone não se prova na origem
LS_REMOTE_FALHA = '''#!/usr/bin/env bash
if [ "$#" = 3 ] && [ "$1 $2 $3" = "ls-remote origin refs/*" ]; then echo "HTTP 502" >&2; exit 1; fi
exec "$GIT_DE_BAIXO" "$@"
'''


class LimparCloneNaoListado(unittest.TestCase):
    L = ff.LimparClones
    setUp, tearDown, git, fechar, resumo, clone, mesclado, limpar, fica = L.setUp, L.tearDown, L.git, L.fechar, L.resumo, L.clone, L.mesclado, L.limpar, L.fica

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
        self.assertIn(f"git -C {d} remote -v", r.stdout)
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
        self.assertIn(f"# confira a marca no índice, que o git status não mostra; só apague depois de decidir\ngit -C {pasta} ls-files -v\n", r.stdout)
        self.assertNotIn(f"git -C {pasta} status", r.stdout)
        self.assertIn(f"que o git status não mostra) ou o índice não se lê; confira com git -C {pasta} ls-files -v\n", r.stderr)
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
        self.assertNotIn(f"git -C {mudado} ls-files", r.stdout + r.stderr)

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


if __name__ == "__main__":
    unittest.main()
