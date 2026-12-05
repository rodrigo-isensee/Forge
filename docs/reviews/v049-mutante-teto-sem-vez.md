---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-teto-sem-vez
commit: 2b4b6117d1b6682d047b6195375067943c241d4a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (E1.367, PR 1208, teto do forge-mutante sem a vez do semáforo)

Instância diferente do autor (entrega E1.358, escopo unido na E1.366). Review em paralelo com QA e segurança no mesmo head.

## Escopo lido
- Diff `a21f9235..2b4b6117`, cinco commits (Conventional Commits em português, um comportamento): `bin/forge-mutante` (+40 −9: `esperar_a_vez` devolve a causa da recusa; `teto_sem_vez` novo; `main` sai 2), `bin/forge-testes` (só o mapa: o teste novo nas regras de `bin/forge-mutante` e `hooks/pesado.py`), `tests/test_forge_mutante_teto.py` (5 testes), `tests/test_forge_mutante.py` (folga simulada no teste da entrada validada), `tests/test_testes_tocados.py` (mapa), `tests/mutantes/v049-mutante-teto-sem-vez.json` (M1 a M7), `tests/mutantes/v048-semaforo-agentes.json` (SR-M2 realinhado à linha que mudou), `changelog.d/v049-mutante-teto-sem-vez.md`. Código de produção bem abaixo do teto H1.
- Guardas mudadas: `bin/forge-mutante:1285` (erro ou prazo do semáforo mede), `:1286` (rc diferente de 0 mede), `:1304` (sem medida segue), `:1308` (teto de carga ou memória recusa), `:1394` (a recusa impede a rodada). Um mutante por linha, e a `:1308` tem um por condição (M4, M5) mais o do lado da folga (M6).

## Checklist
1. Pedido (E1.358, opção C do desenho): sem a vez (rc 3 no sandbox, prazo vencido ou erro ao chamar), mede pela `agentes.medir`/`agentes.nucleos` e compara com `pesado.CARGA_MAXIMA` e `max(PISO_GB_PADRAO, FOLGA_GB)`, sem copiar os números; acima do teto sai 2 com a causa e "tente de novo"; com folga ou sem medida, segue com aviso. Nem mais, nem menos. Itens do Entregar com commit: ataque registrado no Histórico (03:21), testes do ramo de recusa e do de folga, spec das duas condições, fragmento, PR em rascunho.
2. Regras: `R-NEUTRO` ok; `R-CUSTO` sem custo; fragmento em `changelog.d/`, versão e `CHANGELOG.md` intocados; ADR 0009 respeitada (não afrouxa o sandbox, só aperta a rodada nele).
3. Legível: a causa sai na mensagem com a medida e o teto; docstrings dizem o contrato. O critério é o complemento exato do `pesado.livre` (`<` vira `>=`, `>=` vira `<`), conferido linha a linha; a divergência do piso do projeto está no A1.
4. Erros: o `sys.path.insert` fica antes de tudo no `try` e sai no `finally`; o `except` cobre hook de outra versão (sem `medir`, sem constantes) e segue com aviso, como o pedido manda. O curto-circuito de `isinstance(carga, Exception)` evita ler `memoria`/`nproc` não atribuídos.
5. Segurança: parecer do `security-engineer` (`R-SEGURANCA`); nada de comando montado novo.
7. Testes: rodam a ferramenta de verdade, com o `--rodada` real saindo 3 (pasta da máquina sob um arquivo) e /proc simulado (`FORGE_PROC`, `FORGE_NPROC`), ambiente sem variáveis `FORGE_` (AR-4), Python com `-I`. A recusa prova que a rodada não começa (M1 ausente da saída) e a folga, que começa.
11/12. Sem teste de ausência nem falso de `git`/`gh` novo.
13. Sem flag.

## Verificações
- Testes afetados (com /proc simulado): `python3 -m unittest tests.test_forge_mutante_teto tests.test_forge_mutante.MedidaDaVagaPesada.test_a_linha_modo_mutante_traz_entrada_validada_e_load1 tests.test_semaforo_rodada.SemaforoDaRodada.test_forge_mutante_pede_a_vez_antes_da_rodada` e os dois do mapa em `tests.test_testes_tocados` → `Ran 9 tests ... OK`.
- Mutantes: `FORGE_PROC=<sim. 0.1 load, 32 GB> FORGE_NPROC=4 bin/forge-mutante tests/mutantes/v049-mutante-teto-sem-vez.json --processos 1` → M1 `:1286`, M2 `:1285`, M3 `:1304`, M4/M5/M6 `:1308`, M7 `:1394`, todos `morreu`, rc=0.
- ci: 2b4b6117d1b6682d047b6195375067943c241d4a verde
- `gh pr checks 1208` no head 2b4b6117: suíte 10/10, instalação, verificações longas, passos, teto de pulados, catraca e conferência verdes; só `bateria (espera parecer)` pendente, à espera dos pareceres.
- Regras "ferramenta" (`docs/engineering/praticas.md`): testes, catraca (T1, mutante declarado) e neutralidade pelo CI verde acima; shellcheck não se aplica (Python).

## Achados
- A1 (recomendado) bin/forge-mutante:1298 · o piso é max(PISO_GB_PADRAO, FOLGA_GB), mas o pesado admite por agentes.piso_de_memoria(hook.config()) (hooks/pesado.py:216): projeto com piso_memoria_gb acima de 3 GB passa no forge-mutante onde o pesado esperaria; ler o piso do .forge/config.json.

## Parecer
Aprovado. O conserto fecha a classe do defeito (rc 3 ignorado e a rodada que começava sem a vez e sem medir), com os limites do `pesado` reaproveitados, testes do ramo de recusa, de folga e sem medida, e um mutante morto por guarda. O A1 é divergência só para projeto com piso de memória acima da folga de 3 GB: não há gatilho no Forge (piso padrão), vira cartão depois do merge.
