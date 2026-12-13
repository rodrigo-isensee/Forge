"""E1.1816 (v049, cartão AUTORIA-NUNCA-REGISTRA-NA-SESSAO-DO-FORGE): o parecer a publicar gravado pelo papel na própria cópia,
na sessão do Forge, tem o registro de autoria onde o `forge-check parecer publicar` lê (a pasta de controle da máquina).

A cópia que o Controlador entrega ao papel em `~/.forge-contrib/wt/<branch>-<papel>` é, muitas vezes, uma worktree de um clone
da área (`forge-copia worktree`, rodado dentro do clone): o `.git` dela é arquivo e o diretório comum é o `.git` do clone. O PR-3b
(`clone_liberado`) só aceitava o clone com o `.git` próprio, e a worktree dele ficava sem registro (M9.1 recusa sempre). O conserto
aceita a worktree cujo diretório comum é o `.git` de um clone liberado (filho direto da área, `.git` pasta, `origin` da sessão).

Os ataques seguem recusados: o papel na cópia de outro papel (PreToolUse), o registro que aponta para outro texto, o registro
gravado à mão (`autoria_a_mao`) e a worktree de um repositório fora da área. Tudo em temporário, como `test_autoria_clone`."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import remoto_sem_manutencao  # noqa: E402
from test_autoria_clone import ORIGEM, OUTRO, REL, AutoriaDeClone  # noqa: E402


class CopiaDoPapel(AutoriaDeClone):
    def area(self):
        return self.tmp / ".forge-contrib" / "wt"

    def worktree_do_clone(self, clone, nome):
        """A cópia como o `forge-copia worktree` a cria: worktree de `clone`, filha direta da área, no head do PR."""
        destino = self.area() / nome
        self.git(clone, "worktree", "add", "-q", "-b", f"b-{nome}", str(destino))
        self.assertTrue((destino / ".git").is_file())
        return destino


class AutoriaNaCopiaDoPapel(CopiaDoPapel):
    def test_worktree_de_clone_da_area_registra_e_publica(self):
        """Vermelho na base: o Write do `tech-lead` na própria cópia (worktree do clone da área, nome terminado no papel) grava o
        registro com a `raiz` real dela na pasta de controle, e o `publicar` dali passa. Quebra se a worktree de clone sair de
        `clone_liberado`."""
        copia = self.worktree_do_clone(self.repo, "item-tech-lead")
        arq = self.gravar(copia)
        self.hook(arq, cwd=copia)
        regs = self.registros()
        self.assertEqual([(r.get("raiz"), r.get("caminho"), r.get("papel")) for r in regs],
                         [(str(copia.resolve()), REL, "tech-lead")], regs)
        rc, saida = self.publicar(copia, arq)
        self.assertEqual(rc, 0, saida)
        self.assertIn("parecer publicado: parecer-review aprovado", saida)

    def test_clone_proprio_do_papel_segue_registrando(self):
        """Controle (passa na base): o clone com `.git` próprio e nome terminado no papel registra como antes."""
        copia = self.clone_de(self.area() / "item2-tech-lead")
        self.hook(self.gravar(copia), cwd=copia)
        self.assertEqual([r.get("raiz") for r in self.registros()], [str(copia.resolve())])

    def test_worktree_de_clone_com_outro_origin_nao_grava(self):
        """O clone da área com `origin` diferente do da sessão não libera a worktree dele. Quebra se a origem da worktree não
        for conferida."""
        alheio = self.criar(self.area() / "alheio", OUTRO)
        copia = self.worktree_do_clone(alheio, "item3-tech-lead")
        self.hook(self.gravar(copia), cwd=copia)
        self.assertEqual(self.gravados_em_algum_lugar(), [])

    def test_worktree_de_clone_aninhado_nao_grava(self):
        """O clone fora da área como filho direto (`wt/a/sub`) não libera a worktree dele, mesmo posta em `wt/`. Quebra se o
        clone de origem não precisar ser filho direto da área."""
        aninhado = self.criar(self.area() / "a" / "sub", ORIGEM)
        copia = self.worktree_do_clone(aninhado, "item4-tech-lead")
        self.hook(self.gravar(copia), cwd=copia)
        self.assertEqual(self.gravados_em_algum_lugar(), [])

    def test_worktree_de_clone_fora_da_area_nao_grava(self):
        """O clone de origem fora da área (o N4 do PR-3b) segue sem registro para a worktree posta em `wt/`."""
        fora = self.criar(self.tmp / "fora", ORIGEM)
        copia = self.worktree_do_clone(fora, "item5-tech-lead")
        self.hook(self.gravar(copia), cwd=copia)
        self.assertEqual(self.gravados_em_algum_lugar(), [])


    def test_worktree_de_repositorio_nu_sob_a_area_nao_grava(self):
        """O comum que fica sob um filho da área sem ser o `.git` pasta dele (o repositório nu `wt/x/nu.git`, com o `origin` da
        sessão) não libera a worktree posta em `wt/`. Quebra se o `diretorio_comum(comum.parent) != comum` sair."""
        (self.area() / "x").mkdir()
        nu = self.area() / "x" / "nu.git"
        self.git(self.tmp, "clone", "-q", "--bare", str(self.repo), str(nu))
        remoto_sem_manutencao(nu)
        self.git(nu, "remote", "set-url", "origin", ORIGEM)
        copia = self.worktree_do_clone(nu, "item9-tech-lead")
        self.hook(self.gravar(copia), cwd=copia)
        self.assertEqual(self.gravados_em_algum_lugar(), [])

    def test_worktree_do_clone_posta_fora_da_area_nao_grava(self):
        """A worktree do clone legítimo posta fora da área (`<casa>/fora-tech-lead`) não registra. Quebra se o
        `real.parent != area` sair de `clone_liberado` (o clone de origem na área não basta)."""
        destino = self.tmp / "fora-tech-lead"
        self.git(self.repo, "worktree", "add", "-q", "-b", "b-fora", str(destino))
        self.hook(self.gravar(destino), cwd=destino)
        self.assertEqual(self.gravados_em_algum_lugar(), [])

    def test_worktree_do_clone_sob_a_casa_fora_da_area_nao_grava(self):
        """E1.1820: a worktree do clone legítimo posta em `~/.forge-contrib/<n>` (fora de `wt/`, mas onde a pasta de controle
        existe) não registra. Fora da casa, a falta da pasta de controle esconde a guarda; aqui, só o `real.parent != area` de
        `clone_liberado` a recusa (o 3B-M1 grava em `self.controle`)."""
        destino = self.area().parent / "fora-tech-lead"
        self.git(self.repo, "worktree", "add", "-q", "-b", "b-casa", str(destino))
        self.assertTrue(self.controle.is_dir(), "a pasta de controle pronta: sem ela o teste não distingue a guarda")
        self.hook(self.gravar(destino), cwd=destino)
        self.assertEqual(self.gravados_em_algum_lugar(), [])

    def test_copia_com_git_forjado_nao_grava_nem_erra(self):
        """A cópia em `wt/` com o `.git` arquivo que não aponta para worktree válida (sem diretório comum) não registra e o hook
        não tropeça (nenhuma linha de erro no `erros.log`). Quebra se o `comum is None` sair de `clone_liberado`."""
        copia = self.area() / "item8-tech-lead"
        copia.mkdir(parents=True)
        (copia / ".git").write_text(f"gitdir: {self.tmp / 'nada'}\n", encoding="utf-8")
        self.hook(self.gravar(copia), cwd=copia)
        self.assertEqual(self.gravados_em_algum_lugar(), [])
        erros = [linha for p in self.tmp.rglob("erros.log") for linha in p.read_text(encoding="utf-8").splitlines()]
        self.assertEqual([linha for linha in erros if "Aviso:" not in linha], [])  # o aviso de prazo sob carga não conta


class AtaquesSeguemRecusados(CopiaDoPapel):
    def test_papel_na_copia_de_outro_papel_barrado(self):
        """Ataque 1: o `tech-lead` grava o parecer na cópia do `qa-engineer` (worktree do clone da área): o PreToolUse recusa."""
        alheia = self.worktree_do_clone(self.repo, "item-qa-engineer")
        r = self.chamar("Write", {"file_path": str(alheia / REL), "content": "x\n"}, alheia, evento="PreToolUse")
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("cópia de outro agente", r.stderr)

    def test_registro_de_outro_texto_recusa(self):
        """Ataque 2: o registro é do texto gravado pelo Write; o texto trocado depois (sem Write) não publica (M9.1)."""
        copia = self.worktree_do_clone(self.repo, "item6-tech-lead")
        arq = self.gravar(copia)
        self.hook(arq, cwd=copia)
        arq.write_text(arq.read_text(encoding="utf-8") + "\nlinha trocada\n", encoding="utf-8")
        rc, saida = self.publicar(copia, arq)
        self.assertEqual(rc, 1, saida)
        self.assertIn("autoria: sem registro", saida)
        self.assertEqual(self.postou(), [])

    def test_registro_a_mao_segue_barrado(self):
        """Ataque 3: o Write e o Bash no registro da pasta de controle, a partir da worktree, seguem barrados (M9.2)."""
        copia = self.worktree_do_clone(self.repo, "item7-tech-lead")
        registro = self.controle / "autoria.jsonl"
        for ferramenta, entrada in (("Write", {"file_path": str(registro), "content": "{}\n"}),
                                    ("Bash", {"command": f"echo x >> {registro}"})):
            with self.subTest(forma=ferramenta):
                r = self.chamar(ferramenta, entrada, copia, evento="PreToolUse")
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertRegex(r.stderr, "M9.2|R-CONFORMIDADE")
        self.assertEqual(self.gravados_em_algum_lugar(), [])


if __name__ == "__main__":
    unittest.main()
