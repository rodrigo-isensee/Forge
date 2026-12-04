---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.48.8
branch: melhoria/v049-catraca-de-lista
commit: 511ce53f3acebc3a650a312698bd42061319520f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: release-0.48.8 (E3.6, PR 1181)

Gatilhos: guarda de controle (mutantes das guardas de rascunho do vigia lidos pela catraca da homolog).

Escopo: diff `b4403ea8..511ce53f` (4 arquivos: as duas specs de mutantes do vigia, `tests/test_forge_vigia.py`, fragmento de changelog). Nada em `bin/`, `hooks/` nem `.github/` muda; o código das guardas (`bin/forge-vigia:85` e `:109`) é o mesmo da base.

## Resultado
- Nenhuma guarda do vigia fica sem mutante: o M6 múltiplo (as duas trocas juntas) vira o M6 simples em `bin/forge-vigia:109` (rascunho na leitura) e o M36 novo em `bin/forge-vigia:85` (rascunho na releitura, spec -3). Cada um morre sozinho, rodado um por vez com carga < 8: `forge-mutante --processos 1 --ids M6 tests/mutantes/v048-vigia-rascunho.json` → `M6 · morreu · bin/forge-vigia:109`; `--ids M36 tests/mutantes/v048-vigia-rascunho-3.json` → `M36 · morreu · bin/forge-vigia:85`.
- A spec nova não afrouxa a catraca: é mais estrita que a antiga. O mutante múltiplo só provava que as duas guardas juntas eram cobertas; os dois simples provam cada guarda isolada (a de leitura antes podia ser removida sozinha sem teste vermelho, porque a releitura a mascarava). O teste B3 agora exige que o rascunho nem chegue à releitura (sem linha `head-mudou`), e o D2 ganhou o caso `isDraft: True` na releitura, sem escrita.
- Conferências: `forge-mutante --conferir --base b4403ea8` → o trecho de cada spec do diff está no lugar; `--cobertura` → só "spec editada", nenhuma guarda sem mutante. Cada `de` das três specs do vigia ocorre uma vez em `bin/forge-vigia`; ids M1 a M36 sem repetição; nenhuma spec em `tests/mutantes/` ainda usa `de` em lista.
- CI do PR (head 4f7641e1, que só soma o parecer de review sobre 511ce53f): `gh pr checks 1181` rc=0, 21 checks verdes, incluindo `catraca`, `catraca (conferência)`, `instalação (python 3.14)` e as 10 partes da suíte.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. Sem segredo, dependência nem workflow no diff; as varreduras de segredo, dependências e workflow não se aplicam a ele. Suíte inteira não rodada nesta máquina (ordem do dono): vale o CI.
