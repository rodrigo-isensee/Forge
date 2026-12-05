"""FECHAR-READY-ANTES-DA-CATRACA (v049 E1.347): o `gh pr ready` do passo 6 dispara uma rodada nova da Catraca (`ready_for_review`), e o
check exigido `catraca` dela nasce depois do pronto; o merge enviado logo em seguida falhava com "Required status check catraca is expected"
e pedia a 2.ª rodada (PR 1203). Depois do pronto, o `forge-fechar` espera a execução da `catraca` mais nova que a lida antes dele ficar verde.

Reaproveita o ambiente de `test_fechar.Fechar` (repositório temporário, `gh` e `forge-check` falsos) sem herdar os testes dele. O `gh` falso
ganha aqui, só para estes testes, a marca do pronto (`pr ready` grava `pronto`) e a sequência das leituras de check-runs depois dela
(`apos_ready`: blocos separados por "---"; cada leitura consome o próximo e o último se repete; o bloco `502` é a leitura que falha).
Na leitura n depois do pronto, cada `na_leitura_<n>_<arquivo>` do estado vira o `<arquivo>` (a base do PR, o número pelo nome ou o topo da
develop no servidor mudam durante a espera: A1 da segurança, PR 1207).
"""
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar as base  # noqa: E402  (o módulo, não a classe: a classe seria coletada de novo aqui)
import test_forge_fechar as ff  # noqa: E402  (o pronto que falha e a releitura do FECHAR-RELE-PR-NO-ERRO)

PRONTO = re.compile(r'  "pr ready"\)[^\n]*\n')
LEITURA_RUNS = '    cat "$ESTADO/check_runs_${BASH_REMATCH[1]}" 2>/dev/null'
SEQUENCIA = '''    if [ -f "$ESTADO/pronto" ] && [ -f "$ESTADO/apos_ready" ]; then
      n="$(( $(cat "$ESTADO/apos_ready_n" 2>/dev/null || echo 0) + 1 ))"; echo "$n" > "$ESTADO/apos_ready_n"
      for f in "$ESTADO"/na_leitura_"$n"_*; do [ -f "$f" ] && cp "$f" "$ESTADO/${f##*/na_leitura_"$n"_}"; done
      bloco="$(awk -v n="$n" 'BEGIN {b = 1} /^---$/ {b++; next} {t[b] = t[b] $0 "\\n"; if (b > m) m = b} END {printf "%s", t[(n > m) ? m : n]}' "$ESTADO/apos_ready")"
      [ "$bloco" != 502 ] || { echo "HTTP 502" >&2; exit 1; }
      printf '%s\\n' "$bloco"; exit 0
    fi
'''
# FECHAR-MERGE-ESPERA-CLEAN (v049 E1.478): `merge_estados` traz a sequência das leituras do mergeStateStatus (blocos separados por "---";
# cada leitura consome o próximo e o último se repete; o bloco `502` é a leitura que falha); `merge_head` troca o head lido junto; na leitura n,
# cada `na_estado_<n>_<arquivo>` vira o `<arquivo>`. Como o GitHub do PR 1221, o merge é recusado fora do CLEAN (e no CLEAN com `recusa_no_clean`).
ESTADO_MERGE_BASE = '      *"--json mergeStateStatus,headRefOid"*) echo "$(cat "$ESTADO/merge_estado" 2>/dev/null || echo CLEAN) $(head_do_pr)"; exit 0 ;;\n'
ESTADO_MERGE = '''      *"--json mergeStateStatus,headRefOid"*)
        [ -f "$ESTADO/merge_estados" ] || { echo "CLEAN $(head_do_pr)"; exit 0; }
        n="$(( $(cat "$ESTADO/merge_n" 2>/dev/null || echo 0) + 1 ))"; echo "$n" > "$ESTADO/merge_n"
        for f in "$ESTADO"/na_estado_"$n"_*; do [ -f "$f" ] && cp "$f" "$ESTADO/${f##*/na_estado_"$n"_}"; done
        bloco="$(awk -v n="$n" 'BEGIN {b = 1} /^---$/ {b++; next} {t[b] = t[b] (t[b] == "" ? "" : "\\n") $0; if (b > m) m = b} END {printf "%s", t[(n > m) ? m : n]}' "$ESTADO/merge_estados")"
        printf '%s' "$bloco" > "$ESTADO/merge_atual"
        [ "$bloco" != 502 ] || { echo "HTTP 502" >&2; exit 1; }
        printf '%s %s\\n' "$bloco" "$(head_do_pr merge_head)"; exit 0 ;;
'''
MERGE = '  "pr merge")\n'
RECUSA = '''    if [ -f "$ESTADO/merge_estados" ]; then
      { [ "$(cat "$ESTADO/merge_atual" 2>/dev/null)" = CLEAN ] && [ ! -f "$ESTADO/recusa_no_clean" ]; } \\
        || { echo "base branch policy prohibits the merge" >&2; exit 1; }
    fi
'''
VERDES = "bateria\t901\tcompleted\tsuccess\nbateria (python 3.14)\t902\tcompleted\tsuccess\n"


