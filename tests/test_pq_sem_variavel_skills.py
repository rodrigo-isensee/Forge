"""BRIEF-PQ-SEM-VARIAVEL-NEM-RC (v049 E1.1821), parte de texto: nenhuma linha de comando das skills de espera e envio
(skills/esperar-estado/*.md) manda variável de shell que o hook `conformidade` recusa.

Linha de comando: a cerca inteira sem linguagem ou de shell (formas lidas e limite: `_cercas`), a crase que ocupa a linha toda (a forma que a skill manda copiar) e a crase
com `$` e espaço (comando com variável no meio da frase). A crase sem espaço (`${TMPDIR:-/tmp}`) é trecho, não comando.
Os marcadores (`<envio>`, `<log>`, `<branch>`…) viram valores literais, como o agente faz, e cada linha roda pelo próprio
hook (`test_hooks.Fixture` e `test_hooks.rodar`), no clone do Forge e em projeto, com o papel `tech-lead`: a lista de
recusas é a do hook, sem cópia aqui. O diretório é lido inteiro (`glob`), sem lista fixa de arquivos."""
import concurrent.futures
import os
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
from test_hooks import Fixture, rodar  # noqa: E402

PASTA = Path(__file__).resolve().parent.parent / "skills" / "esperar-estado"
LOG = "/tmp/forge-tmp/envio.log"
AMBIENTES = {
    "forge": {"arquivos": {".claude-plugin/plugin.json": "{\"name\": \"forge\"}\n"}, "forge": False,
              "git": [{"branch": "melhoria/x"}]},
    "projeto": {"git": [{"branch": "feature/x"}]},
}
CRASE = re.compile(r"`([^`\n]+)`")
# A recusada, no meio da frase: só a regra da crase com `$` e espaço a acha (a linha toda acha a forma boa).
FORMA_RECUSADA = 'Lance `<envio> > $TMPDIR/envio.log 2>&1; echo "rc=$?" >> $TMPDIR/envio.log` em segundo plano.'


LINGUAS_DE_COMANDO = ("", "bash", "sh", "shell", "console", "zsh", "shell-session", "shellsession")


def _cercas(texto):
    """(inicio, fim, comando|None) de cada cerca, lida da abertura ao fechamento: o fechamento nunca vira abertura.

    Abre a linha de 3 ou mais crases ou til, com recuo e texto depois da marca (```text exemplo, ```bash {attr});
    fecha a linha só da mesma marca, com ao menos o mesmo tamanho. Lê como comando a cerca sem linguagem ou de
    shell (bash, sh, shell, console, zsh, shell-session, em qualquer caixa); json, text e as demais ficam de fora.
    Limite declarado: a linguagem é a 1ª palavra da info string; `{.bash}` e a cerca dentro de citação (`> `)
    ou de lista com recuo de 4 ou mais não são lidas."""
    cercas, aberta = [], None
    for m in re.finditer(r"(?m)^([ \t]*)(`{3,}|~{3,})[ \t]*([^\n]*)$", texto):
        marca, info = m.group(2), m.group(3).strip()
        if aberta is None:
            aberta = (m, marca, info)
        elif info == "" and marca[0] == aberta[1][0] and len(marca) >= len(aberta[1]):
            lingua = (aberta[2].split() or [""])[0].lower()
            corpo = texto[aberta[0].end() + 1:m.start()] if lingua in LINGUAS_DE_COMANDO else None
            cercas.append((aberta[0].start(), m.end(), corpo))
            aberta = None
    return cercas


def blocos(texto):
    return [corpo for _, _, corpo in _cercas(texto) if corpo is not None]


def sem_blocos(texto):
    for inicio, fim, corpo in reversed(_cercas(texto)):
        if corpo is not None:
            texto = texto[:inicio] + texto[fim:]
    return texto


def comandos(pasta):
    """(arquivo, comando) de cada linha de comando dos `.md` da pasta."""
    achados = []
    for arquivo in sorted(pasta.glob("*.md")):
        texto = arquivo.read_text(encoding="utf-8")
        achados += [(arquivo.name, bloco.strip()) for bloco in blocos(texto)]
        for linha in sem_blocos(texto).splitlines():
            for trecho in CRASE.findall(linha):
                if linha.strip() == f"`{trecho}`" or ("$" in trecho and " " in trecho.strip()):
                    achados.append((arquivo.name, trecho.strip()))
    return achados


def literal(comando, branch):
    trocas = {"<envio>": f"git push origin {branch}", "<log>": LOG, "<branch>": branch, "<n>": "123",
              "<pedido>": "v049", "<s>": "600"}
    for marcador, valor in trocas.items():
        comando = comando.replace(marcador, valor)
    return comando


def decidir(nome, ambiente, comando):
    """(código, stderr) do hook `conformidade` para o comando no ambiente, numa pasta temporária própria."""
    tmp = Path(tempfile.mkdtemp(prefix="forge-pq-var-")).resolve()
    try:
        entrada = {"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_use_id": "toolu_9",
                   "agent_type": "forge:tech-lead", "tool_input": {"command": comando}}
        dados = dict(ambiente, env={"HOME": "{tmp}/home"}, entrada=entrada, esperado={"codigo": 0})
        raiz, montada = Fixture(Path("conformidade") / f"pq-var-{nome}.json", dados).montar(tmp, os.getpid())
        r = rodar("conformidade", montada, raiz, None, {"HOME": str(tmp / "home")})
        return r.returncode, r.stderr.strip()
    finally:
        shutil.rmtree(tmp, True)


