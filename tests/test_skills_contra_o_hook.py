"""v052 E900.1764: o que uma skill ou um agente manda um papel gravar, o hook `conformidade` deixa esse papel gravar.

Ordem clara, na mesma frase: o papel (em skills/, o citado antes do verbo; em agents/, o dono do arquivo, sem outro papel
na frase), o verbo de gravação e o caminho entre crases logo depois dele ou de `em`. Quem decide é
`conformidade.escrita_barrada`, sem cópia da regra aqui. Todo outro caminho em frase que fala de gravar sai em `não
conferido` (stderr), nunca como aprovado. Limite: a frase sem palavra de gravação ou partida em duas linhas não é lida."""
import re
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "hooks"))
import conformidade  # noqa: E402

COBRE = ("hooks/conformidade.json",)
AGENTES, SKILLS =("agents/*.md", "stacks/*/agents/*.md"), ("skills/**/*.md", "stacks/*/skills/**/*.md")
FALA_DE_GRAVAR = re.compile(r"(?i)\b(?:(?:escrev|grav|registr|edit|commit|descrev|acrescent|salv|entreg)\w*"
                            r"|cri(?:a|e|ar|em)|parecer|defeito|retrospectiva)\b")
CAMINHO = re.compile(r"`((?:~/|\.)?[\w<][\w<>.*-]*(?:/[\w<>.*-]*)+|[\w.-]+\.(?:md|json|py|ya?ml))`")
VERBO = r"\b(?:escrev|grav|registr|edit|commit|descrev|acrescent|salv|entregu|cri)[ae]r?\b(?:-[oa]s?\b)?"
NOME = r"(?:^[\W\d]*|\b(?:dá|tem) (?:o )?)(?:parecer|defeito|retrospectiva)\b"  # "**Parecer** em `x`", sem verbo
DIRETO = r"(?: livremente)?(?: [oa]s?(?: [\w-]+)?)?:? "  # "edite o arquivo `x`"
ORDEM = re.compile(rf"(?i)(?:{VERBO}{DIRETO}|(?:{VERBO}|{NOME})[^`();:]{{0,80}}? (?:em|no|na) ){CAMINHO.pattern}")
NEGADA = re.compile(r"(?i)\b(?:não|nunca|nem|sem)\b(?: \w+)? ?$")
DE_OUTRO = re.compile(r"(?i)\b(?:autor|usuário|dono|hook)\b")


def ordens(raiz):
    """(claras, não conferidas) dos textos de `raiz`: (arquivo:linha, papel, caminho) e (arquivo:linha, caminho, frase)."""
    donos = {a: a.stem for padrao in AGENTES for a in sorted(raiz.glob(padrao))}
    papeis = {nome: p for p in donos.values() for nome in (p, p.removesuffix("-engineer"))}  # "o QA" é o qa-engineer
    cita = re.compile(r"(?i)(?<![\w/-])(?:" + "|".join(sorted(papeis, key=len, reverse=True)) + r")(?![\w/-])")
    claras, duvidas = [], []
    for arquivo in [*donos, *(a for padrao in SKILLS for a in sorted(raiz.glob(padrao)))]:
        for n, linha in enumerate(arquivo.read_text(encoding="utf-8").splitlines(), 1):
            for frase in filter(FALA_DE_GRAVAR.search, re.split(r"(?<=[.;]) ", linha)):
                onde, lidos = f"{arquivo.relative_to(raiz)}:{n}", set()
                for ordem in ORDEM.finditer(frase):
                    antes = frase[:ordem.start()]
                    citados = {papeis[p.lower()] for p in cita.findall(frase if arquivo in donos else antes)}
                    citados |= {donos[arquivo]} if arquivo in donos else set()
                    if len(citados) == 1 and not NEGADA.search(antes) and not DE_OUTRO.search(antes):
                        claras.append((onde, citados.pop(), ordem[1]))
                        lidos.add(ordem.start(1))
                duvidas += [(onde, c[1], frase.strip()) for c in CAMINHO.finditer(frase) if c.start(1) not in lidos]
    return claras, duvidas


