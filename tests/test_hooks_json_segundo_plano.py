"""AGENTE-PRESO-ESPERANDO-SHELL P1d (v049 E1.3027): o `hooks/hooks.json` liga o `segundo_plano` no PreToolUse do
`SubagentHandback`, num grupo só dele, na forma dos vizinhos (`python3 -s -E`, timeout de 10 s), e em nenhum outro evento.
O comportamento do hook se testa em `test_hook_segundo_plano`; aqui, só o registro, que cai sem o bloco."""
import json
import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
HOOK = "${CLAUDE_PLUGIN_ROOT}/hooks/segundo_plano.py"


def registros(d):
    """(evento, matcher, entrada) de toda entrada do hooks.json que chama o segundo_plano."""
    return [(evento, g.get("matcher"), h) for evento, grupos in d["hooks"].items() for g in grupos for h in g["hooks"]
            if any(str(a).endswith("/segundo_plano.py") for a in h.get("args", []))]


class HooksJsonSegundoPlano(unittest.TestCase):
    def setUp(self):
        self.d = json.loads((RAIZ / "hooks" / "hooks.json").read_text(encoding="utf-8"))

    def test_um_registro_so_no_pretooluse_do_subagenthandback(self):
        r = registros(self.d)
        self.assertEqual([(e, m) for e, m, _ in r], [("PreToolUse", "SubagentHandback")], "o P1d liga o hook só aqui")
        self.assertEqual(r[0][2], {"type": "command", "command": "python3", "args": ["-s", "-E", HOOK], "timeout": 10})

    def test_o_matcher_pega_so_a_entrega(self):
        # O Claude Code lê o matcher como expressão regular contra o nome inteiro da ferramenta.
        matcher = registros(self.d)[0][1]
        self.assertTrue(re.fullmatch(matcher, "SubagentHandback"))
        for outra in ("Bash", "Agent", "SendMessage", "Write", "Task"):
            self.assertFalse(re.fullmatch(matcher, outra), outra)

    def test_o_script_ligado_existe(self):
        self.assertTrue((RAIZ / "hooks" / "segundo_plano.py").is_file())


if __name__ == "__main__":
    unittest.main()