class FecharReadyEsperaCatraca(unittest.TestCase):
    tearDown = base.Fechar.tearDown
    git = base.Fechar.git
    fechar = base.Fechar.fechar
    chamadas = base.Fechar.chamadas

    def setUp(self):
        base.Fechar.setUp(self)
        gh = self.tmp / "gh"
        texto = gh.read_text(encoding="utf-8")
        self.assertEqual(len(PRONTO.findall(texto)), 1)
        self.assertEqual(texto.count(LEITURA_RUNS), 1)
        self.assertEqual(texto.count(ESTADO_MERGE_BASE), 1)
        self.assertEqual(texto.count(MERGE), 1)
        texto = texto.replace(ESTADO_MERGE_BASE, ESTADO_MERGE).replace(MERGE, MERGE + RECUSA)
        texto = PRONTO.sub(lambda _: '  "pr ready") : > "$ESTADO/pronto"; exit 0 ;;\n', texto)
        gh.write_text(texto.replace(LEITURA_RUNS, SEQUENCIA + LEITURA_RUNS), encoding="utf-8")
        (self.estado / "pre").write_text("develop true\n")  # o PR da entrega nasce em rascunho (D-1)
        (self.estado / "check_runs").write_text(VERDES + "catraca\t903\tcompleted\tsuccess\n")  # a catraca do rascunho, antes do pronto

    def apos_ready(self, *blocos):
        (self.estado / "apos_ready").write_text("\n---\n".join(blocos) + "\n")

    def cat(self, run_id, status, conclusao="-"):
        return VERDES + f"catraca\t{run_id}\t{status}\t{conclusao}"

    def merges(self):
        return [c for c in self.chamadas() if c.startswith("gh pr merge")]

    def leituras_apos_ready(self, chamadas):
        i = chamadas.index("gh pr ready melhoria/x")
        fim = next((j for j, c in enumerate(chamadas) if c.startswith("gh pr merge")), len(chamadas))
        return [c for c in chamadas[i:fim] if "/check-runs?" in c]

    def test_merge_espera_a_catraca_nova_do_pronto_ficar_verde(self):
        self.apos_ready(self.cat(903, "completed", "success"), self.cat(904, "in_progress"), self.cat(904, "completed", "success"))
        sha = self.git("rev-parse", "melhoria/x")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        chamadas = self.chamadas()
        self.assertEqual(self.merges(), [f"gh pr merge melhoria/x --merge --match-head-commit {sha}"])
        self.assertEqual(len(self.leituras_apos_ready(chamadas)), 3)  # a velha (903) e a nova rodando não liberam o merge
        self.assertIn("catraca do head", r.stdout)

    def test_catraca_nova_reprovada_para_sem_merge(self):
        self.apos_ready(self.cat(904, "completed", "failure"))
        r = self.fechar("p1", "--ref", "melhoria/x", "--espera", "0")  # para na 1.ª leitura, sem gastar o prazo
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("parou no passo 6: a catraca do head", r.stderr)
        self.assertIn("terminou em failure na rodada do pronto (check-run 904)", r.stderr)
        self.assertEqual(self.merges(), [])

    def test_catraca_nova_que_nao_aparece_para_ao_fim_da_espera_sem_merge(self):
        self.apos_ready(self.cat(903, "completed", "success"))
        r = self.fechar("p1", "--ref", "melhoria/x", "--espera", "0")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("parou no passo 6: a catraca da rodada do pronto não ficou verde", r.stderr)
        self.assertIn("após 0s (lida: ausente)", r.stderr)
        self.assertEqual(self.merges(), [])

    def test_leitura_que_falha_depois_do_pronto_para_sem_merge(self):
        self.apos_ready("502")
        r = self.fechar("p1", "--ref", "melhoria/x", "--espera", "0")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("parou no passo 6: não consegui ler o check-run catraca do head", r.stderr)
        self.assertEqual(len(self.leituras_apos_ready(self.chamadas())), 3)  # uma leitura: `ler` tenta até 3 vezes
        self.assertEqual(self.merges(), [])

    def mudar_na_espera(self, arquivo, conteudo):
        """A 1.ª leitura da catraca depois do pronto traz a rodada nova rodando; a 2.ª a traz verde e muda o <arquivo> do estado."""
        self.apos_ready(self.cat(904, "in_progress"), self.cat(904, "completed", "success"))
        (self.estado / f"na_leitura_2_{arquivo}").write_text(conteudo)
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertEqual(self.merges(), [])
        self.assertEqual(len(self.leituras_apos_ready(self.chamadas())), 2)  # parou depois da espera, não antes
        return r

    def test_base_trocada_para_homolog_na_espera_do_pronto_para_sem_merge(self):
        r = self.mudar_na_espera("pre", "homolog false\n")
        self.assertIn("parou no passo 6: o PR tem base homolog, não develop", r.stderr)

    def test_base_trocada_para_main_na_espera_do_pronto_para_sem_merge(self):
        r = self.mudar_na_espera("pre", "main false\n")
        self.assertIn("parou no passo 6: o PR tem base main; a main é só do dono (R-MAIN)", r.stderr)

    def test_segundo_pr_do_head_na_espera_do_pronto_para_sem_merge(self):
        r = self.mudar_na_espera("numero_por_nome", "8\n")
        self.assertIn("resolve para o PR #8, não para o #7 guardado", r.stderr)

    def test_develop_andou_na_espera_do_pronto_para_sem_merge(self):
        r = self.mudar_na_espera("develop_no_servidor", "f" * 40 + "\n")
        self.assertIn("parou no passo 6a: a develop andou durante os checks", r.stderr)

    def test_pr_ja_pronto_nao_espera_catraca_nova(self):
        (self.estado / "pre").write_text("develop false\n")
        self.apos_ready("502")  # nunca lida: sem o pronto, não há rodada nova da catraca
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertNotIn("gh pr ready melhoria/x", self.chamadas())
        self.assertEqual(len(self.merges()), 1)

    def test_pronto_com_erro_e_pr_ja_mesclado_nao_espera_catraca(self):
        texto = (self.tmp / "gh").read_text(encoding="utf-8")
        pronto = '  "pr ready") : > "$ESTADO/pronto"; exit 0 ;;\n'
        self.assertEqual(texto.count(pronto), 1)
        self.assertEqual(texto.count(ff.CASO), 1)
        (self.tmp / "gh").write_text(texto.replace(pronto, ff.READY).replace(ff.CASO, ff.RELEITURA + ff.CASO, 1), encoding="utf-8")
        for marca in ("ready_falha", "ready_mescla"):  # o pronto falha com 502, mas o PR já consta MERGED
            (self.estado / marca).write_text("")
        self.apos_ready("502")  # nunca lida: o PR já consta MERGED
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(self.merges(), [])
        self.assertEqual(self.leituras_apos_ready(self.chamadas()), [])

    # FECHAR-MERGE-ESPERA-CLEAN (v049 E1.478, D1 do desenho e A1.1 a A1.5 dos ataques): o merge do passo 6 espera o mergeStateStatus CLEAN.
    def estados_de_merge(self, *blocos, rascunho=False):
        if not rascunho:
            (self.estado / "pre").write_text("develop false\n")  # já pronto: a espera do estado vale também sem o pronto
        (self.estado / "merge_estados").write_text("\n---\n".join(blocos) + "\n")

    def leituras_do_estado(self):
        return [i for i, c in enumerate(self.chamadas()) if "--json mergeStateStatus,headRefOid" in c]

    def test_merge_espera_o_estado_sair_de_blocked(self):
        self.estados_de_merge("BLOCKED", "BLOCKED", "CLEAN")
        sha = self.git("rev-parse", "melhoria/x")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(self.merges(), [f"gh pr merge melhoria/x --merge --match-head-commit {sha}"])
        leituras = self.leituras_do_estado()
        self.assertEqual(len(leituras), 3)
        self.assertGreater(self.chamadas().index(self.merges()[0]), leituras[-1])  # o merge sai depois do CLEAN

    def test_rascunho_espera_o_estado_depois_do_pronto(self):
        self.apos_ready(self.cat(904, "completed", "success"))
        self.estados_de_merge("UNKNOWN", "CLEAN", rascunho=True)
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        chamadas = self.chamadas()
        self.assertEqual(len(self.merges()), 1)
        self.assertGreater(self.leituras_do_estado()[0], chamadas.index("gh pr ready melhoria/x"))  # o estado só se lê depois do pronto

    def test_blocked_ate_o_fim_da_espera_para_sem_merge(self):
        self.estados_de_merge("BLOCKED")
        r = self.fechar("p1", "--ref", "melhoria/x", "--espera", "0")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("não ficou CLEAN após 0s (último lido: BLOCKED)", r.stderr)
        self.assertEqual(self.merges(), [])

    def test_estado_fora_da_lista_para_sem_merge(self):
        for estado, lido in (("DIRTY", "DIRTY"), ("BEHIND", "BEHIND"), ("UNSTABLE", "UNSTABLE"), ("HAS_HOOKS", "HAS_HOOKS"),
                             ("DRAFT", "DRAFT"), ("", "vazio"), ("null", "null"), ("clean", "clean"), ("CLEAN\nX", "CLEAN\\nX")):
            with self.subTest(estado=estado):
                self.setUp()  # ambiente novo a cada estado (o setUp registra a limpeza de cada pasta)
                self.estados_de_merge(estado)
                r = self.fechar("p1", "--ref", "melhoria/x")
                self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
                self.assertIn(f"o estado de merge do PR #7 é {lido} (só CLEAN libera o merge", r.stderr)
                self.assertEqual(len(self.leituras_do_estado()), 1)
                self.assertEqual(self.merges(), [])

    def test_clean_de_outro_head_para_sem_merge(self):
        self.estados_de_merge("CLEAN")
        (self.estado / "merge_head").write_text("e" * 40 + "\n")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn(f"o estado de merge do PR #7 veio do head {'e' * 40}, não do conferido", r.stderr)
        self.assertEqual(self.merges(), [])

    def test_leitura_do_estado_que_falha_para_sem_merge(self):
        self.estados_de_merge("BLOCKED", "502")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("não consegui ler o estado de merge (mergeStateStatus) do PR #7 (último lido: BLOCKED)", r.stderr)
        self.assertEqual(len(self.leituras_do_estado()), 4)  # a 1.ª e a que falha: `ler` tenta até 3 vezes
        self.assertEqual(self.merges(), [])

    def test_recusa_do_merge_apos_clean_nao_repete(self):
        self.estados_de_merge("CLEAN")
        (self.estado / "recusa_no_clean").write_text("")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("parou no passo 6: o merge falhou", r.stderr)
        self.assertEqual(len(self.merges()), 1)
        self.assertEqual(len(self.leituras_do_estado()), 1)

    def test_base_anda_durante_a_espera_do_estado_rele_o_6a(self):
        self.estados_de_merge("BLOCKED", "CLEAN")
        (self.estado / "na_estado_2_develop_no_servidor").write_text("f" * 40 + "\n")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("parou no passo 6a: a develop andou durante os checks", r.stderr)
        self.assertEqual(self.merges(), [])


if __name__ == "__main__":
    unittest.main()
