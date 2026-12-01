---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-gerador-unico-regerar
commit: 5ba407788f239e3da11bf1a53dad190c6a77f9d4
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (E14.1123, PR 1103, 1ª rodada no head 5ba40778)

Diff contra a develop (Base-sha df18e74d): `bin/forge-testes` (+26/-18 de código, dentro do teto H1), `scripts/gerar-derivados.py` (docstring), fragmento do changelog, `tests/test_testes_tocados.py` e quatro specs de mutantes.

- ci: 5ba407788f239e3da11bf1a53dad190c6a77f9d4 verde

Lido de `gh pr checks 1103`: run 46678897274 com `headSha` igual ao `commit:`; suíte 1/10 a 10/10, instalação, passos, verificações longas, teto de pulados e `catraca (conferência)` em `pass`.

## Achados
- A1 (recomendado) bin/forge-testes:1211 · derivados() só vira saída 2 com OSError: gerador único da cópia com SyntaxError ou sem GERADORES (AttributeError) sai em traceback, não em "regerar sem veredito"; capturar Exception ali ou validar o atributo.

## Parecer
Aprovado.

O que o item pede, e só isso: o `--regerar` deixa a lista própria (`DERIVADOS`, `GERA_O_INDICE`) e passa a chamar `scripts/gerar-derivados.py` quando o diff toca `bin/`, `hooks/`, `scripts/` (mesma regex de antes) ou `tests/hooks/` (fonte nova, do índice das fixtures). A lista fechada passa a ser os derivados do `GERADORES` da cópia da ferramenta (`Path(__file__)`), não a do cwd, e a escrita fora dela segue saindo 2. Os pesos da suíte continuam fora (E19.1), com PG3 provando. Uma fonte só para a lista: o gerador único e o regerador não divergem mais.

Testes: os quatro novos cobrem o comportamento novo (tests/hooks/ regera os dois índices; lista da cópia e não do cwd; sem fonte tocada o link não pesa; cópia ausente levanta OSError). `tests.test_testes_tocados.Regerar` rodado aqui: 17 testes, OK.

Mutantes (julgamento pedido no brief: nada perdeu cobertura):
- Spec nova `v048-gerador-unico-regerar.json`: G1 a G6 morreram no `bin/forge-mutante` (1 processo).
- Realinhadas: v0479-pv-b2-regerar G3 (`tocou = True`) e G6 (`returncode * 0`) morreram; v0479-pv-b2-regerar-2 G9 (`if True` na lista fechada) e G14 morreram; v0481-pesos-gerados PG3 (pesos somados à lista) morreu. Cada um mantém a guarda que tinha antes, agora sobre a fonte nova. O G14 virou troca de texto ("nada a regerar" por "outra coisa"); a condição `tocou` da mesma linha fica com o G6 novo, então nada se perdeu.
- Isentas: as três apontam linhas da base (1216, 1217, 1239) que saíram, e a `--cobertura --base df18e74d` as classifica como `isenta · (base)`. As condições que as substituem estão cobertas: `tocou` (G3 antiga, G1 e G3 novas), a recusa do link (G13 antiga segue no lugar, G2 nova pelo `tocou and`), o resumo (G6 nova). As linhas novas 1230, 1238 e 1247 saem `coberta`; `--conferir --base`: o trecho de cada spec está no lugar.

Leitura: nomes claros; o import do gerador único por `importlib` é o padrão do próprio script (linha 107); o `main` do gerador está atrás de `if __name__ == "__main__"`, então carregar a lista não o roda. O gerador do cwd continua sendo o que executa (como antes com `scripts/indice-forge.py`), e o que ele escreve fora da lista da cópia é barrado depois; o teste novo prova isso. A1 é só robustez da mensagem de erro e não bloqueia.

Commits: cinco, Conventional Commits em português, cada um coerente.
