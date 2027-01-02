"""bin/forge-copia: o limpar e o varrer soltam a cópia cuja pasta de dependências veio do modelo conferido, e seguram qualquer outra
(COPIA-LIMPA-DEPS, v052 E900.2058, corte C9 do COPIA-LEVE-DISCO; decisão D1 do dono). Projeto de mentira em pasta temporária, com HOME
e XDG_STATE_HOME próprios, gh falso e origin local (sem rede, R-CUSTO); a pasta nasce do `pelo_novo` de verdade, com o `cp` sem reflink."""
import json
import os
import sys
import unittest
import warnings
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_forge_copia_deps as deps  # noqa: E402  (pelo módulo: a classe importada pelo nome rodaria aqui de novo)
import test_forge_copia_varrer  # noqa: E402

COBRE = ("bin/forge-copia",)
MOD = deps.MOD
NM = "node_modules"
CHAVE, OUTRA = "a" * 64, "b" * 64
PRESA = "mudança ou arquivo novo (ou ignorado)"


def escrever(p, texto="trabalho\n"):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(texto)


class BaseDeps(test_forge_copia_varrer.BaseVarrer):
    def setUp(self):
        super().setUp()
        cp = self.home.parent / "falsos" / "cp"
        cp.write_text(deps.CP_FALSO)
        cp.chmod(0o755)
        self.env["CP_LOG"] = str(self.fora / "cp.log")
        (self.origem / "web").mkdir()
        (self.origem / "web" / "lido").write_text("a\n")
        self.git(self.origem, "add", "web")
        self.git(self.origem, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "c")
        self.git(self.origem, "update-ref", "refs/remotes/origin/develop", "HEAD")
        self.casa = self.pasta
        self.selar()

    def selar(self):
        """O modelo da CHAVE e a âncora dele, como o `deps --selar` os deixa."""
        self.modelo = self.casa / "deps" / CHAVE / NM
        escrever(self.modelo / "pacote" / "index.js", "modelo\n")
        escrever(self.modelo / "pacote" / NM / "dentro" / "index.js", "aninhado\n")
        escrever(self.modelo / ".package-lock.json", "{}\n")
        (self.modelo / ".bin").mkdir()
        (self.modelo / ".bin" / "pacote").symlink_to("../pacote/index.js")
        self.ancora = Path(self.env["XDG_STATE_HOME"]) / "forge" / "deps" / deps.id_da_casa(self.casa) / f"{CHAVE}.manifesto"
        escrever(self.ancora, json.dumps(MOD.manifesto(str(self.modelo))))

    def do_modelo(self, d, sub=""):
        """Põe em `d` a pasta de dependências do modelo, pelo mesmo caminho do --instalar, e a devolve."""
        with mock.patch.dict(os.environ, self.env), warnings.catch_warnings():
            warnings.simplefilter("ignore", ResourceWarning)  # o pelo_novo deixa a âncora para o coletor fechar
            self.assertIsNone(MOD.pelo_novo(str(d), str(d / sub), NM, str(self.modelo), str(self.ancora)))
        self.assertEqual((d / sub / NM / ".forge-deps").read_text(), CHAVE)
        return d / sub / NM

    def com_deps(self, nome, sub=""):
        d = self.novo(nome)
        return d, self.do_modelo(d, sub)

    def sai(self, d):
        r = self.copia("limpar", str(d))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(d.exists())

    def segura(self, d, *motivos):
        """O limpar e o varrer --seco seguram a cópia, e cada um diz os `motivos`."""
        r = self.copia("limpar", str(d))
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        linha = self.varrer()[d.name]
        self.assertTrue(linha.startswith("fica "), linha)
        for motivo in motivos:
            self.assertIn(motivo, r.stderr)
            self.assertIn(motivo, linha)
        self.assertTrue((d / ".git").exists())


