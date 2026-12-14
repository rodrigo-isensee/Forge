"""DIR-27-AVISO-MAIN-VERDE (v049 E1.2221, diretriz 27, só o texto): quando os checks do PR `homolog` -> `main` ficam verdes no
head, o Jarvis avisa o dono numa linha (número do PR, head curto, "verde, o merge é seu", R-MAIN), uma vez por head, e não
mescla. O aviso mora na linha da versão de `skills/trabalho-em-paralelo/ritmo-e-corte.md`, que o Jarvis lê antes de juntar na
`develop`; o `agents/jarvis.md` fica fora (sem folga no orçamento, E1.2219).

Medida: PR da main verde sem aviso ao dono = 0 (o `forge-fechar` só avisa que o PR da main foi aberto, não que ficou verde).
Ataques antes do código: (1) o detalhe sai da linha ou ela some, e o teste reprova; (2) o texto manda o Jarvis mesclar a main,
contra R-MAIN; (3) o aviso se repete a cada volta do laço, sem o "uma vez por head"; (4) R-NEUTRO, sem nome de projeto, número
de PR nem data no texto da skill (o caso fica no teste).
"""
import json
import pathlib
import re
import sys
import unittest

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "tests"))
from neutralidade import termos_achados  # noqa: E402

RITMO = RAIZ / "skills" / "trabalho-em-paralelo" / "ritmo-e-corte.md"
INICIO = "- O PR `homolog` → `main` continua mesclado pelo dono (`R-MAIN`)"
DETALHE = ("com os checks verdes no head, o número do PR, o head curto e \"verde, o merge é seu\", uma vez por head, "
           "e não o mescla.")


def linha_da_main():
    achadas = [linha for linha in RITMO.read_text(encoding="utf-8").splitlines() if linha.startswith(INICIO)]
    return achadas[0] if len(achadas) == 1 else ""


class AvisoDaMainVerde(unittest.TestCase):
    def test_o_detalhe_esta_na_linha_da_main(self):  # ataque 1
        linha = linha_da_main()
        self.assertTrue(linha, "a linha do PR homolog -> main sumiu ou se repetiu em ritmo-e-corte.md")
        self.assertTrue(linha.endswith(DETALHE), linha)
        self.assertIn("o Jarvis avisa o dono numa linha", linha)

    def test_cita_r_main_e_nao_manda_mesclar(self):  # ataque 2
        linha = linha_da_main()
        self.assertIn("`R-MAIN`", linha)
        self.assertIn("e não o mescla.", linha)
        # "mesclado pelo dono" e a negação; nenhuma ordem de mesclar ao Jarvis
        self.assertEqual(re.findall(r"(?i)mescl\w*", linha), ["mesclado", "mescla"])
        self.assertEqual(re.findall(r"(?i)\bmerge\b", linha), ["merge"])
        self.assertIn("o merge é seu", linha)
        self.assertNotIn("gh pr merge", linha)

    def test_uma_vez_por_head(self):  # ataque 3
        linha = linha_da_main()
        self.assertIn("o head curto", linha)
        self.assertIn("uma vez por head", linha)

    def test_sem_nome_de_projeto_numero_de_pr_nem_data(self):  # ataque 4
        termos = json.loads((RAIZ / "tests" / "config.json").read_text(encoding="utf-8"))["termos_proibidos_hash"]
        self.assertGreaterEqual(len(termos), 10)
        linha = linha_da_main()
        self.assertTrue(linha)
        self.assertEqual(termos_achados(linha, termos), set())
        self.assertNotRegex(linha, r"#\d+|\d{1,2}/\d{1,2}|\b\d{3,}\b")


if __name__ == "__main__":
    unittest.main()
