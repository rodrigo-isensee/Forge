"""v052 E900.1764: o que uma skill ou um agente manda um papel gravar, o hook `conformidade` deixa esse papel gravar.

Ordem clara, na mesma frase: o papel (em skills/, o citado antes do verbo; em agents/, o dono do arquivo, sem outro papel
na frase), o verbo de gravação e o caminho entre crases logo depois dele ou de `em`. Quem decide é
`conformidade.escrita_barrada`, sem cópia da regra aqui. Todo outro caminho em frase que fala de gravar sai em `não
conferido`, nunca como aprovado: com ou sem crases, e também o nome que o padrão não reconhece. O arquivo que é link não é
lido: sai nessa lista. No verde sai só a contagem; a lista inteira, quando o teste do repositório falha. Limites: a frase
sem palavra de gravação ou partida em duas linhas não é lida; o nome sem barra, ponto, `file` nem maiúsculas só é visto
entre crases e logo depois do verbo ou de `em`; quem grava e não é papel só é notado colado ao verbo ("o dev grava")."""
import re
import sys
import tempfile
import unicodedata
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "hooks"))
import conformidade  # noqa: E402

COBRE = ("hooks/conformidade.json",)
AGENTES, SKILLS = ("agents/*.md", "stacks/*/agents/*.md"), ("skills/**/*.md", "stacks/*/skills/**/*.md")
FALA_DE_GRAVAR = re.compile(r"(?i)\b(?:(?:escrev|grav|registr|edit|commit|descrev|acrescent|salv|entreg)\w*"
                            r"|cri(?:a|e|ar|em)|parecer|defeito|retrospectiva)\b")
CAMINHO = re.compile(r"`((?:~/|\.)?[\w<][\w<>.*-]*(?:/[\w<>.*-]*)+|[\w.-]+\.(?:md|json|py|ya?ml))`")
VERBO = r"\b(?:escrev|grav|registr|edit|commit|descrev|acrescent|salv|entregu|cri)[ae]r?\b(?:-[oa]s?\b)?"
NOME = r"(?:^[\W\d]*|\b(?:dá|tem) (?:o )?)(?:parecer|defeito|retrospectiva)\b"  # "**Parecer** em `x`", sem verbo
DIRETO = r"(?: livremente)?(?: [oa]s?(?: [\w-]+)?)?:? "  # "edite o arquivo `x`"
ATE_O_ALVO = rf"(?i)(?:{VERBO}{DIRETO}|(?:{VERBO}|{NOME})[^`();:]{{0,80}}? (?:em|no|na) )"
TRECHO = re.compile(r"`([^`]+)`")
ORDEM, ALVO = re.compile(ATE_O_ALVO + CAMINHO.pattern), re.compile(ATE_O_ALVO + TRECHO.pattern)
CARA_DE_ARQUIVO = re.compile(r"/|\.\w|file\b|^[A-Z]{5,}$")  # `.gitignore`, `docs/{a,b}.md`, `Makefile`, `LICENSE`
SEM_CRASES = re.compile(r"(?<![\w`/.~<>-])([\w.~<>-]+(?:/[\w.~<>-]+)*(?:\.(?:md|json|py|ya?ml|toml|sh)\b|/(?![\w/])))")
NEGADA = re.compile(r"(?i)\b(?:não|nunca|nem|sem)\b(?: \w+)? ?$")
SUJEITO = re.compile(r"(?i)\b[oa]s? `?([\w-]+)`? $")  # "o tech-lead confere e o dev grava": o sujeito é o dev
DE_OUTRO = re.compile(r"(?i)\b(?:autor|usuário|dono|hook)\b")


def caminhos(frase):
    """{posição: texto} de tudo que parece caminho na frase, reconhecido ou não, mais o que está no lugar do alvo."""
    achados = [*CAMINHO.finditer(frase), *ALVO.finditer(frase), *(t for t in TRECHO.finditer(frase) if CARA_DE_ARQUIVO.search(t[1])),
               *SEM_CRASES.finditer(TRECHO.sub(lambda t: "`" * len(t[0]), frase))]
    return {a.start(1): a[1] for a in sorted(achados, key=lambda a: a.start(1))}


def ordens(raiz):
    """(claras, não conferidas) dos textos de `raiz`: (arquivo:linha, papel, caminho) e (arquivo:linha, caminho, frase)."""
    donos = {a: a.stem for padrao in AGENTES for a in sorted(raiz.glob(padrao))}
    papeis = {nome: p for p in donos.values() for nome in (p, p.removesuffix("-engineer"))}  # "o QA" é o qa-engineer
    cita = re.compile(r"(?i)(?<![\w/-])(?:" + "|".join(sorted(papeis, key=len, reverse=True)) + r")(?![\w/-])")
    claras, duvidas = [], []
    for arquivo in [*donos, *(a for padrao in SKILLS for a in sorted(raiz.glob(padrao)))]:
        link = arquivo.resolve() != raiz.resolve() / arquivo.relative_to(raiz)  # o próprio arquivo ou uma pasta acima
        duvidas += [(str(arquivo.relative_to(raiz)), "link", "não seguido")] if link else []
        for n, linha in enumerate([] if link else arquivo.read_text(encoding="utf-8").splitlines(), 1):
            for frase in filter(FALA_DE_GRAVAR.search, re.split(r"(?<=[.;]) ", linha)):
                onde, lidos = f"{arquivo.relative_to(raiz)}:{n}", set()
                for ordem in ORDEM.finditer(frase):
                    antes = frase[:ordem.start()]
                    citados = {papeis[p.lower()] for p in cita.findall(f"{donos[arquivo]} {frase}" if arquivo in donos else antes)}
                    outro = any(s.lower() not in papeis for s in SUJEITO.findall(antes)) or DE_OUTRO.search(antes)
                    if len(citados) == 1 and not NEGADA.search(antes) and not outro:
                        claras.append((onde, citados.pop(), ordem[1]))
                        lidos.add(ordem.start(1))
                duvidas += [(onde, c, frase.strip()) for pos, c in caminhos(frase).items() if pos not in lidos]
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
                    achadas.append(f"{onde}: manda {papel} gravar {caminho}, e o hook recusa ({raiz.name}): {recusa[1]}"
                                   " · se quem grava é outro papel, cite-o logo antes do verbo")
    return achadas