def contradicoes(claras):
    """Uma linha por ordem clara que o hook recusa ao papel, num clone do Forge ou num projeto."""
    achadas = []
    with tempfile.TemporaryDirectory() as tmp:
        forge, projeto = Path(tmp, "forge"), Path(tmp, "projeto")
        projeto.mkdir()
        (forge / ".claude-plugin").mkdir(parents=True)
        (forge / ".claude-plugin" / "plugin.json").write_text('{"name": "forge"}\n', encoding="utf-8")
        for onde, papel, caminho in claras:
            alvo = re.sub(r"<[^>]*>|\*", "x", caminho) + ("x.md" if caminho.endswith("/") else "")
            for raiz, ramo in ((forge, "melhoria/x"), (projeto, "feature/x")):
                recusa = conformidade.escrita_barrada(f"forge:{papel}", alvo, str(raiz), ramo)
                if recusa is not None:
                    achadas.append(f"{onde}: manda {papel} gravar {caminho}, e o hook recusa ({raiz.name}): {recusa[1]}")
    return achadas


class SkillsContraOHook(unittest.TestCase):
    def ler(self, skill, agente=""):
        """As ordens de uma pasta temporária com uma skill de mentira e o agente qa-engineer."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        for rel, texto in (("skills/mentira/SKILL.md", skill), ("agents/qa-engineer.md", agente), ("agents/tech-lead.md", "")):
            Path(tmp.name, rel).parent.mkdir(parents=True, exist_ok=True)
            Path(tmp.name, rel).write_text(texto + "\n", encoding="utf-8")
        return ordens(Path(tmp.name))

    def test_nenhuma_ordem_clara_de_hoje_e_recusada_pelo_hook(self):
        claras, duvidas = ordens(RAIZ)
        for onde, caminho, frase in duvidas:
            print(f"não conferido: {onde}: {caminho} · {frase[:120]}", file=sys.stderr)
        print(f"ordens de gravação: {len(claras)} conferidas, {len(duvidas)} não conferidas", file=sys.stderr)
        self.assertGreaterEqual(len(claras), 10, claras)  # o leitor que deixa de ler não passa por verde
        self.assertEqual(contradicoes(claras), [])

    def test_skill_que_manda_gravar_onde_o_papel_nao_pode_reprova(self):
        for skill, agente, onde in (("O `qa-engineer` grava o parecer em `docs/reviews/<pedido>.md`.", "", "skills/mentira/SKILL.md:1"),
                                    ("", "1. **Parecer** em `docs/reviews/<pedido>.md`.", "agents/qa-engineer.md:1")):
            with self.subTest(onde=onde):
                achadas = contradicoes(self.ler(skill, agente)[0])
                self.assertEqual(len(achadas), 2, achadas)  # no Forge e no projeto
                for parte in (onde, "qa-engineer", "docs/reviews/<pedido>.md"):
                    self.assertIn(parte, achadas[0])

    def test_ordem_que_o_papel_pode_cumprir_passa(self):
        claras, duvidas = self.ler("O QA escreve `docs/qa/<feature>.md` a partir da especificação.")
        self.assertEqual((claras, duvidas), ([("skills/mentira/SKILL.md:1", "qa-engineer", "docs/qa/<feature>.md")], []))
        self.assertEqual(contradicoes(claras), [])

    def test_o_que_nao_e_ordem_clara_sai_como_nao_conferido(self):
        for frase in ("Grave o parecer em `docs/reviews/x.md`.", "O `qa-engineer` não edita `docs/reviews/x.md`.",
                      "O `qa-engineer` e o `tech-lead`: grave em `docs/reviews/x.md`.", "O autor do QA grava em `docs/reviews/x.md`.",
                      "O QA escreve os testes do plano (`docs/reviews/x.md`)."):
            with self.subTest(frase=frase):
                self.assertEqual(self.ler(frase), ([], [("skills/mentira/SKILL.md:1", "docs/reviews/x.md", frase)]))


if __name__ == "__main__":
    unittest.main()
