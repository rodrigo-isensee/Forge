---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-vez-na-pasta
commit: 44e031b5f21db53f901ffdafbd811cca7e652b9b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-10
---
# Review de segurança: v049-mutante-vez-na-pasta (E1.1460, PR 1392, PR-2a do semáforo nos projetos)

Diff `ecbe080f..44e031b5`: docstring de `esperar_a_vez` (`bin/forge-mutante:1749-1750`, só texto), guardas em `tests/test_mutante_vez_na_pasta.py`, spec `tests/mutantes/v049-mutante-vez-na-pasta.json` (VP-M1 a VP-M4), mapa em `bin/forge-testes:230` e `:253` com as expectativas em `tests/test_testes_tocados.py:643` e `:729-739` (E1.1471), fragmento do changelog. Sem workflow, dependência nem segredo. Confere A1 a A4 dos ataques 317 (E1.1450).

## Gatilhos
Gatilhos: ferramenta de portão (`bin/forge-mutante`, mutantes declarados), hook do semáforo (`hooks/pesado.py`, só lido).

## CI
- ci: 44e031b5f21db53f901ffdafbd811cca7e652b9b verde (runs 48635172362 e 48635172386, `headSha` igual ao head; suíte 1/10 a 10/10, instalação, catraca e teto de pulados verdes; só `bateria (espera parecer)` pendente, à espera deste parecer).

## O código já lia hook e medida do plugin (ponto obrigatório)
O único trecho de `bin/forge-mutante` no diff é a docstring (`git diff -U0 ecbe080f 44e031b5 -- bin/forge-mutante`: 1 linha sai, 2 entram, todas dentro do `"""`). O código executável de `esperar_a_vez` e `teto_sem_vez` é o da develop: `hook = Path(raiz) / "hooks" / "pesado.py"` (`:1751`), os dois `teto_sem_vez(raiz, ...)` (`:1758`, `:1759`), `sys.path.insert(0, str(Path(raiz) / "hooks"))` (`:1797`) e `raiz` de `Path(__file__).resolve().parent.parent` (`:1915`). As 3 guardas passam no head (rodadas aqui: `Ran 3 tests ... OK`) e no CI do head; como o código é o da develop, elas provam o comportamento da develop.

## Travas dos ataques 317
- **A1 (spec do VP-M2 não casava): fechado.** O `de` do VP-M2 traz o `f"` (`tests/mutantes/v049-mutante-vez-na-pasta.json:19`). `grep -cF` no head: VP-M1, VP-M2, VP-M3 e VP-M4 casam 1 vez cada.
- **A2 (ambiente herdado): fechado, por lista positiva.** `AMBIENTE` (`tests/test_mutante_vez_na_pasta.py:30-32`) parte só de `PATH`, `LANG`, `LC_ALL` e `TMPDIR`, passa por `sem_git_herdado` (`tests/ambiente_git.py:44-48`, tira todo `GIT_*`) e fixa `GIT_CONFIG_GLOBAL`/`GIT_CONFIG_SYSTEM` em `/dev/null` e autor/committer. Nenhum `FORGE_*` nem `CLAUDE_PROJECT_DIR` do chamador entra; `HOME`, `FORGE_MAQUINA` e `XDG_RUNTIME_DIR` ficam no tmp (`:63-64`). O `setUp` roda o `git` com esse ambiente (`:73-74`), então o S5 não se repete.
- **A3 (ramo do prazo e o `sys.path` sem mutante): fechado.** VP-M3 (`:1758`) e VP-M4 (`:1797`) declarados; teste `test_teto_do_prazo_ou_falha_vem_do_plugin_e_nao_do_projeto` com `FORGE_SEMAFORO_ESPERA_S="x"` (`:108-120`).
- **A4 (controle do teto só pelo import falho): fechado.** As duas guardas do teto plantam `projeto/hooks/agentes.py` com `medir()` de folga (`0.0, 999.0, None`) e marca, e `projeto/hooks/pesado.py` com `CARGA_MAXIMA = 99` e marca (`:41-43`, `:98-100`, `:112-114`); exigem marca ausente e `rc 2` com "acima do teto" (`:102-106`, `:116-120`). O mutante que lê a pasta da rodada agora importa módulos válidos que dão folga, o ataque real.

## Mutação oficial (fora do sandbox, pelo Controlador)
Rodada em `81784196` (`/root/.forge-contrib/mutante-1392-a.log` e `-b.log`). De `81784196` para `44e031b5` mudam só `tests/test_mutante_vez_na_pasta.py` (saem os 3 testes do PR-2b e a `MOTIVO`; as 3 guardas declaradas ficam iguais) e `tests/test_testes_tocados.py`; `bin/forge-mutante` e as duas specs são os mesmos, então o resultado vale para o head. A ferramenta escreve `morreu · <arq>:<linha> · (erro) ...` quando a morte vem de exceção (`bin/forge-mutante:358`, `:385`); sem o sufixo, é falha de asserção (`:382`).
- Log `-a`: VP-M1 (`:1751`), VP-M2 (`:1759`), VP-M3 (`:1758`) e VP-M4 (`:1797`): `morreu`, sem `(erro)`, morreram por asserção.
- Log `-b` (`v049-mutante-teto-sem-vez.json`): M1 (`:1759`), M2 (`:1758`) e M7 (`:1916`): `morreu`, sem `(erro)`, por asserção; M3 a M6 também `morreu` sem `(erro)`. Nenhum `sobreviveu`, `inválido` ou `sem veredito` nos dois.

## Fora deste PR (estado)
A5 (fixture do ponta a ponta sem `bin/forge-check`) sai com os 3 testes do PR-2b (E1.1463) e volta lá; A6 (exceções do critério de parada, `software-architect`), A7 (`FORGE_ENTRADA=push` no projeto, cartão do `tech-lead`) e A8 (`hooks/pesado.py:541`, cartão I-243 A4) não são do PR-2a e seguem abertos nos seus donos. O PR-2b não pode reescrever `:1751`, `:1758`, `:1759` nem `:1915` sem mutante por operando (AR-12).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura, `git diff`, `grep`, os 3 testes do arquivo novo; sem suíte nem mutação local (a oficial é a do Controlador).