def recusas(pasta):
    """(arquivo, ambiente, comando, stderr) de cada linha de comando que o hook recusa, em algum ambiente."""
    casos = [(arquivo, nome, ambiente, literal(comando, ambiente["git"][0]["branch"]))
             for arquivo, comando in comandos(pasta) for nome, ambiente in AMBIENTES.items()]
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        resultados = list(pool.map(lambda c: decidir(c[1], c[2], c[3]), casos))
    return [(arquivo, nome, comando, erro) for (arquivo, nome, _, comando), (codigo, erro) in zip(casos, resultados)
            if codigo != 0]


class PqSemVariavelSkills(unittest.TestCase):
    def copia_com(self, texto):
        """A pasta da skill copiada, com um arquivo novo que traz `texto`."""
        tmp = Path(tempfile.mkdtemp(prefix="forge-pq-var-skill-")).resolve()
        self.addCleanup(shutil.rmtree, tmp, True)
        copia = tmp / "esperar-estado"
        shutil.copytree(PASTA, copia)
        (copia / "novo.md").write_text(f"# Novo\n\n{texto}\n", encoding="utf-8")
        return copia

    def test_a_nenhuma_linha_de_comando_da_skill_e_recusada_pelo_hook(self):
        achados = comandos(PASTA)
        self.assertGreaterEqual(len(achados), 6, achados)  # os 4 blocos e as 2 linhas de lançamento, no mínimo
        self.assertEqual(recusas(PASTA), [])

    def test_b_arquivo_novo_com_tmpdir_ao_lado_do_envio_reprova(self):
        achadas = recusas(self.copia_com(FORMA_RECUSADA))
        self.assertTrue(achadas)
        self.assertEqual({a[0] for a in achadas}, {"novo.md"}, achadas)
        self.assertIn("$TMPDIR", achadas[0][3])

    def test_d_cerca_sem_linguagem_ou_sh_com_tmpdir_reprova_e_json_nao(self):
        for marca in ("", "sh", "shell", "console"):
            with self.subTest(marca=marca):
                achadas = recusas(self.copia_com(f"```{marca}\n<envio> > $TMPDIR/x\n```"))
                self.assertEqual({a[0] for a in achadas}, {"novo.md"}, achadas)
        self.assertEqual(recusas(self.copia_com('```json\n{"a": "$TMPDIR/x"}\n```\n\nTexto.\n\n```\n<envio>\n```')), [])

    def test_c_forma_literal_com_rc_entre_aspas_segue_liberada(self):
        """A forma boa é a que a SKILL.md oferece (lida dela, não copiada aqui): log de caminho literal e o rc entre aspas."""
        boas = re.findall(r"(?m)^`(<envio> > <log> .*)`$", (PASTA / "SKILL.md").read_text(encoding="utf-8"))
        self.assertEqual(boas, ['<envio> > <log> 2>&1; echo "rc=$?" >> <log>'])
        copia = self.copia_com(f"`{boas[0]}`")
        self.assertEqual(recusas(copia), [])

    def test_e_cerca_aberta_com_texto_recuo_ou_4_crases_nao_vira_prosa_o_bash_seguinte(self):
        """Regressão de A1: o fechamento nunca vira abertura; o bash que vem depois segue lido (e acusado)."""
        for nome, antes in (("texto", "```text exemplo\nsaida\n```"), ("shell-session", "```shell-session\nsaida\n```"),
                            ("recuo", "  ```text\n  saida\n  ```"), ("4 crases", "````text\nsaida\n````"),
                            ("til", "~~~text\nsaida\n~~~"), ("duas seguidas", "```\nx\n```\n```\ny\n```")):
            with self.subTest(nome=nome):
                achadas = recusas(self.copia_com(antes + "\n\n```bash\n<envio> > $TMPDIR/x\n```"))
                self.assertEqual({a[0] for a in achadas}, {"novo.md"}, achadas)

    def test_f_formas_de_shell_com_espaco_atributo_caixa_ou_recuo_sao_lidas(self):
        for abertura in ("``` bash", "```bash {attr}", "```zsh", "```Bash", "  ```sh", "  ```", "~~~", "~~~bash", "````bash"):
            with self.subTest(abertura=abertura):
                fecha = abertura.strip()[:1] * 3 if abertura.strip()[:1] == "~" else "```"
                if abertura.strip().startswith("````"):
                    fecha = "````"
                achadas = recusas(self.copia_com(f"{abertura}\n<envio> > $TMPDIR/x\n{fecha}"))
                self.assertEqual({a[0] for a in achadas}, {"novo.md"}, achadas)
        self.assertEqual(recusas(self.copia_com('```text exemplo\n<envio> > $TMPDIR/x\n```')), [])

if __name__ == "__main__":
    unittest.main()
