"""Marca de patch sem guarda (`patch_sem_guarda` em `bin/forge_versoes.py`, V1.1b a V1.1e, PR-1b1 do pedido v049).

A tag `vX.Y.Z` só conta como "sem guarda" com a marca leve `refs/tags/sem-guarda/vX.Y.Z` de nome idêntico e no mesmo sha40,
lidas de um único `ls-remote`. Remotos nus locais (`FORGE_PERMITE_LOCAL=1`), `HOME` e `XDG_STATE_HOME` temporários, sem rede;
as saídas que o git real não produz (ref repetida, sha curto, `^{}` de uma só ponta) vêm de um `rodar_git` fingido."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import remoto_sem_manutencao, sem_git_herdado  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
SHA_A = "a" * 40
SHA_B = "b" * 40


class Base(unittest.TestCase):
    def setUp(self):
        sys.path.insert(0, str(RAIZ / "bin"))
        self.addCleanup(sys.path.remove, str(RAIZ / "bin"))
        import forge_versoes
        self.fv = forge_versoes
        self.tmp = Path(tempfile.mkdtemp(prefix="marca-sem-guarda-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        (self.tmp / "home").mkdir()
        limpo = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "FORGE_", "XDG_"))}
        limpo.update(HOME=str(self.tmp / "home"), XDG_STATE_HOME=str(self.tmp / "estado"), FORGE_PERMITE_LOCAL="1")
        ambiente = mock.patch.dict(os.environ, limpo, clear=True)
        ambiente.start()
        self.addCleanup(ambiente.stop)

    def fingir(self, saida, codigo=0):
        """`rodar_git` fingido que devolve `saida` e conta as chamadas."""
        chamadas = []

        def falso(args, limite=self.fv.LIMITE_CONSULTA):
            chamadas.append(args)
            return codigo, saida
        trava = mock.patch.object(self.fv, "rodar_git", side_effect=falso)
        trava.start()
        self.addCleanup(trava.stop)
        return chamadas


class Remoto(Base):
    """Remoto nu com três commits; cada teste põe as refs que quer com `update-ref` ou `tag -a`."""

    def setUp(self):
        super().setUp()
        self.env = sem_git_herdado(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_AUTHOR_NAME="t",
                                   GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
        trabalho = self.tmp / "trabalho"
        self.git("init", "-q", "-b", "develop", str(trabalho))
        self.commits = []
        for n in range(3):
            self.git("-C", str(trabalho), "commit", "-q", "--allow-empty", "-m", f"c{n}")
            self.commits.append(self.git("-C", str(trabalho), "rev-parse", "HEAD"))
        self.url = str(self.tmp / "origem.git")
        self.git("clone", "-q", "--bare", str(trabalho), self.url)
        remoto_sem_manutencao(self.url)

    def git(self, *args):
        r = subprocess.run(["git", *args], env=self.env, capture_output=True, text=True, timeout=60)
        if r.returncode:
            raise AssertionError(f"git {' '.join(args)}: {r.stderr}")
        return r.stdout.strip()

    def refs(self, **pares):
        """`v0_50_1=0` vira `refs/tags/v0.50.1` no commit 0; `m_v0_50_1=0` vira a marca `refs/tags/sem-guarda/v0.50.1`."""
        for chave, alvo in pares.items():
            marca = chave.startswith("m_")
            nome = chave.removeprefix("m_").replace("_", ".")
            ref = ("refs/tags/sem-guarda/" if marca else "refs/tags/") + nome
            self.git("-C", self.url, "update-ref", ref, alvo if isinstance(alvo, str) else self.commits[alvo])

    def ref(self, ref, alvo):
        self.git("-C", self.url, "update-ref", ref, alvo if isinstance(alvo, str) else self.commits[alvo])

    def sem_guarda(self, atual):
        return self.fv.patch_sem_guarda(self.url, atual)

    def test_a_todas_marcadas_no_mesmo_sha(self):
        self.refs(v0_50_0=0, v0_50_1=1, m_v0_50_1=1, v0_50_2=2, m_v0_50_2=2)
        self.assertEqual(self.sem_guarda("0.50.0"), (True, None))

    def test_b_uma_tag_do_intervalo_sem_marca(self):
        self.refs(v0_50_0=0, v0_50_1=1, v0_50_2=2, m_v0_50_2=2)
        self.assertEqual(self.sem_guarda("0.50.0"), (False, None))

    def test_b_a_ultima_sem_marca(self):
        """V1.1d (b): marca só na atual e na do meio, a `ultima` sem: o intervalo fecha na `ultima`."""
        self.refs(v0_50_0=0, m_v0_50_0=0, v0_50_1=1, m_v0_50_1=1, v0_50_2=2)
        self.assertEqual(self.sem_guarda("0.50.0"), (False, None))

    def test_c_tag_fora_do_intervalo_sem_marca_nao_conta(self):
        """A tag na própria versão atual (e abaixo) fica fora de (atual, ultima]: não precisa de marca."""
        self.refs(v0_49_9=0, v0_50_0=0, v0_50_1=1, m_v0_50_1=1)
        self.assertEqual(self.sem_guarda("0.50.0"), (True, None))

    def test_c_marca_fora_do_intervalo_nao_cobre_o_intervalo(self):
        self.refs(v0_50_0=0, m_v0_50_0=0, v0_50_1=1, m_v0_49_0=1)
        self.assertEqual(self.sem_guarda("0.50.0"), (False, None))

    def test_intervalo_vazio_nao_e_sem_guarda(self):
        self.refs(v0_50_0=0, m_v0_50_0=0)
        self.assertEqual(self.sem_guarda("0.50.0"), (False, None))
        self.assertEqual(self.sem_guarda("0.51.0"), (False, None))

    def test_remoto_sem_tag(self):
        self.assertEqual(self.sem_guarda("0.50.0"), (False, None))

    def test_d_marca_em_outro_sha(self):
        self.refs(v0_50_0=0, v0_50_1=1, m_v0_50_1=2)
        self.assertEqual(self.sem_guarda("0.50.0"), (False, None))

    def test_e_tag_anotada_com_marca_no_commit(self):
        self.refs(v0_50_0=0, m_v0_50_1=1)
        self.git("-C", self.url, "tag", "-a", "-m", "anotada", "v0.50.1", self.commits[1])
        self.assertEqual(self.sem_guarda("0.50.0"), (False, None))

    def test_e_tag_anotada_com_marca_no_objeto_tag(self):
        """V1.1c: a marca leve no sha do objeto tag tem o mesmo sha da linha da tag, mas a tag é anotada: falha fechada."""
        self.refs(v0_50_0=0)
        self.git("-C", self.url, "tag", "-a", "-m", "anotada", "v0.50.1", self.commits[1])
        objeto = self.git("-C", self.url, "rev-parse", "refs/tags/v0.50.1")
        self.ref("refs/tags/sem-guarda/v0.50.1", objeto)
        self.assertEqual(self.sem_guarda("0.50.0"), (False, None))

    def test_f_marca_de_nome_fora_do_fullmatch(self):
        for marca in ("v00.50.1", "v0.50", "v0.50.1-rc1", "V0.50.1", "v0.50.10", "v0.50.1.1"):
            with self.subTest(marca):
                for linha in self.git("-C", self.url, "for-each-ref", "--format=%(refname)", "refs/tags/").splitlines():
                    self.git("-C", self.url, "update-ref", "-d", linha)
                self.refs(v0_50_0=0, v0_50_1=1)
                self.ref(f"refs/tags/sem-guarda/{marca}", 1)
                self.assertEqual(self.sem_guarda("0.50.0"), (False, None))

    def test_f_tag_com_zero_a_esquerda_e_marca_identica(self):
        """`v0.50.01` é a 0.50.1 para `ultima_versao`, mas o nome não passa no `fullmatch` estrito: nem com a marca idêntica."""
        self.refs(v0_50_0=0)
        self.ref("refs/tags/v0.50.01", 1)
        self.ref("refs/tags/sem-guarda/v0.50.01", 1)
        self.assertEqual(self.sem_guarda("0.50.0"), (False, None))

    def test_f_ref_aninhada_nao_e_marca(self):
        """V1.1b: o `*` do `ls-remote` casa pela cauda; `refs/tags/x/refs/tags/sem-guarda/v0.50.1` não é a marca."""
        self.refs(v0_50_0=0, v0_50_1=1)
        self.ref("refs/tags/x/refs/tags/sem-guarda/v0.50.1", 1)
        self.assertEqual(self.sem_guarda("0.50.0"), (False, None))

    def test_b_versao_repetida_entre_as_tags(self):
        self.refs(v0_50_0=0, v0_50_1=1, m_v0_50_1=1)
        self.ref("refs/tags/v0.50.01", 2)
        self.assertEqual(self.sem_guarda("0.50.0"), (False, None))

    def test_b_versao_repetida_entre_as_marcas(self):
        self.refs(v0_50_0=0, v0_50_1=1, m_v0_50_1=1)
        self.ref("refs/tags/sem-guarda/v0.50.01", 1)
        self.assertEqual(self.sem_guarda("0.50.0"), (False, None))

    def test_versao_repetida_fora_do_intervalo_nao_conta(self):
        self.refs(v0_50_0=0, v0_50_1=1, m_v0_50_1=1)
        self.ref("refs/tags/v0.49.01", 0)
        self.ref("refs/tags/v0.49.1", 0)
        self.assertEqual(self.sem_guarda("0.50.0"), (True, None))

    def test_g_marca_sem_a_tag_v(self):
        """A marca da 0.50.2 sem a tag `v0.50.2`: a `ultima` vem só das tags `v` (0.50.1), que fica sem marca."""
        self.refs(v0_50_0=0, v0_50_1=1, m_v0_50_2=2)
        self.assertEqual(self.sem_guarda("0.50.0"), (False, None))

    def test_h_um_unico_ls_remote(self):
        self.refs(v0_50_0=0, v0_50_1=1, m_v0_50_1=1)
        original = self.fv.rodar_git
        chamadas = []

        def contar(args, limite=self.fv.LIMITE_CONSULTA):
            chamadas.append(args)
            return original(args, limite)
        with mock.patch.object(self.fv, "rodar_git", side_effect=contar):
            self.assertEqual(self.sem_guarda("0.50.0"), (True, None))
        self.assertEqual(len(chamadas), 1, chamadas)
        self.assertEqual(chamadas[0][:3], ["ls-remote", "--tags", "--"])

    def test_i_ultima_versao_nao_muda_e_ignora_as_marcas(self):
        """V1.1e: a marca `sem-guarda/v9.9.9` não entra na `ultima`; `ultima_versao` dá o mesmo com e sem as marcas."""
        self.refs(v0_50_0=0, v0_50_2=2)
        antes = self.fv.ultima_versao(self.url)
        self.refs(m_v9_9_9=2, m_v0_50_2=2)
        self.assertEqual(antes, ("0.50.2", None))
        self.assertEqual(self.fv.ultima_versao(self.url), ("0.50.2", None))

    def test_j_falha_do_ls_remote(self):
        sem, erro = self.fv.patch_sem_guarda(str(self.tmp / "nao-existe.git"), "0.50.0")
        self.assertFalse(sem)
        self.assertTrue(erro)


class SaidaFingida(Base):
    """Formas da saída do `ls-remote` que o git real não monta, para cada ponta da comparação."""
    URL = "/remoto/fingido.git"

    def test_i_mesma_ultima_de_ultima_versao_para_a_mesma_saida(self):
        saida = (f"{SHA_A}\trefs/tags/v0.50.0\n{SHA_B}\trefs/tags/v0.50.2\n{SHA_B}\trefs/tags/sem-guarda/v0.50.2\n"
                 f"{SHA_B}\trefs/tags/sem-guarda/v9.9.9\n{SHA_A}\trefs/tags/x/refs/tags/v9.9.8")
        self.fingir(saida)
        self.assertEqual(self.fv.ultima_versao(self.URL), ("0.50.2", None))
        self.assertEqual(self.fv.patch_sem_guarda(self.URL, "0.50.0"), (True, None))

    def test_d_ultima_esperada_diferente_da_saida(self):
        """V1.1d (c): quem já gravou uma `ultima` a passa; se a desta saída for outra, maior ou menor, a marca não a prova."""
        self.fingir(f"{SHA_B}\trefs/tags/v0.50.2\n{SHA_B}\trefs/tags/sem-guarda/v0.50.2")
        for esperada, sem in (("0.50.2", True), (None, True), ("0.50.3", False), ("0.50.1", False), ("", False)):
            with self.subTest(esperada):
                self.assertEqual(self.fv.patch_sem_guarda(self.URL, "0.50.0", ultima_esperada=esperada), (sem, None))

    def test_tag_sem_v_nao_conta(self):
        """`refs/tags/0.50.1` não é versão publicada (`ultima_versao` a ignora): nem repete a `v0.50.1` nem pede marca."""
        self.fingir(f"{SHA_B}\trefs/tags/v0.50.1\n{SHA_B}\trefs/tags/sem-guarda/v0.50.1\n{SHA_A}\trefs/tags/0.50.1")
        self.assertEqual(self.fv.patch_sem_guarda(self.URL, "0.50.0"), (True, None))

    def test_ref_repetida(self):
        self.fingir(f"{SHA_B}\trefs/tags/v0.50.1\n{SHA_B}\trefs/tags/sem-guarda/v0.50.1\n{SHA_B}\trefs/tags/sem-guarda/v0.50.1")
        self.assertEqual(self.fv.patch_sem_guarda(self.URL, "0.50.0"), (False, None))

    def test_sha_que_nao_e_sha40(self):
        self.fingir("abc\trefs/tags/v0.50.1\nabc\trefs/tags/sem-guarda/v0.50.1")
        self.assertEqual(self.fv.patch_sem_guarda(self.URL, "0.50.0"), (False, None))

    def test_marca_de_nome_diferente_no_mesmo_sha(self):
        """`v0.50.1` com só a marca `sem-guarda/v0.50.10` no mesmo sha: o nome tem de ser idêntico."""
        self.fingir(f"{SHA_B}\trefs/tags/v0.50.1\n{SHA_B}\trefs/tags/sem-guarda/v0.50.10")
        self.assertEqual(self.fv.patch_sem_guarda(self.URL, "0.50.0"), (False, None))

    def test_tag_com_zero_a_esquerda_no_meio(self):
        """`v0.50.01`: o `match` aceitaria o começo `v0.50.0`; só o `fullmatch` recusa."""
        self.fingir(f"{SHA_B}\trefs/tags/v0.50.01\n{SHA_B}\trefs/tags/sem-guarda/v0.50.01")
        self.assertEqual(self.fv.patch_sem_guarda(self.URL, "0.50.0"), (False, None))

    def test_so_a_tag_v_anotada(self):
        self.fingir(f"{SHA_B}\trefs/tags/v0.50.1\n{SHA_A}\trefs/tags/v0.50.1^{{}}\n{SHA_B}\trefs/tags/sem-guarda/v0.50.1")
        self.assertEqual(self.fv.patch_sem_guarda(self.URL, "0.50.0"), (False, None))

    def test_so_a_marca_anotada(self):
        self.fingir(f"{SHA_B}\trefs/tags/v0.50.1\n{SHA_B}\trefs/tags/sem-guarda/v0.50.1\n{SHA_A}\trefs/tags/sem-guarda/v0.50.1^{{}}")
        self.assertEqual(self.fv.patch_sem_guarda(self.URL, "0.50.0"), (False, None))

    def test_marca_com_separador_de_linha_unicode_nao_conta(self):
        """Segurança A1: o git aceita U+2028 e U+0085 na ref; cortada ali, `sem-guarda/v0.50.1<U+2028>x` viraria a marca."""
        for separador in ("\u2028", "\x85"):
            with self.subTest(hex(ord(separador))):
                self.fingir(f"{SHA_B}\trefs/tags/v0.50.1\n{SHA_B}\trefs/tags/sem-guarda/v0.50.1{separador}x")
                self.assertEqual(self.fv.patch_sem_guarda(self.URL, "0.50.0"), (False, None))

    def test_tag_com_separador_de_linha_unicode_nao_e_a_ultima(self):
        self.fingir(f"{SHA_A}\trefs/tags/v0.50.1\n{SHA_B}\trefs/tags/v9.9.9\u2028x")
        self.assertEqual(self.fv.ultima_versao(self.URL), ("0.50.1", None))

    def test_digito_fora_do_ascii_nao_e_versao(self):
        """Segurança A2: `\\d` casa U+0661; `v0.5<U+0661>.0` viraria a `ultima` 0.51.0, que não existe como tag."""
        self.fingir(f"{SHA_B}\trefs/tags/v0.50.1\n{SHA_B}\trefs/tags/sem-guarda/v0.50.1\n{SHA_A}\trefs/tags/v0.5\u0661.0")
        self.assertEqual(self.fv.ultima_versao(self.URL), ("0.50.1", None))
        self.assertEqual(self.fv.patch_sem_guarda(self.URL, "0.50.0"), (True, None))
        self.assertIsNone(self.fv.versao_de("0.5\u0661.0"))

    def test_numero_longo_demais_nao_lanca_excecao(self):
        """Segurança A2: o `int()` de 4300+ dígitos levanta ValueError; com o teto de dígitos a tag só não conta."""
        self.fingir(f"{SHA_B}\trefs/tags/v0.50.1\n{SHA_B}\trefs/tags/sem-guarda/v0.50.1\n{SHA_A}\trefs/tags/v{'1' * 5000}.0.0")
        self.assertEqual(self.fv.patch_sem_guarda(self.URL, "0.50.0"), (True, None))
        self.assertEqual(self.fv.ultima_versao(self.URL), ("0.50.1", None))
        self.assertIsNone(self.fv.versao_de("1234567890.0.0"))
        self.assertEqual(self.fv.versao_de("v123456789.0.0"), (123456789, 0, 0))

    def test_j_endereco_invalido_nao_consulta(self):
        chamadas = self.fingir(f"{SHA_B}\trefs/tags/v0.50.1\n{SHA_B}\trefs/tags/sem-guarda/v0.50.1")
        for url in ("http://exemplo.invalido/forge", "-u", "", None, "https://x/ y"):
            with self.subTest(url):
                sem, erro = self.fv.patch_sem_guarda(url, "0.50.0")
                self.assertFalse(sem)
                self.assertTrue(erro)
        self.assertEqual(chamadas, [])

    def test_j_versao_atual_ilegivel(self):
        chamadas = self.fingir(f"{SHA_B}\trefs/tags/v0.50.1\n{SHA_B}\trefs/tags/sem-guarda/v0.50.1")
        for atual in ("", "0.50", "x", None):
            with self.subTest(atual):
                sem, erro = self.fv.patch_sem_guarda(self.URL, atual)
                self.assertFalse(sem)
                self.assertTrue(erro)
        self.assertEqual(chamadas, [])

    def test_j_falha_e_saida_ilegivel_sem_excecao(self):
        casos = {"falha": (1, f"{SHA_B}\trefs/tags/v0.50.1\n{SHA_B}\trefs/tags/sem-guarda/v0.50.1"),
                 "tempo esgotado": (None, ""), "vazia": (0, ""), "lixo": (0, "\x00\n\t\t\nsem tab\n^{}")}
        for nome, (codigo, saida) in casos.items():
            with self.subTest(nome):
                with mock.patch.object(self.fv, "rodar_git", return_value=(codigo, saida)):
                    sem, erro = self.fv.patch_sem_guarda(self.URL, "0.50.0")
                self.assertFalse(sem)
                self.assertEqual(bool(erro), codigo != 0, erro)


if __name__ == "__main__":
    unittest.main()