def nao_conferidos(duvidas):
    """Uma linha por caminho não conferido, com o controle de terminal (ESC, bidi) trocado por `?`."""
    linhas = (f"não conferido: {onde}: {caminho} · {frase[:120]}" for onde, caminho, frase in duvidas)
    return "".join("\n" + "".join("?" if unicodedata.category(c)[0] == "C" else c for c in linha) for linha in linhas)


class SkillsContraOHook(unittest.TestCase):
    def ler(self, skill, agente="", links=()):
        """As ordens de uma pasta temporária com uma skill de mentira e o agente qa-engineer."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        for rel, texto in (("skills/mentira/SKILL.md", skill), ("agents/qa-engineer.md", agente), ("agents/tech-lead.md", "")):
            Path(tmp.name, rel).parent.mkdir(parents=True, exist_ok=True)
            Path(tmp.name, rel).write_text(texto + "\n", encoding="utf-8")
        for alvo in links:
            Path(tmp.name, "skills", alvo.name).symlink_to(alvo)
        return ordens(Path(tmp.name))

    def test_nenhuma_ordem_clara_de_hoje_e_recusada_pelo_hook(self):
        claras, duvidas = ordens(RAIZ)
        print(f"ordens de gravação: {len(claras)} conferidas, {len(duvidas)} não conferidas", file=sys.stderr)
        for pasta, piso in (("agents/", 10), ("skills/", 1)):  # o leitor que deixa de ler uma pasta não passa por verde
            self.assertGreaterEqual(sum(c[0].startswith(pasta) for c in claras), piso, pasta + nao_conferidos(duvidas))
        self.assertFalse(contradicoes(claras), nao_conferidos(duvidas))

    def test_skill_que_manda_gravar_onde_o_papel_nao_pode_reprova(self):
        for skill, agente, onde in (("O `qa-engineer` grava o parecer em `docs/reviews/<pedido>.md`.", "", "skills/mentira/SKILL.md:1"),
                                    ("", "1. **Parecer** em `docs/reviews/<pedido>.md`.", "agents/qa-engineer.md:1")):
            with self.subTest(onde=onde):
                achadas = contradicoes(self.ler(skill, agente)[0])
                self.assertEqual(len(achadas), 2, achadas)  # no Forge e no projeto
                for parte in (onde, "qa-engineer", "docs/reviews/<pedido>.md", "cite-o logo antes do verbo"):
                    self.assertIn(parte, achadas[0])

    def test_ordem_que_o_papel_pode_cumprir_passa(self):
        claras, duvidas = self.ler("O QA escreve `docs/qa/<feature>.md` a partir da especificação.")
        self.assertEqual((claras, duvidas), ([("skills/mentira/SKILL.md:1", "qa-engineer", "docs/qa/<feature>.md")], []))
        self.assertEqual(contradicoes(claras), [])

    def test_o_que_nao_e_ordem_clara_sai_como_nao_conferido(self):
        for frase in ("Grave o parecer em `docs/reviews/x.md`.", "O `qa-engineer` não edita `docs/reviews/x.md`.",
                      "O `qa-engineer` e o `tech-lead`: grave em `docs/reviews/x.md`.", "O autor do QA grava em `docs/reviews/x.md`.",
                      "O `tech-lead` confere e o dev grava em `docs/reviews/x.md`.", "O QA escreve os testes do plano (`docs/reviews/x.md`)."):
            with self.subTest(frase=frase):
                self.assertEqual(self.ler(frase), ([], [("skills/mentira/SKILL.md:1", "docs/reviews/x.md", frase)]))

    def test_caminho_que_o_padrao_nao_reconhece_sai_como_nao_conferido(self):
        casos = [(f"O QA grava o resumo em `{c}`.", c) for c in
                 (".gitignore", "Makefile", "LICENSE", "x.toml", "docs/{a,b}.md", "docs/um nome.md", "resumo")]
        casos += [("O QA confere o `.gitignore` e grava.", ".gitignore"),  # fora do lugar do alvo; abaixo, sem crases
                  ("O QA grava em docs/reviews/x.md.", "docs/reviews/x.md"), ("O QA grava em docs/reviews/ hoje.", "docs/reviews/")]
        for frase, caminho in casos:
            with self.subTest(frase=frase):
                self.assertEqual(self.ler(frase), ([], [("skills/mentira/SKILL.md:1", caminho, frase)]))

    def test_link_nao_e_lido_e_a_lista_sai_sem_controle_de_terminal(self):
        duvidas = self.ler("Grave \x1b[31m\u202e em `x.md`.", links=[RAIZ / "agents" / "tech-lead.md"])[1]
        self.assertEqual(nao_conferidos(duvidas).splitlines()[1:], [
            "não conferido: skills/mentira/SKILL.md:1: x.md · Grave ?[31m? em `x.md`.",
            "não conferido: skills/tech-lead.md: link · não seguido"])


if __name__ == "__main__":
    unittest.main()
