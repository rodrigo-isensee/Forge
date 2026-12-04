---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-pesado-fila-real
commit: 26ba4d92722860d47b7acc4e49a3ddc3b027382e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-03
---
# Review: v048 · PR 1155, a fila do teste pesado passa a ser fila de verdade (E14.1526)

Faço este review como instância diferente da autora (devops-engineer, E14.1511/E14.1522/E14.1524). É a 1.ª rodada, no head 26ba4d92, com base develop 0ee450e3. Review, QA e segurança rodam em paralelo no mesmo head.

## Escopo lido
- Diff `0ee450e3...26ba4d92`: `bin/forge-pesado` (+7), `hooks/pesado.py` (+20), 2 fixtures do `pesado`, specs `v0451-a1b` M3 e `v046-pesado-b4` B4/B6 alinhadas ao `de` novo, spec nova `v048-pesado-fila-real.json` (PF-M1..M12), testes em `test_forge_pesado`, `test_hooks_pesado`, `test_pesado_fila`, `test_semaforo_rodada` e `test_hooks`, além do fragmento `changelog.d/`.
- Requisito: E14.1511, C1 a C4 do diagnóstico `docs/devops/pesado-clones-0312.md` (ordem do dono de 03/12: teste pesado um por vez, os outros em fila; a mudança aperta R-TETO, não afrouxa). C5 ficou fora, como o pedido permite ("só se couber").
- Tamanho (H1): cerca de 27 linhas de código fora testes, docs e specs. Cabe no teto, e é um comportamento só (a fila do pesado).

## Checklist
1. **Faz o pedido.** C1: vencido o teto, só a classe `PELOS_ARGUMENTOS` (mutante e `forge-testes` fora das formas leves) recusa com `bloquear("R-TETO", …)`, exit 2, a posição na fila e "tente de novo" (`hooks/pesado.py:498`). As outras tarefas pesadas seguem com o aviso de antes (teste `test_outra_tarefa_pesada_segue_com_o_aviso`), e esse recorte bate com o item 1 do diagnóstico. C2: `forge-pesado status` lê a vez viva de outro clone no `pesado.json` da máquina e nomeia o clone, com a pasta acima de `.git` quando a vez está lá (`bin/forge-pesado:66-71`). C3: `--rodada` sem a pasta da máquina sai com rc 3 e diz a causa (`hooks/pesado.py:529-532`). C4: a forma pelo PATH, `python3 [opções] script` e `bash|sh -c "…"` passam a pesar, e o pré-filtro aceita a forma sem pasta.
2. **Regras.** A recusa volta só para essas duas ferramentas. O bloco do dono no pedido marca a ordem de 03/12 como "aperta, não afrouxa", e por isso o título do PR não leva destaque de afrouxamento. O timeout do hook continua coerente: a espera de 240 s fica abaixo dos 300 s do PreToolUse. `R-VERIFY` e `R-NEUTRO`: nada a apontar.
3. **Legibilidade.** Os ramos novos de `inicios_sem_lancador` são curtos e comentados com o ID do item. Restam três trechos de texto que ainda dizem "nunca recusa" (A1, A2).
4. **Erros e entradas.** `_maquina.ler` devolve `{}` quando a entrada está fora da forma. `vez_viva` já recusa `desde` no futuro e pid morto. O ramo do python termina sem `IndexError` quando a linha só tem opções (PF-M11). O `bash -c` exige o argumento antes de indexar.
5. **Segurança.** O nome do clone sai com escape do `json.dumps`, como os outros campos do `status`. O parecer de segurança é do `security-engineer`, no mesmo head.
6. **Performance.** O pré-filtro ficou um pouco mais largo (o basename da palavra), mas a maioria dos comandos continua parando nele.
7. **Testes.** Cada ramo novo tem teste de comportamento em subprocesso, com ambiente limpo e `-I`. As citações (`echo forge-mutante`, `grep …`, `forge-mutante-x`) continuam leves. A mutação rodou à mão, abaixo.
9. **Commits.** São Conventional Commits em português. O merge da develop resolveu o conflito em `tests/test_hooks.py` mantendo as duas mudanças (`medir-maquina` e `pesado` fora dos hooks que só saem 0).
10–13. Não há ADR, mecanismo novo nem flag. O teste de ausência em `test_hooks.py:1539` foi relido: o `pesado` saiu da lista de "só 0" porque as fixtures agora esperam 2.

## Verificação
- ci: 26ba4d92722860d47b7acc4e49a3ddc3b027382e verde
- Pelo `gh pr checks 1155`, os 21 checks do head passaram (suíte 10/10, instalação, catraca (conferência), passos, verificações longas, teto de pulados). Só `bateria (espera parecer)` aguarda os pareceres.
- Mutação (`bin/forge-mutante tests/mutantes/v048-pesado-fila-real.json`, rodada com carga < 8, rev 26ba4d927228): PF-M1 a PF-M12 morreram, rc=0. O PF-M11 morre por erro do teste declarado sob o mutante, que é o próprio `IndexError` que a guarda evita.
- Sondas leves do casamento, em processo: `python3 -W ignore bin/forge-mutante x.json`, `python3 -X dev bin/forge-mutante x.json` e `bash -ec "bin/forge-mutante x.json"` dão `False`. Já `env forge-mutante x.json`, `/usr/local/bin/forge-mutante x.json` e `cd /x && forge-mutante x.json` dão `True`.

## Achados
- A1 (recomendado) hooks/pesado.py:534 · o comentário ("o hook nunca recusa"), a docstring de esperar_a_vez (:480, "vencido, segue sem a vez") e a frase da :19 contradizem a FILA-DE-VERDADE para o mutante e a suíte dirigida; ajustar o texto à recusa nova
- A2 (recomendado) tests/test_hooks.py:1539 · o comentário ainda põe "o pesado (E14.588: espera e segue)" entre os hooks que nunca bloqueiam, mas o conjunto do assert já o tirou; remover essa menção
- A3 (recomendado) hooks/pesado.py:328 · uma opção do python que leva argumento (-W ignore, -X dev) faz o argumento parecer o script, e `bash -ec "…"` não entra no ramo -c/-lc: as três formas seguem sem a vez (sondas na Verificação); são raras, então fica para cartão
- A4 (recomendado) hooks/pesado.py:498 · a recusa no teto solta a senha, e o "tente de novo" volta para o fim da fila: quem esperou 240 s perde a vez para quem chegou depois. Um por vez se mantém, mas a ordem de chegada não; vale avaliar uma senha que sobreviva à nova tentativa

## Sondas

## Parecer
Aprovado. O diff cumpre C1 a C4 da E14.1511 dentro da ordem do dono de 03/12, que aperta R-TETO só para o mutante e a suíte dirigida. A mudança está coberta por testes de comportamento e pelos 12 mutantes declarados (todos mortos), e o CI do head está verde. Os achados A1 a A4 são recomendações: texto desatualizado (A1, A2), formas raras que escapam ao casamento (A3) e a ordem de chegada perdida na nova tentativa (A4). Nenhum é defeito do requisito pedido. Viram cartão depois do merge (`R-REVIEW`).
