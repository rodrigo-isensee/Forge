"""BP10-HIGIENE-SEGREDO, item 21 (v048 E14.835): o hook `aviso_segredo` no UserPromptSubmit só avisa o usuário
(`systemMessage`, código 0, com o tipo da chave e nunca o valor) quando a mensagem traz forma de chave conhecida; nunca
bloqueia, e o valor não fica em lugar nenhum (nem no erros.log do erro interno). O corpus próprio tem as formas que avisam e as que calam (hash de commit, sha256, uuid, prefixo curto, palavra
`token`). As chaves do corpus se montam na hora, por partes, para nenhuma forma de chave ficar no repositório.
O hook roda em subprocesso com ambiente limpo e Python `-I` (o lançador põe hooks/ no caminho, como o `python3 -s -E` do
hooks.json faz pelo diretório do script)."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
HOOKS = RAIZ / "hooks"
LANCADOR = "import runpy, sys; sys.path.insert(0, sys.argv[1]); runpy.run_path(sys.argv[2], run_name='__main__')"
CORPO = "Ab1" * 20  # 60 caracteres alfanuméricos, cortados no tamanho de cada forma

AVISA = {  # (mensagem, tipo esperado no aviso)
    "github": ("use " + "gh" + "p_" + CORPO[:36] + " no CI", "token do GitHub"),
    "github_pat": ("github" + "_pat_" + CORPO[:30], "token do GitHub"),
    "gitlab": ("gl" + "pat-" + CORPO[:20], "token do GitLab"),
    "aws": ("chave AK" + "IA" + "ABCDEFGHIJ234567 aqui", "chave de acesso da AWS"),
    "google": ("AI" + "za" + CORPO[:35], "chave de API do Google"),
    "slack": ("xo" + "xb-" + "1234567890-abc", "token do Slack"),
    "sk": ("export CHAVE=s" + "k-" + CORPO[:24], "chave de API (sk-)"),
    "sk_com_segmento": ("s" + "k-proj-" + CORPO[:24], "chave de API (sk-)"),
    "privada": ("-----BEGIN " + "RSA PRIVATE KEY-----\nMIIE...", "chave privada"),
}
CALA = {
    "hash_de_commit": "o commit f5c014d93ca8cad2915dd23519ca4afa7ed57804 trocou o token de lugar",
    "sha256": "Brief-sha256: 512164350809a9de04164674ffae4ac4409edb46c3b0bef14d94582e566472d8",
    "uuid": "sessão 60d6fe98-076c-4a78-b8e6-56ca4b3cfdff",
    "prefixo_curto": "o prefixo gh" + "p_ e o AK" + "IA no texto, sem chave",
    "github_curto": "gh" + "p_" + CORPO[:20],
    "sk_dentro_de_palavra": "a task-" + CORPO[:24] + " e o desk-" + CORPO[:24],
    "chave_publica": "-----BEGIN PUBLIC KEY-----",
    "prosa": "troque a senha e o token do serviço antes do deploy",
}


def modulo():
    sys.path.insert(0, str(HOOKS))
    try:
        import aviso_segredo
    finally:
        sys.path.remove(str(HOOKS))
    return aviso_segredo


class HookFalso:
    """O `Hook` do `_comum` no que o `principal` lê: evento, mensagem e projeto do Forge."""
    def __init__(self, prompt):
        self.dados = {"hook_event_name": "UserPromptSubmit", "prompt": prompt}

    def campo(self, nome):
        return self.dados.get(nome)

    def cwd(self):
        return "."

    def projeto(self, inicio, clone_do_forge=False):
        return inicio


class HookAvisoSegredo(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="forge-aviso-segredo-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.projeto = self.tmp / "proj"
        (self.projeto / ".git").mkdir(parents=True)
        (self.projeto / ".forge").mkdir()
        (self.projeto / ".forge" / "versao").write_text("0.0.0\n", encoding="utf-8")
        (self.tmp / "home").mkdir()

    def rodar(self, prompt, evento="UserPromptSubmit", cwd=None):
        entrada = {"hook_event_name": evento, "session_id": "s1", "cwd": str(cwd or self.projeto), "prompt": prompt}
        ambiente = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(self.tmp / "home"), "LANG": "C.UTF-8"}
        return subprocess.run([sys.executable, "-I", "-c", LANCADOR, str(HOOKS), str(HOOKS / "aviso_segredo.py")],
                              input=json.dumps(entrada), capture_output=True, text=True, env=ambiente,
                              cwd=cwd or self.projeto, timeout=60)

    def assertAvisa(self, r, tipo, valor):
        self.assertEqual((r.returncode, r.stderr), (0, ""))
        self.assertNotEqual(r.stdout, "", "a forma de chave na mensagem avisa")
        saida = json.loads(r.stdout)
        self.assertEqual(list(saida), ["systemMessage"], "só ao usuário, nunca decision nem additionalContext (ADR 0003)")
        self.assertTrue(saida["systemMessage"].startswith("Forge aviso_segredo: "))
        self.assertIn(tipo, saida["systemMessage"])
        self.assertNotIn(valor, saida["systemMessage"], "o valor da chave nunca volta no aviso")
        self.assertNotIn("\n", saida["systemMessage"])
        self.assertLessEqual(len(saida["systemMessage"]), 200)

    def assertCala(self, r):
        self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "", ""))
        self.assertFalse((self.projeto / ".forge" / "run" / "erros.log").exists(), "o silêncio não é erro interno")

    def test_chave_github_avisa_com_o_tipo_e_sem_o_valor(self):
        mensagem, tipo = AVISA["github"]
        self.assertAvisa(self.rodar(mensagem), tipo, mensagem.split()[1])

    def test_hash_de_commit_cala(self):
        self.assertCala(self.rodar(CALA["hash_de_commit"]))

    def test_outro_evento_cala(self):
        self.assertCala(self.rodar(AVISA["github"][0], evento="Stop"))

    def test_prompt_que_nao_e_texto_cala_sem_erro(self):
        self.assertCala(self.rodar(12345))

    def test_fora_de_projeto_do_forge_cala(self):
        fora = self.tmp / "fora"
        fora.mkdir()
        r = self.rodar(AVISA["github"][0], cwd=fora)
        self.assertEqual((r.returncode, r.stdout), (0, ""), r.stderr)

    def test_erro_interno_nao_grava_o_valor_no_erros_log(self):
        """O `executar` grava no erros.log o texto do erro: o erro da busca sobe só com o tipo, nunca com a mensagem."""
        m = modulo()
        mensagem, _ = AVISA["github"]

        def falha(texto):
            raise ValueError(texto)
        with mock.patch.object(m, "achados", falha), self.assertRaises(Exception) as erro:
            m.principal(HookFalso(mensagem))
        self.assertNotIn(mensagem.split()[1], str(erro.exception), "o valor da chave nunca vai ao erros.log")
        self.assertEqual(str(erro.exception), "achados: ValueError")
        self.assertTrue(erro.exception.__suppress_context__, "o traceback não traz o erro com o texto")

    def test_prompt_que_nao_e_texto_nao_busca(self):
        """Sem a guarda, o `achados` falharia com o número e o erro interno iria ao erros.log."""
        try:
            saida = modulo().principal(HookFalso(12345))
        except Exception as erro:  # noqa: BLE001 - o ramo de falha vira asserção, não erro do teste
            saida = erro
        self.assertIsNone(saida, "prompt que não é texto cala sem erro interno")

    def test_hooks_json_registra_no_userpromptsubmit(self):
        d = json.loads((HOOKS / "hooks.json").read_text(encoding="utf-8"))
        registros = [(evento, h["args"][-1].rsplit("/", 1)[-1], h["timeout"]) for evento, grupos in d["hooks"].items()
                     for g in grupos for h in g["hooks"] if h["args"][-1].endswith("/aviso_segredo.py")]
        self.assertEqual(registros, [("UserPromptSubmit", "aviso_segredo.py", 10)])

    def test_corpus_que_avisa(self):
        achados = modulo().achados
        for nome, (mensagem, tipo) in AVISA.items():
            with self.subTest(nome=nome):
                self.assertEqual(achados(mensagem), [tipo])

    def test_corpus_que_cala(self):
        achados = modulo().achados
        self.assertGreaterEqual(len(CALA), 8)
        for nome, mensagem in CALA.items():
            with self.subTest(nome=nome):
                self.assertEqual(achados(mensagem), [])

    def test_dois_tipos_saem_na_ordem_sem_repetir(self):
        texto = AVISA["aws"][0] + " " + AVISA["github"][0] + " " + AVISA["github_pat"][0]
        self.assertEqual(modulo().achados(texto), ["token do GitHub", "chave de acesso da AWS"])

    def test_chave_depois_do_teto_da_leitura_nao_e_lida(self):
        m = modulo()
        mensagem = AVISA["github"][0]
        self.assertEqual(m.achados("x" * (m.TETO_DA_LEITURA - 2) + " " + mensagem), [])
        self.assertEqual(m.achados("x" * (m.TETO_DA_LEITURA - len(mensagem) - 2) + " " + mensagem), ["token do GitHub"])

    def test_custo_no_teto_da_leitura_fica_abaixo_de_100_ms(self):
        """ADR 0003, Consequências: o hook termina em menos de 100 ms no caso comum. Mede o pior caso do corpus: a
        mensagem no teto, feita de quase-chaves (prefixos sem o tamanho), o melhor de 3."""
        m = modulo()
        quase = (" gh" + "p_abc AK" + "IAxyz s" + "k-ab xo" + "xb- AI" + "za1 " + "a1" * 20) * (m.TETO_DA_LEITURA // 60 + 1)
        medidas = []
        for _ in range(3):
            inicio = time.perf_counter()
            self.assertEqual(m.achados(quase), [])
            medidas.append(time.perf_counter() - inicio)
        self.assertLess(min(medidas), 0.1, f"custo do aviso_segredo no teto: {min(medidas) * 1000:.1f} ms")


if __name__ == "__main__":
    unittest.main()