class Solta(BaseDeps):
    def test_limpar_solta_a_copia_com_as_dependencias_do_modelo(self):
        for sub in ("", "web"):
            with self.subTest(sub=sub):
                self.sai(self.com_deps(f"c{sub}", sub)[0])
        self.assertTrue((self.modelo / "pacote" / "index.js").is_file(), "o modelo nunca sai com a cópia")
        self.assertTrue(self.ancora.is_file())

    def test_varrer_diz_que_sairia_e_o_apagar_tira(self):
        d, _ = self.com_deps("c1")
        linha = self.varrer()["c1"]
        self.assertTrue(linha.startswith("sairia "), linha)
        r = self.copia("varrer", "--apagar")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(d.exists(), r.stdout)

    def test_a_worktree_tambem_sai(self):
        d = self.wt / "w1"
        self.assertEqual(self.copia("worktree", str(d), "--branch", "melhoria/w").returncode, 0)
        self.do_modelo(self.envelhecer(d))
        self.sai(d)

    def test_num_projeto_a_ancora_e_a_da_casa_dele(self):
        escrever(self.origem / ".forge" / "config.json", "{}\n")
        self.casa = self.origem / ".forge"
        self.selar()
        self.wt = self.casa / "wt"
        self.sai(self.com_deps("c1")[0])

    def test_os_dois_caches_de_ferramenta_nao_seguram(self):
        d, nm = self.com_deps("c1")
        for arq in (".vite/deps/pacote.js", ".vite/vitest/x/results.json", ".cache/ferramenta/a.json"):
            escrever(nm / arq)
        self.sai(d)


