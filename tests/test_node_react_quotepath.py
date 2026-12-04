"""Cartão I-151 (v049 E1.134): o pronto rápido da stack node-react lê a lista do `git diff` com
`-c core.quotePath=false`. Com o `core.quotePath` ligado (o padrão do git), nome acentuado sai entre aspas e com escapes
octais (`"src/a\\303\\247\\303\\243o.ts"`), e o eslint e o prettier recebiam um nome que não existe e barravam o envio por
engano. O projeto do teste liga o `core.quotePath` na própria config, para o `-c` do comando ser o que decide.
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_prepush_k152 as k152  # noqa: E402  (módulo, não as classes: o carregador não roda os testes de lá de novo)


class NomeAcentuadoNode(k152.ProjetoComBase):
    STACK, DETECTA, CODIGO = "node-react", ("package.json", "{}\n"), ("src/velho.ts", "src/apagado.ts")
    PRETTIER = "pnpm exec prettier --check --ignore-unknown"

    def test_nome_acentuado_chega_como_esta_ao_eslint_e_ao_prettier(self):
        k152.rodar(["git", "config", "core.quotePath", "true"], self.proj, self.env)
        self.base_na_origin()
        self.escreve("src/ação.ts", "c = 1\n")
        self.escreve("docs/método.md", "x\n")
        self.commita("muda")
        rc, saida, chamadas = self.pre_push_local(self.proj, {"pnpm": 0})
        self.assertEqual(rc, 0, saida)
        self.assertEqual(chamadas, ["pnpm exec eslint ./src/ação.ts", f"{self.PRETTIER} ./docs/método.md ./src/ação.ts",
                                    "pnpm exec tsc --noEmit"])


if __name__ == "__main__":
    unittest.main()
