---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-isolamento-prova-falsa
commit: 8a41134db97fda2d823c385f73c4a22dc7d79c8e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (E1.582, PR 1260, ISOLAMENTO-PROVA-VERDE-FALSO)

Instância diferente do autor (entrega E1.575). Review em paralelo com QA e segurança no mesmo head; classe C (sensível da catraca: `scripts/preparar-estacao.sh`, `forge-check pr`).

## Escopo lido
- Diff `d2dd4dd2..8a41134d`, um commit (Conventional Commits em português): `scripts/preparar-estacao.sh` (+24/-5 em `provar_isolamento`), `tests/test_preparar_estacao.py` (+4 testes, parâmetro `extra` em `rodar`), `tests/mutantes/v049-isolamento-prova-falsa.json` (M1 a M4), `tests/mutantes/v048-ambiente-caminhos-do-isolamento.json` (M11 realinhado à linha nova), `changelog.d/v049-isolamento-prova-falsa.md`.
- Tamanho (H1): 29 linhas de código no script, abaixo de 150. Um comportamento: a prova do isolamento não dá verde falso; as duas causas (variável do bwrap falso vinda de fora e pasta já montada) são do mesmo cartão.
- Guardas mudadas: `:542` (`FORGE_MONTAGENS+x`, M1), `:561` (`|| rc=$?` da abertura de contagem, sem mutante; ver A1), `:563` (`[ "$rc" = 0 ]`, M4), `:572` (`-gt "$3"`, M2 e M11; `[ "$3" -gt 0 ]`, M3).

## Checklist
1. Cartão: recusa `FORGE_MONTAGENS` vinda do ambiente com a causa e o conserto (`unset`), e exige que cada caminho tenha lá dentro mais pontos de montagem que numa abertura do bwrap sem nada escondido; volume já montado sem montagem por cima reprova com "já era ponto de montagem". Nem mais, nem menos; A2 a A5 de ISOLAMENTO-REVIEW-RECOMENDADOS ficaram fora, como o PR diz.
2. Regras: fragmento em `changelog.d/`, versão e `CHANGELOG.md` intocados; `R-NEUTRO` ok; comentário de contrato da função atualizado (`:534-537`).
3. Legível: a contagem fica numa função `conta` só, usada nas duas aberturas; mensagens distintas para `ja-montado` e `nao-escondido`.
4. Bordas, fail-closed: contagem ausente vira `x` e o `[ -gt ]` com erro cai no ramo vermelho; `FORGE_MONTAGENS` vazia também é recusada (`+x`); abertura de contagem que falha não segue para a prova e mostra a mensagem dela.
5. Segurança: a guarda nova fecha o verde falso por variável de ambiente; parecer de segurança é do `security-engineer`, não refeito aqui.
7. Testes: quatro de comportamento (subprocesso com ambiente montado do zero), cobrindo A1 a A4 do corpo do PR; A3 (volume coberto passa) evita o vermelho permanente.
11/12. Sem teste de ausência novo; o bwrap falso emula o `--ro-bind / /` recursivo (volume aparece nas duas aberturas) e a montagem por cima, a mesma regra que o script conta.
Corpo do PR: ataques A1 a A5 listados com o teste de cada um, riscos (bwrap real não exercido no sandbox) e teto declarados.

## Verificações
- `python3 -m unittest test_preparar_estacao` (em `tests/`) no head: `Ran 30 tests`, `OK`.
- Teste cai sem o conserto: com o script da base `d2dd4dd2` no lugar, os 3 testes novos de reprovação dão `FAIL` (`vinda_de_fora`, `ja_montada..._nao_cobre`, `abertura_de_contagem`); o de "cobre e passa" segue verde, como esperado.
- `shellcheck scripts/preparar-estacao.sh`: sem saída, rc 0.
- `bin/forge-mutante --conferir --base d2dd4dd2…`: "o trecho de cada spec do diff está no lugar". Mutantes não rodados aqui (a mutação é do CI); cada um tem teste que o mata pela leitura: M1 (`assertIn unset FORGE_MONTAGENS`), M2 (rc 0 com o volume não coberto), M3 (mensagem `já era ponto de montagem`), M4 (mensagem da contagem trocada pela saída da segunda abertura).
- ci: 8a41134db97fda2d823c385f73c4a22dc7d79c8e verde
- `gh pr checks 1260` (runs 47551560849 CI, 47551560788 Catraca, `headSha` 8a41134d): suíte 10/10, instalação, verificações longas, teto de pulados, catraca (conferência) verdes; pendente só `bateria (espera parecer)`.

## Achados
- A1 (recomendado) scripts/preparar-estacao.sh:561 · o `|| rc=$?` da abertura de contagem é guarda nova sem mutante próprio; declarar M5 (remover o `|| rc=$?`), morto por test_abertura_de_contagem_que_falha_reprova_com_a_causa_dela. Mesma lacuna do `|| rc=$?` da prova no v048.
- A2 (recomendado) scripts/preparar-estacao.sh:561 · a contagem lê stdout e stderr juntos (`2>&1`) e o `mapfile` casa linha a caminho; aviso do bwrap no stderr com rc 0 desalinha as contagens (falha fechada, vermelho falso). Separar o stderr da contagem.

## Parecer
Aprovado. As duas causas do verde falso caem com teste que reprova na base e passa no head, o ramo de falha de cada guarda nova tem teste de comportamento e mutante declarado (exceto A1, que um teste existente já mata), e tudo falha fechado. A1 e A2 viram cartão depois do merge. Fica a pendência que o PR declara: rodar `--prova-isolamento` com o bwrap real no container.