class Registra(BaseDeps):
    """v052 E900.2084: a cópia que sai com a pasta do modelo deixa a linha `dependencias` no limpeza.jsonl, antes de apagar: a D1 do dono
    reabre se ele mostrar cópia apagada com arquivo fora da âncora."""
    no_processo, lixo = test_forge_copia_varrer.Apagar.no_processo, test_forge_copia_varrer.Apagar.lixo

    def setUp(self):
        super().setUp()
        self.registro = Path(self.env["XDG_STATE_HOME"]) / "forge" / "limpeza.jsonl"

    def linhas(self):
        """As linhas do registro; sem ele, nenhuma: a falta é a falha que o teste procura, não um erro dele."""
        return [json.loads(lin) for lin in self.registro.read_text().splitlines()] if self.registro.is_file() else []

    def head(self, d):
        return self.git(d, "rev-parse", "HEAD").stdout.strip()

    def esperada(self, d, *nomes, fora=None):
        return {"motivo": "dependencias", "caminho": str(d), "head": self.head(d), "chave": CHAVE,
                "fora": len(nomes) if fora is None else fora, "nomes": list(nomes)}

    def conferir(self, *esperadas):
        self.assertEqual([{k: v for k, v in lin.items() if k != "quando"} for lin in self.linhas()], list(esperadas))

    def worktree(self, nome):
        d = self.wt / nome
        self.assertEqual(self.copia("worktree", str(d), "--branch", f"melhoria/{nome}").returncode, 0)
        self.do_modelo(self.envelhecer(d))
        return d

    def test_limpar_grava_a_linha_no_clone_e_na_worktree(self):
        esperadas = []
        for d in (self.com_deps("c1")[0], self.worktree("w1")):
            escrever(d / NM / ".vite" / "deps" / "a.js")
            escrever(d / NM / ".cache" / "f" / "b.json")
            (d / NM / ".cache" / "vazia").mkdir()  # a pasta não conta: só arquivo
            esperadas.append(self.esperada(d, f"{NM}/.cache/f/b.json", f"{NM}/.vite/deps/a.js"))
            self.sai(d)
        self.conferir(*esperadas)

    def test_varrer_simples_grava_a_linha_e_o_seco_nao(self):
        d, _ = self.com_deps("c1", "web")
        w = self.worktree("w1")
        esperadas = [self.esperada(d), self.esperada(w)]  # sem arquivo fora da âncora, a linha diz zero
        self.varrer()
        self.assertEqual(self.copia("limpar", str(d), "--seco").returncode, 0)
        self.assertFalse(self.registro.exists(), "o ensaio não grava")
        r = self.copia("varrer", "--apagar")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(d.exists() or w.exists(), r.stdout)
        self.conferir(*esperadas)

    def test_enviadas_grava_as_duas_linhas(self):
        (self.home.parent / "falsos" / "gh").write_text(test_forge_copia_varrer.GH_ENVIADAS)
        self.env["GH_ABERTOS"] = str(self.fora / "abertos")
        (self.fora / "abertos").write_text("")
        d, nm = self.com_deps("c1")
        escrever(nm / ".cache" / "f" / "a")
        deps_dela, head = self.esperada(d, f"{NM}/.cache/f/a"), self.head(d)
        r = self.copia("varrer", "--enviadas", "--apagar")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(d.exists(), r.stdout)
        self.conferir(deps_dela, {"motivo": "enviadas", "caminho": str(d), "head": head})

    def test_entregues_grava_a_linha_ao_lado_das_dela(self):
        entregues = test_forge_copia_varrer.Entregues
        for n in ("SANDBOX_RUNTIME", "GH_TOKEN", "GITHUB_TOKEN"):
            self.env.pop(n, None)
        self.remoto, self.principal = self.home.parent / "remoto.git", self.home.parent / "principal"
        self.git(self.home.parent, "clone", "-q", "--bare", str(self.origem), str(self.remoto))
        test_forge_copia_varrer.remoto_sem_manutencao(self.remoto)
        self.git(self.home.parent, "clone", "-q", str(self.remoto), str(self.principal))
        d = entregues.nova(self, "c1")
        self.do_modelo(d)
        entregues.na_fila(self, entregues.linha(self, d))
        deps_dela, head = self.esperada(d), self.head(d)
        r = entregues.copia(self, "varrer", "--apagar", "--entregues", cwd=self.principal)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(d.exists(), r.stdout)
        dela = {"motivo": "entregue", "caminho": str(d), "head": head, "relido": head}
        self.conferir(deps_dela, {**dela, "desfecho": "tentativa"}, {**dela, "desfecho": "apagada"})

    def test_sem_gravar_a_linha_a_copia_fica(self):
        c, w = self.com_deps("c1")[0], self.worktree("w1")
        self.registro.mkdir(parents=True)  # o registro que não se abre para escrever
        for d in (c, w):
            r = self.copia("limpar", str(d))
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertIn("não gravei o limpeza.jsonl (registro das dependências do modelo", r.stderr)
            self.assertIn(f"voltou ao nome {d.name!r}", r.stderr)
        r = self.copia("varrer", "--apagar")
        self.assertEqual(r.stdout.count("não gravei o limpeza.jsonl (registro das dependências do modelo"), 2, r.stdout)
        for d in (c, w):
            self.assertTrue((d / ".git").exists() and (d / NM / "pacote" / "index.js").is_file())
        self.assertEqual(self.lixo(), [])

    def test_sem_a_pasta_do_modelo_nada_muda(self):
        """Nem linha nova, nem recusa com o registro que não abre."""
        self.registro.mkdir(parents=True)
        self.sai(self.novo("c1"))
        d = self.novo("c2")
        self.assertIn("apagada 'c2': ", self.copia("varrer", "--apagar").stdout)
        self.assertFalse(d.exists())
        self.assertEqual(list(self.registro.iterdir()), [])

    def test_a_copia_que_fica_no_lixo_nao_ganha_linha(self):
        """O processo que entra depois da troca de nome segura a cópia conferida: a linha não pode dizer que ela saiu."""
        d, _ = self.com_deps("c1")
        rc, saida, _ = self.no_processo(em_uso=lambda onde: "em uso pelo pid 1" if "/.lixo/" in onde else None)
        self.assertEqual(rc, 0, saida)
        self.assertIn("fica 'c1': em uso pelo pid 1", saida)
        self.assertTrue((d / ".git").is_dir())
        self.assertFalse(self.registro.exists())

    def test_nome_estranho_e_muitos_arquivos_cabem_numa_linha(self):
        d, nm = self.com_deps("c1")
        cache = nm / ".cache" / "f"
        cache.mkdir(parents=True)
        for nome in (b"a\n{\"motivo\": \"falso\"}", b"b\xff\x1b[2J", b"c\xe2\x80\xa8", b"d" * 250, *(b"e%d" % i for i in range(40))):
            with open(os.path.join(os.fsencode(cache), nome), "w"):
                pass
        prefixo = f"{NM}/.cache/f/"
        esperada = self.esperada(d, f'{prefixo}a\n{{"motivo": "falso"}}', f"{prefixo}b\udcff\x1b[2J", f"{prefixo}c\u2028",
                                 (prefixo + "d" * 250)[:200], f"{prefixo}e0", fora=44)
        self.sai(d)
        self.conferir(esperada)  # sem o registro, falha aqui
        self.assertEqual(self.registro.read_bytes().count(b"\n"), 1)
        self.assertTrue(self.registro.read_bytes().isascii())

    def test_so_vale_a_ultima_conferencia(self):
        d, _ = self.com_deps("c1")
        with mock.patch.dict(os.environ, self.env), mock.patch.object(MOD, "casa_das_deps", return_value=[str(self.casa)]):
            self.assertEqual(MOD.sem_as_do_modelo(str(d), [f"!! {NM}/.forge-deps"]), ([], ""))
            self.assertEqual(MOD.DEPS_SOLTAS.get(str(d)), {"chave": CHAVE, "fora": 0, "nomes": []})
            self.assertEqual(MOD.sem_as_do_modelo(str(d), [""]), ([""], ""))
        self.assertNotIn(str(d), MOD.DEPS_SOLTAS)


class Segura(BaseDeps):
    """Cada ataque segura a cópia, no limpar e no varrer, e o motivo diz o arquivo."""

    def ataques(self, casos, geral=PRESA):
        for i, (nome, (ataque, *motivos)) in enumerate(casos.items()):
            with self.subTest(nome=nome):
                d, nm = self.com_deps(f"c{i}")
                ataque(nm)
                self.segura(d, geral, *motivos)
        r = self.copia("varrer", "--apagar")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len([d for d in self.wt.iterdir() if d.name != ".lixo"]), len(casos), r.stdout)

    def test_arquivo_a_mais_mudado_ou_a_menos(self):
        def mesmo_tamanho(nm):
            (nm / "pacote" / "index.js").write_text("MODELO\n")

        def outro_tamanho(nm):
            arq = nm / "pacote" / "index.js"
            antes = arq.stat().st_mtime_ns
            arq.write_text("modelo e trabalho\n")
            os.utime(arq, ns=(antes, antes))

        self.ataques({
            "a mais": (lambda nm: escrever(nm / "pacote" / "nota.txt"), "'node_modules/pacote/nota.txt' a mais"),
            "a mais na raiz": (lambda nm: escrever(nm / "nota.txt"), "'node_modules/nota.txt' a mais"),
            "pasta a mais": (lambda nm: (nm / "vazia").mkdir(), "'node_modules/vazia' a mais"),
            "mesmo tamanho, outro mtime": (mesmo_tamanho, "'node_modules/pacote/index.js' mudou"),
            "outro tamanho, mesmo mtime": (outro_tamanho, "'node_modules/pacote/index.js' mudou"),
            "a menos": (lambda nm: (nm / "pacote" / "index.js").unlink(), "'node_modules/pacote/index.js' falta"),
        })

    def test_link_dentro_ou_no_lugar_da_pasta(self):
        alvo = self.fora / "alvo"
        escrever(alvo / "trabalho.txt")

        def troca(nm, para):
            nm.unlink() if nm.is_symlink() or nm.is_file() else nm.rename(self.fora / f"tirada-{len(list(self.fora.iterdir()))}")
            nm.symlink_to(para)

        self.ataques({
            "a mais": (lambda nm: (nm / "atalho").symlink_to(alvo), "'node_modules/atalho' a mais"),
            "outro alvo": (lambda nm: troca(nm / ".bin" / "pacote", alvo), "'node_modules/.bin/pacote' mudou"),
            "no lugar de um arquivo": (lambda nm: troca(nm / "pacote" / "index.js", alvo / "trabalho.txt"), "'node_modules/pacote/index.js' mudou"),
            "no lugar de uma subpasta": (lambda nm: troca(nm / "pacote", alvo), "'node_modules/pacote' mudou"),
            "no lugar da pasta": (lambda nm: troca(nm, alvo),),
            "no lugar da marca": (lambda nm: troca(nm / ".forge-deps", alvo / "trabalho.txt"), ".forge-deps"),
        })
        self.assertEqual((alvo / "trabalho.txt").read_text(), "trabalho\n")

    def test_marca_forjada(self):
        escrever(self.ancora.parent.parent / "fora.manifesto", self.ancora.read_text())
        self.ataques({
            "chave sem âncora": (lambda nm: (nm / ".forge-deps").write_text(OUTRA), f"{OUTRA}.manifesto"),
            "caminho no lugar da chave": (lambda nm: (nm / ".forge-deps").write_text("../fora"), "a marca .forge-deps não é uma chave"),
            "trabalho depois da chave": (lambda nm: (nm / ".forge-deps").write_text(f"{CHAVE}\ntrabalho\n"), ".forge-deps"),
            "sem a marca": (lambda nm: (nm / ".forge-deps").unlink(),),
        })

    def test_ancora_ausente_ou_ilegivel(self):
        d, _ = self.com_deps("c1")
        certa = self.ancora.read_text()
        for texto in ("", "{", "null", "3", "[]", "[3]", "[[]]", '{"a": 1}', "[" * 200000, certa[:-1], "\0"):
            with self.subTest(texto=texto[:9]):
                self.ancora.write_text(texto)
                self.segura(d, PRESA, NM)
        self.ancora.unlink()
        self.segura(d, PRESA, f"{CHAVE}.manifesto")
        (self.fora / "ancora").write_text(certa)
        self.ancora.symlink_to(self.fora / "ancora")
        self.segura(d, PRESA, f"{CHAVE}.manifesto")
        self.ancora.unlink()
        self.ancora.write_text(certa)
        self.sai(d)  # só a âncora a segurava

    def test_trabalho_escondido_nos_caches(self):
        """O que nenhuma ferramenta escreve assim: solto na raiz do cache, link, ou o cache que não é pasta, ou fora da raiz da pasta."""
        self.ataques({
            "solto no .cache": (lambda nm: escrever(nm / ".cache" / "nota.txt"), "'node_modules/.cache/nota.txt' a mais"),
            "solto no .vite": (lambda nm: escrever(nm / ".vite" / "nota.txt"), "'node_modules/.vite/nota.txt' a mais"),
            "cache que é arquivo": (lambda nm: escrever(nm / ".cache"), "'node_modules/.cache' a mais"),
            "cache que é link": (lambda nm: (nm / ".cache").symlink_to(self.fora), "'node_modules/.cache' a mais"),
            "link no cache": (lambda nm: (escrever(nm / ".cache" / "f" / "a"), (nm / ".cache" / "f" / "b").symlink_to(self.fora)),
                              "'node_modules/.cache/f/b' a mais"),
            "cache de um pacote": (lambda nm: escrever(nm / "pacote" / ".cache" / "f" / "a"), "'node_modules/pacote/.cache' a mais"),
            "nome parecido": (lambda nm: escrever(nm / ".cache2" / "f" / "a"), "'node_modules/.cache2' a mais"),
        })

    def test_repositorio_dentro_do_cache_segura(self):
        self.ataques({"repo": (lambda nm: self.git(self.fora, "init", "-q", str(nm / ".cache" / "ferramenta" / "repo")),
                               "node_modules/.cache/ferramenta/repo")}, geral="repositório aninhado")

    def test_mais_de_uma_pasta_e_pasta_aninhada(self):
        def copiar(nm, para):
            escrever(para / "trabalho.js")
            (para / ".forge-deps").write_text(CHAVE)

        self.ataques({
            "outra sem marca": (lambda nm: escrever(nm.parent / "web" / NM / "x.js"), "web/node_modules/x.js"),
            "outra com marca forjada": (lambda nm: copiar(nm, nm.parent / "web" / NM), "web/node_modules/"),
            "as duas do modelo": (lambda nm: self.do_modelo(nm.parent, "web"), "web/node_modules/"),
            "aninhada com marca": (lambda nm: copiar(nm, nm / NM), "'node_modules/node_modules' a mais"),
            "aninhada num pacote": (lambda nm: escrever(nm / "pacote" / NM / "meu" / "x.js"), "'node_modules/pacote/node_modules/meu' a mais"),
        })

    def test_pasta_do_modelo_mais_fundo_que_o_instalar_poe_segura(self):
        d = self.novo("c1")
        (d / "web" / "fundo").mkdir()
        self.do_modelo(d, "web/fundo")
        self.segura(d, PRESA)

    def test_pasta_com_outro_nome_segura(self):
        d = self.novo("c1")
        (self.do_modelo(d)).rename(d / "dados")
        with (d / ".git" / "info" / "exclude").open("a") as f:
            f.write("/dados\n")
        self.segura(d, f"{PRESA}; ela fica")  # sem pasta do modelo, o motivo é o de sempre: não aponta arquivo nenhum

    def test_a_pasta_que_o_git_nao_ignora_segura(self):
        d, _ = self.com_deps("c1")
        (d / ".git" / "info" / "exclude").write_text("")
        self.segura(d, PRESA)

    def test_outro_trabalho_ao_lado_segura_e_e_dito(self):
        def ignorado(nm, nome=".env"):
            with (nm.parent / ".git" / "info" / "exclude").open("a") as f:
                f.write(f"/{nome}\n")
            escrever(nm.parent / nome)

        self.ataques({"novo": (lambda nm: escrever(nm.parent / "novo.txt"), "'novo.txt'"),
                      "mudado": (lambda nm: escrever(nm.parent / "web" / "lido"), "'web/lido'"),
                      "ignorado": (ignorado, "'.env'"),
                      "nome que começa igual": (lambda nm: ignorado(nm, "node_modules2/a.txt"), "'node_modules2/a.txt'")})

    def test_stack_invalida_ou_sem_modelo_nao_derruba_a_conferencia(self):
        d, _ = self.com_deps("c1")
        entradas = [f"!! {NM}/.forge-deps"]
        sem_modelo = {"detecta": ["a.lock"], "comandos": [["a"]]}  # como o stacks() a devolve: válida, e nunca vazia
        with mock.patch.dict(os.environ, self.env), mock.patch.object(MOD, "casa_das_deps", return_value=[str(self.casa)]):
            for nome, spec in (("invalida", None), ("sem-modelo", sem_modelo)):
                pares = [(nome, spec), ("boa", {**sem_modelo, "modelo": {"pasta": NM}})]
                with self.subTest(stack=nome), mock.patch.object(MOD, "stacks", return_value=pares):
                    try:
                        achado = MOD.sem_as_do_modelo(str(d), entradas)
                    except (TypeError, KeyError) as e:  # a queda é a falha que o teste procura, não um erro dele
                        achado = f"derrubou: {e!r}"
                    self.assertEqual(achado, ([], ""))
            with mock.patch.object(MOD, "stacks", side_effect=AssertionError("sem marca, nem lê as stacks")):
                self.assertEqual(MOD.sem_as_do_modelo(str(d), ["?? a.txt"]), (["?? a.txt"], ""))

    def test_falha_de_leitura_segura(self):
        """A subpasta que não abre nunca passa por vazia, nem dentro do cache; e a conferência não lê conteúdo nenhum (D1: só o stat)."""
        d, nm = self.com_deps("c1")
        escrever(nm / ".cache" / "ferramenta" / "a.json")
        entradas = [f"!! {NM}/{n}" for n in (".forge-deps", "pacote/index.js")]
        real = os.listdir
        with mock.patch.dict(os.environ, self.env), mock.patch.object(MOD, "casa_das_deps", return_value=[str(self.casa)]), \
                mock.patch.object(MOD, "resumo", side_effect=AssertionError("leu o conteúdo")):
            self.assertEqual(MOD.sem_as_do_modelo(str(d), entradas), ([], ""))
            for negada in ("pacote", "ferramenta"):
                def negar(onde, negada=negada):
                    if isinstance(onde, int) and os.readlink(f"/proc/self/fd/{onde}").endswith(f"/{negada}"):
                        raise PermissionError(13, "Permission denied", negada)
                    return real(onde)

                with self.subTest(negada=negada), mock.patch.object(os, "listdir", negar):
                    sobra, dito = MOD.sem_as_do_modelo(str(d), entradas)
                    self.assertEqual(sobra, entradas)
                    self.assertIn(f"{negada!r}", dito)


if __name__ == "__main__":
    unittest.main()
